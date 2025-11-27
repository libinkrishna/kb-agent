"""Ingestion script to extract, chunk, and index documents into Chroma."""

import os
from pathlib import Path
from typing import List, Dict, Any

import chromadb
from chromadb.config import Settings

# Try newer langchain imports first, fallback to older
try:
    from langchain_openai import OpenAIEmbeddings
except ImportError:
    from langchain.embeddings import OpenAIEmbeddings

from utils.text_helpers import extract_text, chunk_text


def ingest_documents(
    data_dir: str = "data/sample_docs",
    persist_dir: str = "chroma_db",
    collection_name: str = "kb_documents"
) -> None:
    """
    Ingest documents from a directory into Chroma vector store.
    
    Args:
        data_dir: Directory containing documents to ingest
        persist_dir: Directory to persist Chroma database
        collection_name: Name of the Chroma collection
    """
    # Check for OpenAI API key
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable not set. "
            "Please set it before running ingestion."
        )
    
    # Initialize OpenAI embeddings - try different parameter names for compatibility
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=api_key)
    except TypeError:
        # Fallback for newer versions that might use different parameter name
        embeddings = OpenAIEmbeddings(api_key=api_key)
    
    # Initialize Chroma client with persistence
    chroma_client = chromadb.PersistentClient(
        path=persist_dir,
        settings=Settings(
            anonymized_telemetry=False,
            allow_reset=True
        )
    )
    
    # Get or create collection
    try:
        collection = chroma_client.get_collection(name=collection_name)
        print(f"Found existing collection: {collection_name}")
        # Clear existing collection for re-indexing
        chroma_client.delete_collection(name=collection_name)
        print(f"Deleted existing collection for re-indexing")
    except Exception:
        pass
    
    collection = chroma_client.create_collection(
        name=collection_name,
        metadata={"description": "Knowledge base documents"}
    )
    
    # Process documents
    data_path = Path(data_dir)
    if not data_path.exists():
        raise FileNotFoundError(f"Data directory not found: {data_dir}")
    
    supported_extensions = {'.pdf', '.txt', '.md'}
    document_files = [
        f for f in data_path.iterdir()
        if f.is_file() and f.suffix.lower() in supported_extensions
    ]
    
    if not document_files:
        print(f"No supported documents found in {data_dir}")
        return
    
    print(f"Found {len(document_files)} document(s) to ingest")
    
    all_chunks = []
    all_metadatas = []
    all_ids = []
    
    chunk_counter = 0
    
    for doc_path in document_files:
        print(f"Processing: {doc_path.name}")
        
        try:
            # Extract text
            text = extract_text(doc_path)
            
            if not text.strip():
                print(f"  Warning: {doc_path.name} appears to be empty, skipping")
                continue
            
            # Chunk text
            chunks = chunk_text(text, chunk_size=800, overlap=100)
            print(f"  Created {len(chunks)} chunk(s)")
            
            # Prepare metadata for each chunk
            for i, chunk in enumerate(chunks):
                metadata = {
                    "source": doc_path.name,
                    "chunk_id": i,
                    "start_char": 0,  # Simplified - could track actual positions
                    "end_char": len(chunk)
                }
                
                chunk_id = f"{doc_path.stem}_{i}_{chunk_counter}"
                
                all_chunks.append(chunk)
                all_metadatas.append(metadata)
                all_ids.append(chunk_id)
                
                chunk_counter += 1
        
        except Exception as e:
            print(f"  Error processing {doc_path.name}: {e}")
            continue
    
    if not all_chunks:
        print("No chunks to index. Exiting.")
        return
    
    print(f"\nTotal chunks to index: {len(all_chunks)}")
    
    # Generate embeddings and add to Chroma
    print("Generating embeddings...")
    try:
        # Generate embeddings using OpenAI
        embeddings_list = embeddings.embed_documents(all_chunks)
        
        print("Adding chunks to Chroma collection...")
        collection.add(
            embeddings=embeddings_list,
            documents=all_chunks,
            metadatas=all_metadatas,
            ids=all_ids
        )
        
        print(f"Successfully indexed {len(all_chunks)} chunks from {len(document_files)} document(s)")
        print(f"Chroma DB persisted to: {persist_dir}")
        
    except Exception as e:
        print(f"Error during indexing: {e}")
        raise


def main():
    """Main entry point for ingestion."""
    import argparse
    
    parser = argparse.ArgumentParser(description="Ingest documents into Chroma vector store")
    parser.add_argument(
        "--data-dir",
        type=str,
        default="data/sample_docs",
        help="Directory containing documents to ingest"
    )
    parser.add_argument(
        "--persist-dir",
        type=str,
        default="chroma_db",
        help="Directory to persist Chroma database"
    )
    parser.add_argument(
        "--collection",
        type=str,
        default="kb_documents",
        help="Name of Chroma collection"
    )
    
    args = parser.parse_args()
    
    ingest_documents(
        data_dir=args.data_dir,
        persist_dir=args.persist_dir,
        collection_name=args.collection
    )


if __name__ == "__main__":
    main()

