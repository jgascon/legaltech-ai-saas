from sqlalchemy import Column, Integer, String, Text, ForeignKey
from sqlalchemy.orm import relationship
from src.database import Base

class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)

    # Relación uno-a-muchos: Un documento tiene muchos fragmentos vectorizados
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")

class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)      # El texto plano del fragmento del contrato

    # Los embeddings de Hugging Face (all-MiniLM-L6-v2) tienen 384 dimensiones.
    embedding_str = Column(Text, nullable=False)

    document = relationship("Document", back_populates="chunks")
