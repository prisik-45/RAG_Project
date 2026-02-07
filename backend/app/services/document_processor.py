"""
Document processing service for PDF and DOCX files.
Handles parsing, text extraction, and intelligent chunking.
"""
import logging
from typing import List, Tuple
from pathlib import Path
import PyPDF2
from docx import Document
from app.config import settings

logger = logging.getLogger(__name__)


class DocumentProcessor:
    """Processes documents and creates text chunks for embedding."""
    
    def __init__(self):
        self.chunk_size = settings.CHUNK_SIZE
        self.chunk_overlap = settings.CHUNK_OVERLAP
    
    def process_file(self, file_path: str, filename: str) -> Tuple[List[str], dict]:
        """
        Process a document file and return text chunks with metadata.
        
        Args:
            file_path: Path to the uploaded file
            filename: Original filename
            
        Returns:
            Tuple of (list of text chunks, metadata dict)
            
        Raises:
            ValueError: If file type is not supported
        """
        file_extension = Path(filename).suffix.lower()
        
        if file_extension == '.pdf':
            text = self._extract_pdf_text(file_path)
        elif file_extension in ['.docx', '.doc']:
            text = self._extract_docx_text(file_path)
        else:
            raise ValueError(f"Unsupported file type: {file_extension}")
        
        # Clean and normalize text
        text = self._clean_text(text)
        
        # Create chunks
        chunks = self._create_chunks(text)
        
        metadata = {
            "filename": filename,
            "file_type": file_extension,
            "total_chunks": len(chunks),
            "original_length": len(text)
        }
        
        logger.info(f"Processed {filename}: {len(chunks)} chunks created from {len(text)} characters")
        
        return chunks, metadata
    
    def _extract_pdf_text(self, file_path: str) -> str:
        """Extract text from PDF file."""
        text = ""
        try:
            with open(file_path, 'rb') as file:
                pdf_reader = PyPDF2.PdfReader(file)
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        text += f"\n--- Page {page_num + 1} ---\n{page_text}"
            
            logger.info(f"Extracted {len(text)} characters from PDF with {len(pdf_reader.pages)} pages")
            return text
        except Exception as e:
            logger.error(f"Error extracting PDF text: {e}")
            raise ValueError(f"Failed to extract PDF text: {str(e)}")
    
    def _extract_docx_text(self, file_path: str) -> str:
        """Extract text from DOCX file."""
        try:
            doc = Document(file_path)
            text = "\n\n".join([paragraph.text for paragraph in doc.paragraphs if paragraph.text.strip()])
            
            logger.info(f"Extracted {len(text)} characters from DOCX with {len(doc.paragraphs)} paragraphs")
            return text
        except Exception as e:
            logger.error(f"Error extracting DOCX text: {e}")
            raise ValueError(f"Failed to extract DOCX text: {str(e)}")
    
    def _clean_text(self, text: str) -> str:
        """Clean and normalize text."""
        # Remove excessive whitespace
        text = " ".join(text.split())
        
        # Remove special characters that might cause issues
        text = text.replace('\x00', '')
        
        return text.strip()
    
    def _create_chunks(self, text: str) -> List[str]:
        """
        Create overlapping chunks from text.
        
        Args:
            text: Input text to chunk
            
        Returns:
            List of text chunks
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        text_length = len(text)
        
        while start < text_length:
            # Calculate end position
            end = start + self.chunk_size
            
            # If this is not the last chunk, try to break at a sentence or word boundary
            if end < text_length:
                # Look for sentence boundary (. ! ?)
                sentence_end = max(
                    text.rfind('. ', start, end),
                    text.rfind('! ', start, end),
                    text.rfind('? ', start, end)
                )
                
                if sentence_end != -1 and sentence_end > start + self.chunk_size // 2:
                    end = sentence_end + 1
                else:
                    # Look for word boundary
                    space_pos = text.rfind(' ', start, end)
                    if space_pos != -1 and space_pos > start + self.chunk_size // 2:
                        end = space_pos
            
            # Extract chunk
            chunk = text[start:end].strip()
            if chunk:
                chunks.append(chunk)
            
            # Move start position with overlap
            start = end - self.chunk_overlap
            
            # Prevent infinite loop
            if start <= 0 or start >= text_length:
                break
        
        logger.debug(f"Created {len(chunks)} chunks from text of length {text_length}")
        
        return chunks


# Global instance
document_processor = DocumentProcessor()
