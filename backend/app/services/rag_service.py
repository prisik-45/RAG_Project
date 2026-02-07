"""
RAG (Retrieval-Augmented Generation) service.
Orchestrates the RAG pipeline using Ollama for LLM inference.
"""
import logging
from typing import List, Dict, Any
import ollama
from app.config import settings
from app.services.embeddings import embedding_service
from app.services.pinecone_service import pinecone_service

logger = logging.getLogger(__name__)


class RAGService:
    """Manages the RAG pipeline for question answering."""
    
    def __init__(self):
        self.ollama_base_url = settings.OLLAMA_BASE_URL
        self.model_name = settings.OLLAMA_MODEL
        self.top_k = settings.TOP_K_RESULTS
        self.temperature = settings.TEMPERATURE
        self.max_tokens = settings.MAX_TOKENS
        self._verify_ollama()
    
    def _verify_ollama(self):
        """Verify Ollama is accessible and model is available."""
        try:
            # Set custom host if needed
            if self.ollama_base_url != "http://localhost:11434":
                ollama.Client(host=self.ollama_base_url)
            
            # List available models
            models = ollama.list()
            model_names = [model['name'] for model in models.get('models', [])]
            
            # Check if our model is available
            if not any(self.model_name in name for name in model_names):
                logger.warning(
                    f"Model {self.model_name} not found. Available models: {model_names}. "
                    f"Please run: ollama pull {self.model_name}"
                )
            else:
                logger.info(f"Ollama model {self.model_name} is available")
                
        except Exception as e:
            logger.warning(f"Could not verify Ollama: {e}")
    
    def answer_question(
        self,
        question: str,
        namespace: str = "default"
    ) -> Dict[str, Any]:
        """
        Answer a question using RAG pipeline.
        
        Args:
            question: User's question
            namespace: Pinecone namespace to search
            
        Returns:
            Dictionary with answer, sources, and metadata
        """
        try:
            # Step 1: Generate embedding for the question
            logger.info(f"Processing question: {question}")
            query_embedding = embedding_service.generate_embedding(question)
            
            # Step 2: Retrieve relevant chunks from Pinecone
            logger.info(f"Retrieving top {self.top_k} relevant chunks")
            similar_chunks = pinecone_service.query_similar(
                query_vector=query_embedding,
                top_k=self.top_k,
                namespace=namespace
            )
            
            if not similar_chunks:
                logger.warning("No relevant documents found")
                return {
                    "answer": "I couldn't find any relevant information in the HR documents to answer your question. Please make sure documents have been uploaded, or try rephrasing your question.",
                    "sources": [],
                    "question": question
                }
            
            # Step 3: Build context from retrieved chunks
            context = self._build_context(similar_chunks)
            
            # Step 4: Generate answer using Ollama
            logger.info("Generating answer with Ollama")
            answer = self._generate_answer(question, context)
            
            # Step 5: Format sources
            sources = [
                {
                    "text": chunk["text"],
                    "score": chunk["score"],
                    "metadata": chunk["metadata"]
                }
                for chunk in similar_chunks
            ]
            
            logger.info("Successfully generated answer")
            
            return {
                "answer": answer,
                "sources": sources,
                "question": question
            }
            
        except Exception as e:
            logger.error(f"Error in RAG pipeline: {e}")
            raise RuntimeError(f"Failed to answer question: {str(e)}")
    
    def _build_context(self, chunks: List[Dict[str, Any]]) -> str:
        """Build context string from retrieved chunks."""
        context_parts = []
        
        for i, chunk in enumerate(chunks, 1):
            filename = chunk["metadata"].get("filename", "Unknown")
            text = chunk["text"]
            score = chunk["score"]
            
            context_parts.append(
                f"[Source {i} - {filename} (relevance: {score:.2f})]\n{text}\n"
            )
        
        return "\n".join(context_parts)
    
    def _generate_answer(self, question: str, context: str) -> str:
        """
        Generate answer using Ollama LLM.
        
        Args:
            question: User's question
            context: Retrieved context from documents
            
        Returns:
            Generated answer
        """
        # Build prompt
        prompt = f"""You are an HR assistant helping employees with questions about company policies and procedures.

Based on the following context from HR documents, answer the employee's question accurately and professionally.

Context:
{context}

Employee Question: {question}

Instructions:
- Provide a clear, concise answer based on the context provided
- If the context doesn't contain enough information, say so
- Be professional and helpful
- Cite specific policies or sections when relevant
- If multiple sources provide different information, acknowledge this

Answer:"""

        try:
            # Call Ollama
            response = ollama.generate(
                model=self.model_name,
                prompt=prompt,
                options={
                    "temperature": self.temperature,
                    "num_predict": self.max_tokens,
                }
            )
            
            answer = response['response'].strip()
            
            if not answer:
                return "I apologize, but I couldn't generate a proper answer. Please try rephrasing your question."
            
            return answer
            
        except Exception as e:
            logger.error(f"Error calling Ollama: {e}")
            raise RuntimeError(f"Failed to generate answer with Ollama: {str(e)}")
    
    def health_check(self) -> bool:
        """Check if Ollama is accessible."""
        try:
            ollama.list()
            return True
        except Exception as e:
            logger.error(f"Ollama health check failed: {e}")
            return False


# Global instance
rag_service = RAGService()
