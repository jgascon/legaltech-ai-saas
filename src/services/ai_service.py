from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel, Field

from src.config import settings


# 1. Definimos el esquema estricto de salida usando Pydantic v2
class ContractAnalysis(BaseModel):
    found: bool = Field(
        description="true si la respuesta está explícitamente en el texto, false si no."
    )

    summary: str = Field(
        description="Resumen claro de la cláusula encontrada en español coloquial."
    )

    risk_level: str = Field(
        description="""
            Nivel de riesgo detectado.
            Debe ser estrictamente uno de estos valores:
            BAJO, MEDIO o ALTO.
        """
    )


class AIService:
    def __init__(self):
        # Embeddings locales
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        # Inicializamos ChatGroq con Llama 3
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant", temperature=0.0, groq_api_key=settings.GROQ_API_KEY
        )

    def generate_embedding(self, text: str) -> list[float]:
        """Transforma un fragmento de texto en un vector numérico localmente."""
        return self.embeddings.embed_query(text)

    def analyze_contract_clauses(self, contract_context: str, question: str) -> dict:
        """Audita el fragmento del contrato usando el modelo de lenguaje de Groq."""
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "Eres un abogado experto en auditoría de contratos para "
                        "startups y empresas tecnológicas.\n"
                        "Analiza el fragmento de contrato proporcionado para "
                        "responder a la pregunta del usuario.\n"
                        "Tu respuesta debe cumplir estrictamente con el esquema JSON solicitado."
                    ),
                ),
                ("human", "CONTEXTO DEL CONTRATO:\n{context}\n\nPREGUNTA:\n{question}"),
            ]
        )

        chain = prompt | self.llm.with_structured_output(ContractAnalysis)

        try:
            response = chain.invoke({"context": contract_context, "question": question})

            # CORRECCIÓN DEFINITIVA: Validamos el tipo de dato devuelto por LangChain
            if isinstance(response, dict):
                return response  # Si Groq ya devolvió un diccionario, lo enviamos directamente

            # Si devolvió un objeto Pydantic, lo convertimos a diccionario de forma segura
            return response.model_dump()

        except Exception as e:
            return {
                "found": False,
                "summary": f"Error al procesar con Groq: {str(e)}",
                "risk_level": "DESCONOCIDO",
            }


ai_service = AIService()
