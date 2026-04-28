import PyPDF2
import os
from pathlib import Path
import logging

logger = logging.getLogger(__name__)

class FileParser:
    """Parse various file formats to extract text"""
    
    SUPPORTED_FORMATS = {'.pdf', '.txt', '.docx', '.doc'}
    
    @staticmethod
    def parse_file(file_path):
        """
        Parse file and extract text content
        
        Args:
            file_path (str): Path to the file
            
        Returns:
            tuple: (extracted_text, metadata)
        """
        file_ext = Path(file_path).suffix.lower()
        
        if file_ext == '.pdf':
            return FileParser._parse_pdf(file_path)
        elif file_ext == '.txt':
            return FileParser._parse_txt(file_path)
        elif file_ext in {'.docx', '.doc'}:
            return FileParser._parse_docx(file_path)
        else:
            raise ValueError(f"Unsupported file format: {file_ext}")
    
    @staticmethod
    def _parse_pdf(file_path):
        """Extract text from PDF"""
        try:
            text = ""
            metadata = {'total_pages': 0, 'page_breaks': []}
            page_number = 0
            
            with open(file_path, 'rb') as pdf_file:
                pdf_reader = PyPDF2.PdfReader(pdf_file)
                metadata['total_pages'] = len(pdf_reader.pages)
                
                for page_num, page in enumerate(pdf_reader.pages):
                    page_text = page.extract_text()
                    if page_text:
                        if text:
                            metadata['page_breaks'].append(len(text))
                        text += f"\n[Page {page_num + 1}]\n" + page_text + "\n"
                    page_number = page_num + 1
            
            return text, metadata
        except Exception as e:
            logger.error(f"Error parsing PDF {file_path}: {str(e)}")
            raise
    
    @staticmethod
    def _parse_txt(file_path):
        """Extract text from TXT file"""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                text = f.read()
            metadata = {'total_pages': 1}
            return text, metadata
        except Exception as e:
            logger.error(f"Error parsing TXT {file_path}: {str(e)}")
            raise
    
    @staticmethod
    def _parse_docx(file_path):
        """Extract text from DOCX file"""
        try:
            from docx import Document
            
            doc = Document(file_path)
            text = "\n".join([para.text for para in doc.paragraphs])
            metadata = {'total_pages': len(doc.paragraphs)}
            return text, metadata
        except ImportError:
            logger.warning("python-docx not installed, cannot parse DOCX files")
            raise
        except Exception as e:
            logger.error(f"Error parsing DOCX {file_path}: {str(e)}")
            raise

class TextCleaner:
    """Clean and normalize extracted text"""
    
    @staticmethod
    def clean_text(text):
        """
        Clean text content
        
        Args:
            text (str): Raw text
            
        Returns:
            str: Cleaned text
        """
        if not text:
            return ""
        
        # Remove extra whitespace
        text = ' '.join(text.split())
        
        # Remove special characters but keep common punctuation
        text = text.replace('\r', '')
        
        return text
    
    @staticmethod
    def remove_boilerplate(text):
        """Remove common boilerplate text"""
        # Remove multiple line breaks
        lines = text.split('\n')
        lines = [line.strip() for line in lines if line.strip()]
        return '\n'.join(lines)

class TextChunker:
    """Split text into meaningful chunks with overlap"""
    
    def __init__(self, chunk_size=500, overlap=100):
        """
        Initialize chunker
        
        Args:
            chunk_size (int): Size of each chunk in characters
            overlap (int): Number of overlapping characters between chunks
        """
        self.chunk_size = chunk_size
        self.overlap = overlap
    
    def chunk_text(self, text, metadata=None):
        """
        Split text into chunks
        
        Args:
            text (str): Text to chunk
            metadata (dict): Additional metadata like page numbers
            
        Returns:
            list: List of chunks with metadata
        """
        if not text:
            return []
        
        chunks = []
        start = 0
        
        while start < len(text):
            # Find chunk end
            end = start + self.chunk_size
            
            # Try to break at sentence boundary
            if end < len(text):
                # Look for sentence end within reasonable distance
                sentence_end = text.rfind('.', max(start, end - 100), end)
                if sentence_end > start:
                    end = sentence_end + 1
                else:
                    # Try to break at space
                    space = text.rfind(' ', max(start, end - 50), end)
                    if space > start:
                        end = space
            
            chunk_text = text[start:end].strip()
            if chunk_text:  # Only add non-empty chunks
                chunks.append({
                    'content': chunk_text,
                    'start_char': start,
                    'end_char': end,
                    'metadata': metadata or {}
                })
            
            start = end - self.overlap
        
        return chunks
    
    def chunk_by_sentences(self, text, target_chunk_size=500):
        """
        Chunk text by sentences for better semantic boundaries
        
        Args:
            text (str): Text to chunk
            target_chunk_size (int): Target size for each chunk
            
        Returns:
            list: List of chunks
        """
        import re
        
        # Split by sentence
        sentences = re.split(r'(?<=[.!?])\s+', text)
        
        chunks = []
        current_chunk = ""
        
        for sentence in sentences:
            if len(current_chunk) + len(sentence) <= target_chunk_size:
                current_chunk += " " + sentence if current_chunk else sentence
            else:
                if current_chunk:
                    chunks.append({
                        'content': current_chunk.strip(),
                        'metadata': {}
                    })
                current_chunk = sentence
        
        if current_chunk:
            chunks.append({
                'content': current_chunk.strip(),
                'metadata': {}
            })
        
        return chunks
