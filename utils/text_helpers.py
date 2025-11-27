"""Text extraction and chunking utilities."""

import re
from pathlib import Path
from typing import List


def extract_text(path: Path) -> str:
    """
    Extract text from a file (PDF, TXT, or MD).
    
    Args:
        path: Path to the file
        
    Returns:
        Extracted text as a string
        
    Raises:
        ValueError: If file format is not supported
        FileNotFoundError: If file does not exist
    """
    path = Path(path)
    
    if not path.exists():
        raise FileNotFoundError(f"File not found: {path}")
    
    suffix = path.suffix.lower()
    
    if suffix == '.pdf':
        return _extract_from_pdf(path)
    elif suffix in ['.txt', '.md']:
        return _extract_from_text_file(path)
    else:
        raise ValueError(f"Unsupported file format: {suffix}. Supported: .pdf, .txt, .md")


def _extract_from_pdf(path: Path) -> str:
    """Extract text from PDF using pdfplumber."""
    try:
        import pdfplumber
    except ImportError:
        raise ImportError("pdfplumber is required for PDF extraction. Install with: pip install pdfplumber")
    
    text_parts = []
    try:
        with pdfplumber.open(path) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)
    except Exception as e:
        # Fallback to PyPDF2 if pdfplumber fails
        try:
            import PyPDF2
            with open(path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page in pdf_reader.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text_parts.append(page_text)
        except Exception as fallback_error:
            raise RuntimeError(f"Failed to extract text from PDF: {e}. Fallback also failed: {fallback_error}")
    
    return '\n\n'.join(text_parts)


def _extract_from_text_file(path: Path) -> str:
    """Extract text from plain text or markdown file."""
    encodings = ['utf-8', 'latin-1', 'cp1252']
    
    for encoding in encodings:
        try:
            with open(path, 'r', encoding=encoding) as f:
                return f.read()
        except UnicodeDecodeError:
            continue
        except Exception as e:
            raise RuntimeError(f"Error reading file {path}: {e}")
    
    raise RuntimeError(f"Could not decode file {path} with any of the tried encodings")


def normalize_text(text: str) -> str:
    """
    Normalize text by removing excessive whitespace.
    
    Args:
        text: Input text
        
    Returns:
        Normalized text
    """
    # Replace multiple whitespace characters with a single space
    text = re.sub(r'\s+', ' ', text)
    # Remove leading/trailing whitespace from each line
    text = '\n'.join(line.strip() for line in text.split('\n'))
    # Remove empty lines (more than 2 consecutive newlines)
    text = re.sub(r'\n{3,}', '\n\n', text)
    return text.strip()


def chunk_text(text: str, chunk_size: int = 800, overlap: int = 100) -> List[str]:
    """
    Split text into overlapping chunks.
    
    Uses word count as a proxy for tokens (approximately 1 token = 0.75 words).
    
    Args:
        text: Text to chunk
        chunk_size: Target chunk size in tokens (default 800, which is ~600 words)
        overlap: Number of tokens to overlap between chunks (default 100, which is ~75 words)
        
    Returns:
        List of text chunks
    """
    # Normalize text first
    text = normalize_text(text)
    
    # Approximate tokens: 1 token ≈ 0.75 words (conservative estimate)
    # So chunk_size tokens ≈ chunk_size * 0.75 words
    target_word_count = int(chunk_size * 0.75)
    overlap_word_count = int(overlap * 0.75)
    
    words = text.split()
    
    if len(words) <= target_word_count:
        return [text]
    
    chunks = []
    start = 0
    
    while start < len(words):
        end = start + target_word_count
        chunk_words = words[start:end]
        chunk_text_str = ' '.join(chunk_words)
        chunks.append(chunk_text_str)
        
        # Move start position forward, accounting for overlap
        if end >= len(words):
            break
        start = end - overlap_word_count
    
    return chunks

