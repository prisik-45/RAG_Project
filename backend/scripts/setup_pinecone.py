"""
Pinecone index setup script.
Run this script to manually create or verify the Pinecone index.
"""
import sys
import os

# Add parent directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..'))

from app.config import settings
from pinecone import Pinecone, ServerlessSpec


def setup_pinecone_index():
    """Create Pinecone index if it doesn't exist."""
    print("=" * 60)
    print("Pinecone Index Setup")
    print("=" * 60)
    
    try:
        # Initialize Pinecone
        print(f"\n1. Connecting to Pinecone...")
        pc = Pinecone(api_key=settings.PINECONE_API_KEY)
        print("   ✓ Connected successfully")
        
        # Check existing indexes
        print(f"\n2. Checking for existing index '{settings.PINECONE_INDEX_NAME}'...")
        existing_indexes = [index.name for index in pc.list_indexes()]
        
        if settings.PINECONE_INDEX_NAME in existing_indexes:
            print(f"   ✓ Index '{settings.PINECONE_INDEX_NAME}' already exists")
            
            # Get index stats
            index = pc.Index(settings.PINECONE_INDEX_NAME)
            stats = index.describe_index_stats()
            print(f"\n   Index Statistics:")
            print(f"   - Total vectors: {stats.total_vector_count}")
            print(f"   - Dimension: {stats.dimension}")
            print(f"   - Namespaces: {list(stats.namespaces.keys()) if stats.namespaces else 'None'}")
            
        else:
            print(f"   ✗ Index '{settings.PINECONE_INDEX_NAME}' does not exist")
            print(f"\n3. Creating new index...")
            print(f"   - Name: {settings.PINECONE_INDEX_NAME}")
            print(f"   - Dimension: {settings.EMBEDDING_DIMENSION}")
            print(f"   - Metric: cosine")
            print(f"   - Region: {settings.PINECONE_ENVIRONMENT}")
            
            pc.create_index(
                name=settings.PINECONE_INDEX_NAME,
                dimension=settings.EMBEDDING_DIMENSION,
                metric="cosine",
                spec=ServerlessSpec(
                    cloud="aws",
                    region=settings.PINECONE_ENVIRONMENT
                )
            )
            
            print(f"   ✓ Index created successfully")
            print(f"\n   Note: It may take a few moments for the index to be fully ready.")
        
        print("\n" + "=" * 60)
        print("Setup completed successfully!")
        print("=" * 60)
        
    except Exception as e:
        print(f"\n✗ Error: {e}")
        print("\nPlease check:")
        print("1. PINECONE_API_KEY is set correctly in .env")
        print("2. You have a valid Pinecone account")
        print("3. Your API key has the necessary permissions")
        sys.exit(1)


if __name__ == "__main__":
    setup_pinecone_index()
