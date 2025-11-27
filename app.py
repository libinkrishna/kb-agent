"""Streamlit app for Knowledge Base RAG Agent."""

import os
import shutil
import streamlit as st
from pathlib import Path
import subprocess
import sys

from ingest import ingest_documents
from retriever import answer_query


# Page configuration
st.set_page_config(
    page_title="Knowledge Base RAG Agent",
    page_icon="📚",
    layout="wide"
)

# Initialize session state
if 'ingested' not in st.session_state:
    st.session_state.ingested = False
if 'messages' not in st.session_state:
    st.session_state.messages = []


def check_api_key():
    """Check if OpenAI API key is available."""
    # Try environment variable first
    api_key = os.getenv("OPENAI_API_KEY")
    
    # Try Streamlit secrets
    if not api_key:
        try:
            api_key = st.secrets.get("OPENAI_API_KEY")
        except Exception:
            pass
    
    return api_key is not None, api_key


def main():
    """Main Streamlit app."""
    st.title("📚 Knowledge Base RAG Agent")
    st.markdown("Upload documents, index them, and ask questions using retrieval-augmented generation.")
    
    # Check API key
    has_api_key, api_key = check_api_key()
    
    if not has_api_key:
        st.error(
            "⚠️ **OPENAI_API_KEY not found.**\n\n"
            "Please set your OpenAI API key:\n"
            "1. Set environment variable: `export OPENAI_API_KEY='your-key'`\n"
            "2. Or add to `.streamlit/secrets.toml`: `OPENAI_API_KEY = 'your-key'`\n\n"
            "See README.md for more details."
        )
        st.stop()
    
    # Sidebar for settings and info
    with st.sidebar:
        st.header("⚙️ Settings")
        
        # Model selection
        model_options = ["gpt-4o-mini", "gpt-4o", "gpt-3.5-turbo"]
        default_model = os.getenv("LLM_MODEL", "gpt-4o-mini")
        selected_model = st.selectbox(
            "LLM Model",
            options=model_options,
            index=model_options.index(default_model) if default_model in model_options else 0
        )
        
        # Number of chunks to retrieve
        k_value = st.slider("Number of chunks to retrieve (k)", min_value=1, max_value=10, value=4)
        
        # Similarity threshold
        similarity_threshold = st.slider(
            "Similarity threshold for confidence",
            min_value=0.0,
            max_value=1.0,
            value=0.7,
            step=0.1
        )
        
        st.divider()
        
        # Debug panel toggle
        show_debug = st.checkbox("Show debug panel", value=False)
        
        st.divider()
        
        # Status
        st.header("📊 Status")
        if Path("chroma_db").exists():
            st.success("✅ Chroma DB exists")
            st.session_state.ingested = True
        else:
            st.warning("⚠️ Chroma DB not found. Please ingest documents first.")
            st.session_state.ingested = False
        
        st.divider()
        
        # Instructions
        st.header("📖 Instructions")
        st.markdown("""
        1. **Upload** documents (PDF, TXT, or MD)
        2. Click **Ingest** to index documents
        3. Enter your **question** and click **Ask**
        4. View the answer and sources
        """)
    
    # Main content area
    tab1, tab2 = st.tabs(["📤 Upload & Ingest", "💬 Query"])
    
    with tab1:
        st.header("Upload and Ingest Documents")
        
        st.markdown("""
        Upload your documents here. Supported formats: PDF, TXT, MD
        """)
        
        # File uploader
        uploaded_files = st.file_uploader(
            "Choose files to upload",
            type=['pdf', 'txt', 'md'],
            accept_multiple_files=True
        )
        
        if uploaded_files:
            st.write(f"**{len(uploaded_files)} file(s) selected**")
            for file in uploaded_files:
                st.write(f"- {file.name} ({file.size} bytes)")
        
        col1, col2 = st.columns([1, 4])
        
        with col1:
            ingest_button = st.button("🔍 Ingest", type="primary", use_container_width=True)
        
        with col2:
            reindex_button = st.button("🔄 Re-index All", use_container_width=True)
        
        if ingest_button or reindex_button:
            if not uploaded_files:
                st.error("Please upload at least one file before ingesting.")
            else:
                # Save uploaded files
                data_dir = Path("data/sample_docs")
                data_dir.mkdir(parents=True, exist_ok=True)
                
                # Clear existing files if re-indexing
                if reindex_button:
                    for existing_file in data_dir.glob("*"):
                        if existing_file.is_file():
                            existing_file.unlink()
                
                # Save new files
                saved_files = []
                for uploaded_file in uploaded_files:
                    file_path = data_dir / uploaded_file.name
                    with open(file_path, "wb") as f:
                        f.write(uploaded_file.getbuffer())
                    saved_files.append(file_path)
                
                st.info(f"Saved {len(saved_files)} file(s) to {data_dir}")
                
                # Run ingestion
                with st.spinner("Ingesting documents... This may take a moment."):
                    try:
                        # Set API key for ingestion
                        os.environ["OPENAI_API_KEY"] = api_key
                        
                        ingest_documents(
                            data_dir=str(data_dir),
                            persist_dir="chroma_db"
                        )
                        
                        st.success("✅ Documents ingested successfully!")
                        st.session_state.ingested = True
                        st.rerun()
                    except Exception as e:
                        st.error(f"❌ Error during ingestion: {e}")
                        st.exception(e)
    
    with tab2:
        st.header("Ask Questions")
        
        if not st.session_state.ingested and not Path("chroma_db").exists():
            st.warning("⚠️ Please ingest documents first in the 'Upload & Ingest' tab.")
        else:
            # Query input
            query = st.text_area(
                "Enter your question:",
                placeholder="e.g., What is the refund policy?",
                height=100
            )
            
            col1, col2 = st.columns([1, 5])
            
            with col1:
                ask_button = st.button("❓ Ask", type="primary", use_container_width=True)
            
            # Process query
            if ask_button:
                if not query.strip():
                    st.error("Please enter a question.")
                else:
                    with st.spinner("Retrieving relevant information and generating answer..."):
                        try:
                            os.environ["OPENAI_API_KEY"] = api_key
                            os.environ["LLM_MODEL"] = selected_model
                            
                            result = answer_query(
                                query=query,
                                k=k_value,
                                persist_dir="chroma_db",
                                model_name=selected_model,
                                similarity_threshold=similarity_threshold
                            )
                            
                            # Display confidence banner
                            if result.get("confidence") == "low":
                                st.warning(
                                    "⚠️ **Low confidence** — consider verifying sources. "
                                    f"Average similarity: {result.get('avg_similarity', 0):.2f}"
                                )
                            
                            # Display answer
                            st.subheader("💡 Answer")
                            st.markdown(result["answer"])
                            
                            # Display sources
                            st.subheader("📎 Sources")
                            sources = result.get("sources", [])
                            
                            if sources:
                                for i, source in enumerate(sources, 1):
                                    with st.expander(f"Source {i}: {source['source']} (Chunk {source['chunk_id']})"):
                                        st.write(f"**Similarity:** {source.get('similarity', 0):.3f}")
                                        st.write("**Excerpt:**")
                                        st.code(source.get('text_excerpt', ''), language=None)
                            else:
                                st.info("No sources found.")
                            
                            # Debug panel
                            if show_debug:
                                st.divider()
                                st.subheader("🐛 Debug Information")
                                
                                st.write("**Retrieved Chunks:**")
                                st.json({
                                    "num_sources": len(sources),
                                    "avg_similarity": result.get('avg_similarity', 0),
                                    "confidence": result.get("confidence", "unknown"),
                                    "sources": sources
                                })
                                
                                st.write("**Raw LLM Response:**")
                                st.code(result.get("raw_llm_response", ""), language=None)
                        
                        except Exception as e:
                            st.error(f"❌ Error processing query: {e}")
                            st.exception(e)
            
            # Chat history (optional)
            if st.session_state.messages:
                st.divider()
                st.subheader("💭 Recent Queries")
                for msg in st.session_state.messages[-5:]:  # Show last 5
                    with st.expander(f"Q: {msg['query'][:50]}..."):
                        st.write("**Answer:**")
                        st.markdown(msg['answer'])
                        st.write(f"**Sources:** {len(msg.get('sources', []))} found")


if __name__ == "__main__":
    main()

