import json
from langchain_openai import OpenAIEmbeddings, ChatOpenAI
from langchain_core.prompts import ChatPromptTemplate
from src.config import settings

class AIService:
    def __init__(self):
        # Modelo estándar, rápido y económico para generar vectores (1536 dimensiones)
        self.embeddings = OpenAIEmbeddings(
            model="text-embedding-3-small",
            openai_api_key=settings.OPENAI_API_KEY
        )
        # Modelo de lenguaje potente y económico ideal para análisis estructurado de texto
        self.llm = ChatOpenAI(
            model="gpt-4o-mini",
            temperature=0.0,  # Temperatura 0 para evitar "alucinaciones" en contratos legales
            openai_api_key=settings.OPENAI_API_KEY
        )

    def generate_embedding(self, text: str) -> list[float]:
        """Transforma un fragmento de texto en un vector numérico."""
        return self.embeddings.embed_query(text)

    def analyze_contract_clauses(self, contract_context: str, question: str) -> dict:
        """Audita el fragmento del contrato usando el modelo de lenguaje."""

        # Diseñamos un prompt estricto indicando que devuelva la respuesta estrictamente en JSON
        prompt = ChatPromptTemplate.from_messages([
            ("system", (
                "Eres un abogado experto en auditoría de contratos para startups y empresas tecnológicas.\n"
                "Analiza el fragmento de contrato proporcionado para responder a la pregunta del usuario.\n"
                "Tu respuesta debe ser un objeto JSON válido con exactamente tres campos:\n"
                "1. 'found': booleano (true si la respuesta está explícitamente en el texto, false si no).\n"
                "2. 'summary': string (resumen claro de la cláusula encontrada en español coloquial).\n"
                "3. 'risk_level': string (puede ser 'BAJO', 'MEDIO' o 'ALTO' según afecte a la empresa).\n"
                "Si la información no está en el texto, pon 'found': false y rellena los otros campos indicándolo."
            )),
            ("human", "CONTEXTO DEL CONTRATO:\n{context}\n\nPREGUNTA:\n{question}")
        ])

        # Creamos la cadena de ejecución (Chain) aplicando el formato JSON forzado
        chain = prompt | self.llm.with_structured_output(dict)

        try:
            response = chain.invoke({"context": contract_context, "question": question})
            return response
        except Exception as e:
            return {
                "found": False,
                "summary": f"Error al procesar con IA: {str(e)}",
                "risk_level": "DESCONOCIDO"
            }

# Instancia global para reutilizar en los endpoints de FastAPI
ai_service = AIService()


