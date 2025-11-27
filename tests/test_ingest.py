"""Test script for ingestion pipeline."""

import os
import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from ingest import ingest_documents


def test_ingest():
    """Test that ingestion creates Chroma DB with documents."""
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it before running tests:")
        print("  export OPENAI_API_KEY='your-key'")
        return False
    
    data_dir = "data/sample_docs"
    persist_dir = "chroma_db"
    
    # Check that sample docs exist
    sample_docs_path = Path(data_dir)
    if not sample_docs_path.exists():
        print(f"ERROR: Sample docs directory not found: {data_dir}")
        return False
    
    sample_files = list(sample_docs_path.glob("*.txt")) + list(sample_docs_path.glob("*.md"))
    if not sample_files:
        print(f"ERROR: No sample documents found in {data_dir}")
        return False
    
    print(f"Found {len(sample_files)} sample document(s)")
    
    # Run ingestion
    try:
        print(f"Ingesting documents from {data_dir}...")
        ingest_documents(
            data_dir=data_dir,
            persist_dir=persist_dir,
            collection_name="kb_documents"
        )
        print("✅ Ingestion completed")
    except Exception as e:
        print(f"ERROR during ingestion: {e}")
        import traceback
        traceback.print_exc()
        return False
    
    # Check that Chroma DB was created
    chroma_path = Path(persist_dir)
    if not chroma_path.exists():
        print(f"ERROR: Chroma DB directory not created: {persist_dir}")
        return False
    print(f"✅ Chroma DB directory exists: {persist_dir}")
    
    # Verify collection has documents
    try:
        import chromadb
        from chromadb.config import Settings
        
        client = chromadb.PersistentClient(
            path=persist_dir,
            settings=Settings(anonymized_telemetry=False)
        )
        
        collection = client.get_collection("kb_documents")
        count = collection.count()
        
        if count == 0:
            print("ERROR: Chroma collection has 0 documents")
            return False
        
        print(f"✅ Chroma collection has {count} document(s)")
        return True
        
    except Exception as e:
        print(f"ERROR verifying Chroma collection: {e}")
        import traceback
        traceback.print_exc()
        return False


if __name__ == "__main__":
    success = test_ingest()
    sys.exit(0 if success else 1)

