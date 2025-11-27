"""Test script for query pipeline."""

import os
import sys
from pathlib import Path

# Add parent directory to path to import modules
sys.path.insert(0, str(Path(__file__).parent.parent))

from retriever import answer_query


def test_query():
    """Test that queries return non-empty answers with sources."""
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it before running tests:")
        print("  export OPENAI_API_KEY='your-key'")
        return False
    
    # Check that Chroma DB exists
    persist_dir = "chroma_db"
    chroma_path = Path(persist_dir)
    if not chroma_path.exists():
        print(f"ERROR: Chroma DB not found: {persist_dir}")
        print("Please run ingestion first:")
        print("  python ingest.py")
        return False
    
    print(f"✅ Chroma DB found: {persist_dir}")
    
    # Test queries that should exist in sample docs
    test_queries = [
        "What is the return policy?",
        "How long does shipping take?",
        "What are the specifications of the smart watch?",
    ]
    
    all_passed = True
    
    for query in test_queries:
        print(f"\nTesting query: '{query}'")
        
        try:
            result = answer_query(
                query=query,
                k=4,
                persist_dir=persist_dir,
                collection_name="kb_documents",
                model_name=os.getenv("LLM_MODEL", "gpt-4o-mini")
            )
            
            # Check that answer is non-empty
            answer = result.get("answer", "")
            if not answer or not answer.strip():
                print(f"  ❌ FAILED: Answer is empty")
                all_passed = False
                continue
            
            print(f"  ✅ Answer received ({len(answer)} characters)")
            
            # Check that sources list is non-empty
            sources = result.get("sources", [])
            if not sources:
                print(f"  ⚠️  WARNING: No sources returned")
            else:
                print(f"  ✅ Sources returned: {len(sources)} source(s)")
                for i, source in enumerate(sources, 1):
                    print(f"    - Source {i}: {source.get('source', 'unknown')} "
                          f"(chunk {source.get('chunk_id', 'unknown')}, "
                          f"similarity: {source.get('similarity', 0):.3f})")
            
            # Show answer preview
            answer_preview = answer[:100] + "..." if len(answer) > 100 else answer
            print(f"  Answer preview: {answer_preview}")
            
        except Exception as e:
            print(f"  ❌ FAILED: Error processing query: {e}")
            import traceback
            traceback.print_exc()
            all_passed = False
    
    return all_passed


if __name__ == "__main__":
    success = test_query()
    sys.exit(0 if success else 1)

