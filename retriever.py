"""Retrieval and QA chain for querying the knowledge base."""

import os
from typing import Dict, List, Any, Optional
from pathlib import Path

import chromadb
from chromadb.config import Settings

# Import LangChain components - try newer package first, fallback to older
try:
    from langchain_openai import OpenAIEmbeddings, ChatOpenAI
except ImportError:
    from langchain.embeddings import OpenAIEmbeddings
    from langchain.chat_models import ChatOpenAI

try:
    from langchain_core.messages import HumanMessage, SystemMessage
except ImportError:
    from langchain.schema import HumanMessage, SystemMessage


def get_retriever(persist_dir: str = "chroma_db", k: int = 4, collection_name: str = "kb_documents"):
    """
    Get a retriever object for querying the Chroma database.
    
    Args:
        persist_dir: Directory where Chroma database is persisted
        k: Number of documents to retrieve
        
    Returns:
        Tuple of (collection, embeddings) for retrieval
    """
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError(
            "OPENAI_API_KEY environment variable not set. "
            "Please set it before running retrieval."
        )
    
    # Initialize embeddings - try different parameter names for compatibility
    try:
        embeddings = OpenAIEmbeddings(openai_api_key=api_key)
    except TypeError:
        # Fallback for newer versions that might use different parameter name
        embeddings = OpenAIEmbeddings(api_key=api_key)
    
    chroma_client = chromadb.PersistentClient(
        path=persist_dir,
        settings=Settings(anonymized_telemetry=False)
    )
    
    try:
        collection = chroma_client.get_collection(name=collection_name)
    except Exception as e:
        raise RuntimeError(
            f"Collection '{collection_name}' not found in {persist_dir}. "
            f"Please run ingestion first. Error: {e}"
        )
    
    return collection, embeddings, k


def answer_query(
    query: str,
    k: int = 4,
    persist_dir: str = "chroma_db",
    collection_name: str = "kb_documents",
    model_name: Optional[str] = None,
    similarity_threshold: float = 0.7
) -> Dict[str, Any]:
    """
    Answer a query by retrieving relevant chunks and calling an LLM.
    
    Args:
        query: User query string
        k: Number of chunks to retrieve
        persist_dir: Directory where Chroma database is persisted
        collection_name: Name of Chroma collection
        model_name: OpenAI model to use (defaults to gpt-4o-mini or env var LLM_MODEL)
        similarity_threshold: Minimum similarity score for confidence (0-1)
        
    Returns:
        Dictionary with keys:
            - answer: str - LLM-generated answer
            - sources: List[Dict] - List of source documents with metadata
            - raw_llm_response: str - Raw LLM response
            - confidence: str - "high" or "low" based on similarity scores
    """
    # Get model name from env or use default
    if model_name is None:
        model_name = os.getenv("LLM_MODEL", "gpt-4o-mini")
    
    # Get retriever
    collection, embeddings, _ = get_retriever(persist_dir=persist_dir, k=k, collection_name=collection_name)
    
    # Generate query embedding
    query_embedding = embeddings.embed_query(query)
    
    # Retrieve top-k documents
    results = collection.query(
        query_embeddings=[query_embedding],
        n_results=k
    )
    
    # Extract retrieved documents and metadata
    retrieved_docs = results['documents'][0] if results['documents'] else []
    retrieved_metadatas = results['metadatas'][0] if results['metadatas'] else []
    retrieved_distances = results['distances'][0] if results['distances'] else []
    retrieved_ids = results['ids'][0] if results['ids'] else []
    
    if not retrieved_docs:
        return {
            "answer": "I couldn't find any relevant information in the knowledge base to answer your question.",
            "sources": [],
            "raw_llm_response": "",
            "confidence": "low"
        }
    
    # Check confidence based on similarity scores
    # Chroma returns distances (lower is better), so we convert to similarity
    # For cosine distance: similarity = 1 - distance
    avg_similarity = 1.0 - (sum(retrieved_distances) / len(retrieved_distances)) if retrieved_distances else 0.0
    confidence = "high" if avg_similarity >= similarity_threshold else "low"
    
    # Build context for LLM
    context_parts = []
    source_list = []
    
    for i, (doc, metadata, distance, doc_id) in enumerate(
        zip(retrieved_docs, retrieved_metadatas, retrieved_distances, retrieved_ids)
    ):
        similarity = 1.0 - distance
        source_name = metadata.get('source', 'unknown')
        chunk_id = metadata.get('chunk_id', i)
        
        context_parts.append(
            f"[Source: {source_name}, Chunk ID: {chunk_id}, Relevance: {similarity:.2f}]\n"
            f"{doc}\n"
        )
        
        source_list.append({
            "source": source_name,
            "chunk_id": chunk_id,
            "text_excerpt": doc[:200] + "..." if len(doc) > 200 else doc,
            "similarity": similarity,
            "doc_id": doc_id
        })
    
    context = "\n---\n".join(context_parts)
    
    # Create prompt template
    prompt_template = """You are a helpful assistant that answers questions based on the provided context from a knowledge base.

CONTEXT FROM KNOWLEDGE BASE:
{context}

USER QUESTION: {question}

INSTRUCTIONS:
1. Answer the question concisely using ONLY the information provided in the context above.
2. If the context does not contain enough information to answer the question, say so clearly.
3. Do not hallucinate or make up information that is not in the context.
4. Cite your sources by referencing the source file names and chunk IDs from the context.
5. At the end of your answer, include a "SOURCES:" section listing the file names and chunk IDs you used.

Your answer:"""
    
    prompt = prompt_template.format(
        context=context,
        question=query
    )
    
    # Call LLM
    api_key = os.getenv("OPENAI_API_KEY")
    if not api_key:
        raise ValueError("OPENAI_API_KEY environment variable not set")
    
    try:
        # Try with model_name first (older langchain), then model (newer)
        try:
            llm = ChatOpenAI(
                model_name=model_name,
                openai_api_key=api_key,
                temperature=0.0
            )
        except TypeError:
            llm = ChatOpenAI(
                model=model_name,
                openai_api_key=api_key,
                temperature=0.0
            )
        
        messages = [
            SystemMessage(content="You are a helpful assistant that answers questions based on provided context."),
            HumanMessage(content=prompt)
        ]
        
        response = llm(messages)
        answer = response.content
        
    except Exception as e:
        # Fallback to alternative model if primary fails
        fallback_models = ["gpt-4o", "gpt-3.5-turbo"]
        answer = None
        
        for fallback_model in fallback_models:
            if fallback_model == model_name:
                continue
            try:
                print(f"Trying fallback model: {fallback_model}")
                try:
                    llm = ChatOpenAI(
                        model_name=fallback_model,
                        openai_api_key=api_key,
                        temperature=0.0
                    )
                except TypeError:
                    llm = ChatOpenAI(
                        model=fallback_model,
                        openai_api_key=api_key,
                        temperature=0.0
                    )
                messages = [
                    SystemMessage(content="You are a helpful assistant that answers questions based on provided context."),
                    HumanMessage(content=prompt)
                ]
                response = llm(messages)
                answer = response.content
                break
            except Exception:
                continue
        
        if answer is None:
            raise RuntimeError(f"Failed to get response from LLM. Error: {e}")
    
    return {
        "answer": answer,
        "sources": source_list,
        "raw_llm_response": answer,
        "confidence": confidence,
        "avg_similarity": avg_similarity
    }

