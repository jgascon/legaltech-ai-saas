import io

from fastapi import Depends, FastAPI, File, HTTPException, UploadFile
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from pypdf import PdfReader
from sqlalchemy import text
from sqlalchemy.orm import Session

import src.models as models
from src.database import get_db, init_db
from src.services.ai_service import ai_service

app = FastAPI(title="LegalTech AI SaaS API", version="1.0.0")

# Permitir que el frontend se comunique con nuestra API sin bloqueos del navegador
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # En producción cámbialo por la URL exacta de tu frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# Evento de inicio de FastAPI: Levanta la base de datos antes de recibir peticiones
@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def read_root():
    return {"status": "online", "message": "API e Infraestructura de Base de Datos listas"}


# Endpoint de prueba para verificar que la extensión pgvector responde perfectamente
@app.get("/test-db")
def test_database_connection(db: Session = Depends(get_db)):
    try:
        # Consultamos si la extensión vector está activa en PostgreSQL
        result = db.execute(
            text("SELECT extname FROM pg_extension WHERE extname = 'vector';")
        ).fetchone()

        if result:
            return {
                "status": "success",
                "database": "Conectada",
                "pgvector_extension": "Activa y lista",
            }
        return {"status": "error", "message": "La extensión pgvector no se pudo inicializar"}
    except Exception as e:
        return {"status": "error", "error_detail": str(e)}


@app.post("/upload")
def upload_and_process_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # 1. Validar que el archivo cargado sea estrictamente un PDF
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400, detail="El archivo enviado debe ser un formato PDF válido."
        )

    try:
        # 2. Leer el archivo binario directamente en memoria (sin guardarlo en el disco)
        pdf_content = file.file.read()
        pdf_reader = PdfReader(io.BytesIO(pdf_content))

        full_text = ""
        for page in pdf_reader.pages:
            page_text = page.extract_text()
            if page_text:
                full_text += page_text + "\n"

        if not full_text.strip():
            raise HTTPException(
                status_code=400,
                detail="No se pudo extraer texto del PDF. ¿Es un documento escaneado como imagen?",
            )

        # 3. Guardar el registro principal del documento en la base de datos
        db_document = models.Document(filename=file.filename)
        db.add(db_document)
        db.commit()
        db.refresh(db_document)

        # 4. Dividir el texto en fragmentos (Chunks) fijos de ~1000 caracteres
        # Esto asegura que los fragmentos quepan bien en el contexto de OpenAI más adelante
        chunk_size = 1000
        overlap = 200  # Solapamiento para no perder contexto entre cortes de texto

        chunks = []
        start = 0
        while start < len(full_text):
            end = start + chunk_size
            chunk_content = full_text[start:end]
            chunks.append(chunk_content)
            start += chunk_size - overlap

        # 5. Generar embeddings y guardar cada fragmento de forma masiva
        for chunk in chunks:
            if not chunk.strip():
                continue

            # Llamamos a OpenAI para convertir el texto en un array de floats
            vector = ai_service.generate_embedding(chunk)

            # Convertimos el array de floats a un string con formato PostgreSQL
            # (ej: '[0.12, -0.4, 0.9]')
            vector_string = f"[{','.join(map(str, vector))}]"

            # Instanciamos el modelo de la tabla
            db_chunk = models.DocumentChunk(
                document_id=db_document.id, content=chunk, embedding_str=vector_string
            )
            db.add(db_chunk)

        db.commit()  # Confirmamos la inserción de todos los chunks vectorizados

        return {
            "status": "success",
            "document_id": db_document.id,
            "filename": db_document.filename,
            "total_chunks_processed": len(chunks),
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(
            status_code=500, detail=f"Error interno procesando el archivo: {str(e)}"
        )


class AnalysisRequest(BaseModel):
    document_id: int
    question: str


@app.post("/analyze")
def analyze_stored_document(payload: AnalysisRequest, db: Session = Depends(get_db)):
    # 1. Verificar si el documento existe en nuestro sistema
    document = db.query(models.Document).filter(models.Document.id == payload.document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="El ID de documento especificado no existe.")

    try:
        # 2. Convertir la pregunta del usuario en un vector matemático
        question_vector = ai_service.generate_embedding(payload.question)
        question_vector_str = f"[{','.join(map(str, question_vector))}]"

        # 3. Búsqueda de Similitud Semántica (RAG) en PostgreSQL usando pgvector
        # Usamos el operador '<=>' que calcula la distancia coseno.
        # Ordenamos de menor a mayor distancia.
        # Filtramos para buscar únicamente los fragmentos que pertenezcan al documento indicado.
        query = text("""
            SELECT content
            FROM document_chunks
            WHERE document_id = :doc_id
            ORDER BY CAST(embedding_str AS vector) <=> CAST(:q_vector AS vector)
            LIMIT 3;
        """)

        results = db.execute(
            query, {"doc_id": payload.document_id, "q_vector": question_vector_str}
        ).fetchall()

        # 4. Consolidar los 3 fragmentos más relevantes en un único bloque de texto
        context_fragments = [row[0] for row in results]
        unified_context = "\n---\n".join(context_fragments)

        # 5. Enviar el contexto filtrado y la pregunta al servicio de IA estructurado
        ai_response = ai_service.analyze_contract_clauses(
            contract_context=unified_context, question=payload.question
        )

        return {"status": "success", "document_id": payload.document_id, "analysis": ai_response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error en la fase de análisis: {str(e)}")


# Definimos el esquema de entrada para la prueba de IA
class AuditTestInput(BaseModel):
    contract_text: str
    question: str


@app.post("/test-ai")
def test_ai_integration(payload: AuditTestInput):
    # Test 1: Comprobar que podemos generar vectores
    try:
        sample_vector = ai_service.generate_embedding(payload.contract_text[:30])
        vector_status = f"Correcto (Dimensiones: {len(sample_vector)})"
    except Exception as e:
        vector_status = f"Error al generar embedding: {str(e)}"

    # Test 2: Comprobar que el modelo analiza y devuelve el JSON estructurado
    ai_analysis = ai_service.analyze_contract_clauses(
        contract_context=payload.contract_text, question=payload.question
    )

    return {"status": "success", "embeddings_api": vector_status, "llm_analysis": ai_analysis}
