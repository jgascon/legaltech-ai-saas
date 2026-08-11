from langchain_core.prompts import ChatPromptTemplate
from langchain_groq import ChatGroq
from langchain_huggingface import HuggingFaceEmbeddings
from pydantic import BaseModel, Field

from src.config import settings


# 1. We define the strict output scheme using Pydantic v2
class ContractAnalysis(BaseModel):
    found: bool = Field(
        description="true if the answer is explicitly in the text, false otherwise."
    )

    summary: str = Field(description="Clear summary of the clause found in colloquial Spanish.")

    risk_level: str = Field(
        description="""
            Risk level detected.
            It must be strictly one of these values:
            LOW, MEDIUM, or HIGH.
        """
    )


class AIService:
    def __init__(self):
        # Local Embeddings
        self.embeddings = HuggingFaceEmbeddings(model_name="sentence-transformers/all-MiniLM-L6-v2")

        # Initialize ChatGroq with Llama 3
        self.llm = ChatGroq(
            model="llama-3.1-8b-instant", temperature=0.0, groq_api_key=settings.GROQ_API_KEY
        )

    def generate_embedding(self, text: str) -> list[float]:
        """Transform a text fragment into a numeric vector locally."""
        return self.embeddings.embed_query(text)

    def analyze_contract_clauses(self, contract_context: str, question: str) -> dict:
        """Audit the contract fragment using Groq's language model."""
        prompt = ChatPromptTemplate.from_messages(
            [
                (
                    "system",
                    (
                        "You are an expert lawyer in contract auditing for "
                        "startups and technology companies.\n"
                        "Analyze the provided contract excerpt to answer the user's question.\n"
                        "Your answer must strictly adhere to the requested JSON schema."
                    ),
                ),
                ("human", "CONTRACT EXCERPT:\n{context}\n\nQUESTION:\n{question}"),
            ]
        )

        # ~ prompt = ChatPromptTemplate.from_messages(
        # ~ [
        # ~ (
        # ~ "system",
        # ~ (
        # ~ "Eres un abogado experto en auditoría de contratos para "
        # ~ "startups y empresas tecnológicas.\n"
        # ~ "Analiza el fragmento de contrato proporcionado para "
        # ~ "responder a la pregunta del usuario.\n"
        # ~ "Tu respuesta debe cumplir estrictamente con el esquema JSON solicitado."
        # ~ ),
        # ~ ),
        # ~ ("human", "CONTEXTO DEL CONTRATO:\n{context}\n\nPREGUNTA:\n{question}"),
        # ~ ]
        # ~ )

        chain = prompt | self.llm.with_structured_output(ContractAnalysis)

        try:
            response = chain.invoke({"context": contract_context, "question": question})

            # FINAL CORRECTION: We validated the data type returned by LangChain
            if isinstance(response, dict):
                return response  # If Groq has already returned a dictionary, we send it directly

            # If it returned a Pydantic object, we safely converted it to a dictionary.
            return response.model_dump()

        except Exception as e:
            return {
                "found": False,
                "summary": f"Error processing with Groq: {str(e)}",
                "risk_level": "UNKNOWN",
            }


ai_service = AIService()
