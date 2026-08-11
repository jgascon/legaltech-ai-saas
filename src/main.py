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

# Allowing the frontend be able to comunicate with our API without web browsing CORS blocking
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # TODO: In production set here the URL of the frontend
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


# FastAPI Starting: Init the DB before receiving any request
@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/")
def read_root():
    return {"status": "online", "message": "API and Database ready"}


# Test Endpoint to check if the AI pgvector API extension works as expected
@app.get("/test-db")
def test_database_connection(db: Session = Depends(get_db)):
    try:
        # Checking if vector extension is enabled in PostgreSQL
        result = db.execute(
            text("SELECT extname FROM pg_extension WHERE extname = 'vector';")
        ).fetchone()

        if result:
            return {
                "status": "success",
                "database": "Connected",
                "pgvector_extension": "Enabled and ready",
            }
        return {"status": "error", "message": "ERROR: pgvector extension not found"}
    except Exception as e:
        return {"status": "error", "error_detail": str(e)}


@app.post("/upload")
def upload_and_process_pdf(file: UploadFile = File(...), db: Session = Depends(get_db)):
    # 1. Check if the loaded file is actually a valid PDF
    if not file.filename.endswith(".pdf"):
        raise HTTPException(
            status_code=400, detail="The file submitted must be in a valid PDF format."
        )

    try:
        # 2. Read the binary file from memory (without saving it on disk)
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
                detail="""
                  Text could not be extracted from the PDF.
                  Is it a scanned document as an image?
                """,
            )

        # 3. Save the main record of the document in the database
        db_document = models.Document(filename=file.filename)
        db.add(db_document)
        db.commit()
        db.refresh(db_document)

        # 4. Divide the text in fixed fragments (Chunks) of ~1000 characters
        # This ensures that the fragments fit in the AI context ahead.
        chunk_size = 1000
        overlap = 200  # Overlapping in order not to lose context between chunks.

        chunks = []
        start = 0
        while start < len(full_text):
            end = start + chunk_size
            chunk_content = full_text[start:end]
            chunks.append(chunk_content)
            start += chunk_size - overlap

        # 5. Generate embeddings and save them with each corresponding fragment
        for chunk in chunks:
            if not chunk.strip():
                continue

            # Calling ai_service in order to convert each text to an array of floats (embedding)
            vector = ai_service.generate_embedding(chunk)

            # Converting each array of floats to a PostgreSQL-formatted string
            # (ej: '[0.12, -0.4, 0.9]')
            vector_string = f"[{','.join(map(str, vector))}]"

            # Instantiate the table model
            db_chunk = models.DocumentChunk(
                document_id=db_document.id, content=chunk, embedding_str=vector_string
            )
            db.add(db_chunk)

        db.commit()  # Commit the insert of all the vectorized chunks

        return {
            "status": "success",
            "document_id": db_document.id,
            "filename": db_document.filename,
            "total_chunks_processed": len(chunks),
        }

    except Exception as e:
        db.rollback()
        raise HTTPException(status_code=500, detail=f"Internal error processing the file: {str(e)}")


class AnalysisRequest(BaseModel):
    document_id: int
    question: str


@app.post("/analyze")
def analyze_stored_document(payload: AnalysisRequest, db: Session = Depends(get_db)):
    # 1. Verify if the file does exist in the system
    document = db.query(models.Document).filter(models.Document.id == payload.document_id).first()
    if not document:
        raise HTTPException(status_code=404, detail="The specified document ID does not exist.")

    try:
        # 2. Converting the user question to a vector (embedding)
        question_vector = ai_service.generate_embedding(payload.question)
        question_vector_str = f"[{','.join(map(str, question_vector))}]"

        # 3. Semantic Similarity Search (RAG) in PostgreSQL using pgvector
        # We use the operator '<=>' which calculates the cosine distance.
        # We ordered from least to greatest distance.
        # We filter to search only for fragments that belong to the specified document.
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

        # 4. Consolidate the 3 most relevant fragments into a single block of text
        context_fragments = [row[0] for row in results]
        unified_context = "\n---\n".join(context_fragments)

        # 5. Send the filtered context and the question to the structured AI service
        ai_response = ai_service.analyze_contract_clauses(
            contract_context=unified_context, question=payload.question
        )

        return {"status": "success", "document_id": payload.document_id, "analysis": ai_response}

    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error in the analysis phase: {str(e)}")


# We define the input scheme for the AI ​​test
class AuditTestInput(BaseModel):
    contract_text: str
    question: str


@app.post("/test-ai")
def test_ai_integration(payload: AuditTestInput):
    # Test 1: Verify that vectors can be generated
    try:
        sample_vector = ai_service.generate_embedding(payload.contract_text[:30])
        vector_status = f"Correct (Dimensions: {len(sample_vector)})"
    except Exception as e:
        vector_status = f"Error generating embedding: {str(e)}"

    # Test 2: Verify that the model parses and returns structured JSON
    ai_analysis = ai_service.analyze_contract_clauses(
        contract_context=payload.contract_text, question=payload.question
    )

    return {"status": "success", "embeddings_api": vector_status, "llm_analysis": ai_analysis}
