from sqlalchemy import Column, ForeignKey, Integer, String, Text
from sqlalchemy.orm import relationship

from src.database import Base


class Document(Base):
    __tablename__ = "documents"

    id = Column(Integer, primary_key=True, index=True)
    filename = Column(String, nullable=False)

    # Relationship 1-to-many: A document has many vectorized fragments
    chunks = relationship("DocumentChunk", back_populates="document", cascade="all, delete-orphan")


class DocumentChunk(Base):
    __tablename__ = "document_chunks"

    id = Column(Integer, primary_key=True, index=True)
    document_id = Column(Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False)
    content = Column(Text, nullable=False)  # Plain text of a fragment of the contract

    # Hugging Face embeddings (all-MiniLM-L6-v2) have 384 dimensions.
    embedding_str = Column(Text, nullable=False)

    document = relationship("Document", back_populates="chunks")
