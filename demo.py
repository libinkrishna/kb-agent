"""Demo script showing example queries and expected output structure."""

import os
import sys
from pathlib import Path

# Add parent directory to path
sys.path.insert(0, str(Path(__file__).parent))

from retriever import answer_query


def demo_queries():
    """Run example queries and show output structure."""
    
    # Check for API key
    if not os.getenv("OPENAI_API_KEY"):
        print("ERROR: OPENAI_API_KEY environment variable not set")
        print("Please set it before running the demo:")
        print("  export OPENAI_API_KEY='your-key'")
        return
    
    # Check that Chroma DB exists
    if not Path("chroma_db").exists():
        print("ERROR: Chroma DB not found. Please run ingestion first:")
        print("  python ingest.py")
        return
    
    print("=" * 80)
    print("KNOWLEDGE BASE RAG AGENT - DEMO")
    print("=" * 80)
    print()
    
    # Example queries
    queries = [
        "What is the return policy?",
        "How long does shipping take?",
        "What are the battery specifications for the smart watch?",
    ]
    
    for i, query in enumerate(queries, 1):
        print(f"\n{'=' * 80}")
        print(f"QUERY {i}: {query}")
        print('=' * 80)
        
        try:
            result = answer_query(
                query=query,
                k=4,
                persist_dir="chroma_db",
                collection_name="kb_documents",
                model_name=os.getenv("LLM_MODEL", "gpt-4o-mini")
            )
            
            # Display answer
            print("\n📝 ANSWER:")
            print("-" * 80)
            print(result["answer"])
            print()
            
            # Display sources
            sources = result.get("sources", [])
            print(f"📎 SOURCES ({len(sources)} found):")
            print("-" * 80)
            for j, source in enumerate(sources, 1):
                print(f"\n  Source {j}:")
                print(f"    - File: {source.get('source', 'unknown')}")
                print(f"    - Chunk ID: {source.get('chunk_id', 'unknown')}")
                print(f"    - Similarity: {source.get('similarity', 0):.3f}")
                print(f"    - Excerpt: {source.get('text_excerpt', '')[:150]}...")
            
            # Display metadata
            print(f"\n📊 METADATA:")
            print("-" * 80)
            print(f"    - Confidence: {result.get('confidence', 'unknown')}")
            print(f"    - Average Similarity: {result.get('avg_similarity', 0):.3f}")
            print(f"    - Number of Sources: {len(sources)}")
            
        except Exception as e:
            print(f"\n❌ ERROR: {e}")
            import traceback
            traceback.print_exc()
        
        print()
    
    print("=" * 80)
    print("DEMO COMPLETE")
    print("=" * 80)


if __name__ == "__main__":
    demo_queries()

