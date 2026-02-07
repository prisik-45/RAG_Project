"""
API routes for the RAG HR Assistant.
Handles document upload, queries, and health checks.
"""
import logging
import os
import tempfile
from typing import Dict, Any
from fastapi import APIRouter, UploadFile, File, HTTPException, status
from app.models import QueryRequest, QueryResponse, UploadResponse, HealthResponse
from app.services.document_processor import document_processor
from app.services.embeddings import embedding_service
from app.services.pinecone_service import pinecone_service
from app.services.rag_service import rag_service
from app.config import settings

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/api", tags=["RAG HR Assistant"])


@router.post("/upload", response_model=UploadResponse, status_code=status.HTTP_201_CREATED)
async def upload_document(file: UploadFile = File(...)) -> UploadResponse:
    """
    Upload and process a document (PDF or DOCX).
    
    - Extracts text from the document
    - Creates intelligent chunks
    - Generates embeddings
    - Stores in Pinecone vector database
    """
    try:
        # Validate file type
        filename = file.filename
        if not filename:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Filename is required"
            )
        
        file_extension = os.path.splitext(filename)[1].lower()
        if file_extension not in ['.pdf', '.docx', '.doc']:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Unsupported file type: {file_extension}. Only PDF and DOCX files are supported."
            )
        
        # Validate file size
        file_size_mb = 0
        content = await file.read()
        file_size_mb = len(content) / (1024 * 1024)
        
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise HTTPException(
                status_code=status.HTTP_413_REQUEST_ENTITY_TOO_LARGE,
                detail=f"File size ({file_size_mb:.2f}MB) exceeds maximum allowed size ({settings.MAX_FILE_SIZE_MB}MB)"
            )
        
        # Save to temporary file
        with tempfile.NamedTemporaryFile(delete=False, suffix=file_extension) as tmp_file:
            tmp_file.write(content)
            tmp_file_path = tmp_file.name
        
        try:
            # Process document
            logger.info(f"Processing document: {filename}")
            chunks, metadata = document_processor.process_file(tmp_file_path, filename)
            
            if not chunks:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="No text could be extracted from the document"
                )
            
            # Generate embeddings
            logger.info(f"Generating embeddings for {len(chunks)} chunks")
            embeddings = embedding_service.generate_embeddings_batch(chunks)
            
            # Store in Pinecone
            logger.info("Storing vectors in Pinecone")
            vectors_upserted = pinecone_service.upsert_vectors(
                vectors=embeddings,
                texts=chunks,
                metadata=metadata,
                namespace="default"
            )
            
            logger.info(f"Successfully processed {filename}: {vectors_upserted} vectors stored")
            
            return UploadResponse(
                message="Document uploaded and processed successfully",
                filename=filename,
                chunks_created=len(chunks),
                vectors_upserted=vectors_upserted
            )
            
        finally:
            # Clean up temporary file
            if os.path.exists(tmp_file_path):
                os.unlink(tmp_file_path)
    
    except HTTPException:
        raise
    except Exception as e:
        logger.error(f"Error processing upload: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process document: {str(e)}"
        )


@router.post("/query", response_model=QueryResponse)
async def query_hr_assistant(request: QueryRequest) -> QueryResponse:
    """
    Ask a question to the HR assistant.
    
    - Generates embedding for the question
    - Retrieves relevant document chunks from Pinecone
    - Uses Ollama to generate a contextual answer
    """
    try:
        logger.info(f"Received query: {request.question}")
        
        # Use RAG service to answer the question
        result = rag_service.answer_question(
            question=request.question,
            namespace="default"
        )
        
        return QueryResponse(**result)
    
    except Exception as e:
        logger.error(f"Error processing query: {e}")
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to process query: {str(e)}"
        )


@router.get("/health", response_model=HealthResponse)
async def health_check() -> HealthResponse:
    """
    Health check endpoint.
    
    Verifies connectivity to:
    - Ollama (LLM)
    - Pinecone (Vector DB)
    """
    try:
        # Check Ollama
        ollama_status = "connected" if rag_service.health_check() else "disconnected"
        
        # Check Pinecone
        pinecone_status = "connected" if pinecone_service.health_check() else "disconnected"
        
        # Overall status
        overall_status = "healthy" if (ollama_status == "connected" and pinecone_status == "connected") else "degraded"
        
        return HealthResponse(
            status=overall_status,
            app_name=settings.APP_NAME,
            version=settings.APP_VERSION,
            ollama_status=ollama_status,
            pinecone_status=pinecone_status
        )
    
    except Exception as e:
        logger.error(f"Health check failed: {e}")
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail=f"Health check failed: {str(e)}"
        )
