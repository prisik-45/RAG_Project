"""
Pydantic models for request/response validation.
"""
from pydantic import BaseModel, Field
from typing import List, Optional


class QueryRequest(BaseModel):
    """Request model for HR question queries."""
    question: str = Field(..., min_length=1, max_length=500, description="HR-related question")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is the vacation policy for new employees?"
            }
        }


class SourceChunk(BaseModel):
    """Model for source document chunks used in RAG."""
    text: str = Field(..., description="Text content of the chunk")
    score: float = Field(..., description="Similarity score")
    metadata: dict = Field(default_factory=dict, description="Additional metadata")


class QueryResponse(BaseModel):
    """Response model for HR question queries."""
    answer: str = Field(..., description="Generated answer from the LLM")
    sources: List[SourceChunk] = Field(default_factory=list, description="Source chunks used")
    question: str = Field(..., description="Original question")
    
    class Config:
        json_schema_extra = {
            "example": {
                "question": "What is the vacation policy?",
                "answer": "New employees receive 15 days of paid vacation per year...",
                "sources": [
                    {
                        "text": "Vacation policy: All full-time employees...",
                        "score": 0.89,
                        "metadata": {"filename": "hr_policies.pdf", "page": 5}
                    }
                ]
            }
        }


class UploadResponse(BaseModel):
    """Response model for document upload."""
    message: str = Field(..., description="Status message")
    filename: str = Field(..., description="Uploaded filename")
    chunks_created: int = Field(..., description="Number of chunks created")
    vectors_upserted: int = Field(..., description="Number of vectors stored in Pinecone")
    
    class Config:
        json_schema_extra = {
            "example": {
                "message": "Document uploaded and processed successfully",
                "filename": "employee_handbook.pdf",
                "chunks_created": 42,
                "vectors_upserted": 42
            }
        }


class HealthResponse(BaseModel):
    """Response model for health check."""
    status: str = Field(..., description="Service status")
    app_name: str = Field(..., description="Application name")
    version: str = Field(..., description="Application version")
    ollama_status: str = Field(..., description="Ollama connectivity status")
    pinecone_status: str = Field(..., description="Pinecone connectivity status")
    
    class Config:
        json_schema_extra = {
            "example": {
                "status": "healthy",
                "app_name": "RAG HR Assistant",
                "version": "1.0.0",
                "ollama_status": "connected",
                "pinecone_status": "connected"
            }
        }
