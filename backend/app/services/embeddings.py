"""
Embedding generation service using sentence-transformers.
Simple and clean implementation.
"""
import logging
from typing import List
from sentence_transformers import SentenceTransformer
from app.config import settings

logger = logging.getLogger(__name__)


class EmbeddingService:
    """Generates embeddings using sentence-transformers model."""
    
    def __init__(self):
        self.model_name = settings.EMBEDDING_MODEL
        self.dimension = settings.EMBEDDING_DIMENSION
        self.model = None
        self._load_model()
    
    def _load_model(self):
        """Load the sentence-transformers model."""
        try:
            logger.info(f"Loading embedding model: {self.model_name}")
            self.model = SentenceTransformer(self.model_name)
            
            # Verify dimension
            test_emb = self.model.encode("test")
            actual_dim = len(test_emb)
            
            if actual_dim != self.dimension:
                logger.warning(f"Dimension mismatch: expected {self.dimension}, got {actual_dim}")
                self.dimension = actual_dim
            
            logger.info(f"Model loaded. Dimension: {self.dimension}")
            
        except Exception as e:
            logger.error(f"Failed to load model: {e}")
            raise RuntimeError(f"Could not load embedding model: {str(e)}")
    
    def generate_embedding(self, text: str) -> List[float]:
        """Generate embedding for a single text."""
        if not self.model:
            raise RuntimeError("Model not loaded")
        
        try:
            embedding = self.model.encode(text)
            return embedding.tolist()
        except Exception as e:
            logger.error(f"Error generating embedding: {e}")
            raise RuntimeError(f"Failed to generate embedding: {str(e)}")
    
    def generate_embeddings_batch(self, texts: List[str], batch_size: int = 32) -> List[List[float]]:
        """Generate embeddings for multiple texts."""
        if not self.model:
            raise RuntimeError("Model not loaded")
        
        try:
            logger.info(f"Generating embeddings for {len(texts)} texts")
            
            # Simple validation
            clean_texts = []
            for text in texts:
                if not text or not isinstance(text, str):
                    text = " "
                clean_texts.append(text.strip() or " ")
            
            # Encode all at once
            embeddings = self.model.encode(
                clean_texts,
                batch_size=batch_size,
                show_progress_bar=False
            )
            
            # Convert to list
            result = [emb.tolist() for emb in embeddings]
            
            logger.info(f"Generated {len(result)} embeddings")
            return result
            
        except Exception as e:
            logger.error(f"Error generating batch embeddings: {e}")
            raise RuntimeError(f"Failed to generate batch embeddings: {str(e)}")
    
    def get_dimension(self) -> int:
        """Get the embedding dimension."""
        return self.dimension


# Global instance
embedding_service = EmbeddingService()
