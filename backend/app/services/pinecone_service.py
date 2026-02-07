"""
Pinecone vector database service.
Handles index creation, vector upsert, and similarity search.
"""
import logging
from typing import List, Dict, Any
from pinecone import Pinecone, ServerlessSpec
from app.config import settings

logger = logging.getLogger(__name__)


class PineconeService:
    """Manages Pinecone vector database operations."""
    
    def __init__(self):
        self.api_key = settings.PINECONE_API_KEY
        self.environment = settings.PINECONE_ENVIRONMENT
        self.index_name = settings.PINECONE_INDEX_NAME
        self.dimension = settings.EMBEDDING_DIMENSION
        self.pc = None
        self.index = None
        self._initialize()
    
    def _initialize(self):
        """Initialize Pinecone client and ensure index exists."""
        try:
            logger.info("Initializing Pinecone client")
            self.pc = Pinecone(api_key=self.api_key)
            
            # Check if index exists, create if not
            existing_indexes = [index.name for index in self.pc.list_indexes()]
            
            if self.index_name not in existing_indexes:
                logger.info(f"Creating new Pinecone index: {self.index_name}")
                self.pc.create_index(
                    name=self.index_name,
                    dimension=self.dimension,
                    metric="cosine",
                    spec=ServerlessSpec(
                        cloud="aws",
                        region=self.environment
                    )
                )
                logger.info(f"Index {self.index_name} created successfully")
            else:
                logger.info(f"Using existing index: {self.index_name}")
            
            # Connect to index
            self.index = self.pc.Index(self.index_name)
            logger.info("Pinecone service initialized successfully")
            
        except Exception as e:
            logger.error(f"Failed to initialize Pinecone: {e}")
            raise RuntimeError(f"Pinecone initialization failed: {str(e)}")
    
    def upsert_vectors(
        self,
        vectors: List[List[float]],
        texts: List[str],
        metadata: Dict[str, Any],
        namespace: str = "default"
    ) -> int:
        """
        Upsert vectors to Pinecone with metadata.
        
        Args:
            vectors: List of embedding vectors
            texts: List of text chunks (for metadata)
            metadata: Common metadata for all vectors
            namespace: Pinecone namespace for organization
            
        Returns:
            Number of vectors upserted
        """
        if not self.index:
            raise RuntimeError("Pinecone index not initialized")
        
        if len(vectors) != len(texts):
            raise ValueError("Number of vectors must match number of texts")
        
        try:
            # Prepare vectors for upsert
            vectors_to_upsert = []
            
            for i, (vector, text) in enumerate(zip(vectors, texts)):
                vector_id = f"{metadata.get('filename', 'unknown')}_{i}"
                
                # Combine common metadata with chunk-specific data
                vector_metadata = {
                    **metadata,
                    "text": text,
                    "chunk_index": i
                }
                
                vectors_to_upsert.append({
                    "id": vector_id,
                    "values": vector,
                    "metadata": vector_metadata
                })
            
            # Upsert in batches of 100
            batch_size = 100
            total_upserted = 0
            
            for i in range(0, len(vectors_to_upsert), batch_size):
                batch = vectors_to_upsert[i:i + batch_size]
                self.index.upsert(vectors=batch, namespace=namespace)
                total_upserted += len(batch)
                logger.debug(f"Upserted batch {i // batch_size + 1}: {len(batch)} vectors")
            
            logger.info(f"Successfully upserted {total_upserted} vectors to namespace '{namespace}'")
            
            return total_upserted
            
        except Exception as e:
            logger.error(f"Error upserting vectors: {e}")
            raise RuntimeError(f"Failed to upsert vectors: {str(e)}")
    
    def query_similar(
        self,
        query_vector: List[float],
        top_k: int = 3,
        namespace: str = "default",
        filter_dict: Dict[str, Any] = None
    ) -> List[Dict[str, Any]]:
        """
        Query for similar vectors.
        
        Args:
            query_vector: Query embedding vector
            top_k: Number of results to return
            namespace: Pinecone namespace to query
            filter_dict: Optional metadata filter
            
        Returns:
            List of matching results with metadata and scores
        """
        if not self.index:
            raise RuntimeError("Pinecone index not initialized")
        
        try:
            # Query Pinecone
            results = self.index.query(
                vector=query_vector,
                top_k=top_k,
                namespace=namespace,
                include_metadata=True,
                filter=filter_dict
            )
            
            # Format results
            formatted_results = []
            for match in results.matches:
                formatted_results.append({
                    "id": match.id,
                    "score": float(match.score),
                    "text": match.metadata.get("text", ""),
                    "metadata": {
                        k: v for k, v in match.metadata.items() if k != "text"
                    }
                })
            
            logger.info(f"Found {len(formatted_results)} similar vectors")
            
            return formatted_results
            
        except Exception as e:
            logger.error(f"Error querying vectors: {e}")
            raise RuntimeError(f"Failed to query vectors: {str(e)}")
    
    def get_index_stats(self, namespace: str = "default") -> Dict[str, Any]:
        """Get statistics about the index."""
        if not self.index:
            raise RuntimeError("Pinecone index not initialized")
        
        try:
            stats = self.index.describe_index_stats()
            return {
                "total_vector_count": stats.total_vector_count,
                "dimension": stats.dimension,
                "namespaces": stats.namespaces
            }
        except Exception as e:
            logger.error(f"Error getting index stats: {e}")
            return {}
    
    def health_check(self) -> bool:
        """Check if Pinecone is accessible."""
        try:
            if self.index:
                self.index.describe_index_stats()
                return True
            return False
        except Exception as e:
            logger.error(f"Pinecone health check failed: {e}")
            return False


# Global instance
pinecone_service = PineconeService()
