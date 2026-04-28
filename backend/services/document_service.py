import os
import logging
from datetime import datetime
from backend.utils.file_parser import FileParser, TextCleaner, TextChunker
from backend.models.database import db, Document, DocumentEmbedding

logger = logging.getLogger(__name__)

class DocumentProcessingService:
    """Service for processing uploaded documents"""
    
    def __init__(self, embedding_service, vector_store, chunk_size=500, chunk_overlap=100):
        """
        Initialize document processing service
        
        Args:
            embedding_service: Embedding service instance
            vector_store: Vector store instance
            chunk_size (int): Size of text chunks
            chunk_overlap (int): Overlap between chunks
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store
        self.parser = FileParser()
        self.cleaner = TextCleaner()
        self.chunker = TextChunker(chunk_size=chunk_size, overlap=chunk_overlap)
    
    def process_document(self, document_id, file_path, user_id):
        """
        Process uploaded document
        
        Args:
            document_id (int): Document ID from database
            file_path (str): Path to uploaded file
            user_id (int): User ID
            
        Returns:
            dict: Processing result with metadata
        """
        try:
            # Get document from database
            document = Document.query.get(document_id)
            if not document:
                raise ValueError(f"Document {document_id} not found")
            
            logger.info(f"Processing document: {document.original_filename}")
            
            # 1. Parse file
            text, parse_metadata = self.parser.parse_file(file_path)
            logger.info(f"Extracted {len(text)} characters from file")
            
            # 2. Clean text
            text = self.cleaner.remove_boilerplate(text)
            text = self.cleaner.clean_text(text)
            
            # 3. Chunk text
            chunks = self.chunker.chunk_by_sentences(text)
            logger.info(f"Created {len(chunks)} chunks")
            
            if not chunks:
                raise ValueError("No text content could be extracted")
            
            # 4. Generate embeddings
            chunk_texts = [chunk['content'] for chunk in chunks]
            embeddings = self.embedding_service.generate_embeddings(chunk_texts)
            
            # 5. Prepare metadata for vector store
            metadata_list = []
            for chunk_idx, (chunk, embedding) in enumerate(zip(chunks, embeddings)):
                metadata = {
                    'document_id': document_id,
                    'document_name': document.original_filename,
                    'chunk_index': chunk_idx,
                    'content': chunk['content'],
                    'page_number': parse_metadata.get('metadata', {}).get('page_number', None),
                    'chunk_size': len(chunk['content']),
                    'created_at': datetime.utcnow().isoformat()
                }
                metadata_list.append(metadata)
            
            # 6. Add to vector store
            self.vector_store.add_vectors(embeddings, metadata_list)
            
            # 7. Store embedding metadata in database
            for chunk_idx, metadata in enumerate(metadata_list):
                embedding = DocumentEmbedding(
                    document_id=document_id,
                    chunk_index=chunk_idx,
                    chunk_text=metadata['content'],
                    page_number=metadata.get('page_number'),
                )
                db.session.add(embedding)
            
            # 8. Update document status
            document.is_processed = True
            document.chunks_count = len(chunks)
            document.total_pages = parse_metadata.get('total_pages', 1)
            document.updated_at = datetime.utcnow()
            db.session.commit()
            
            logger.info(f"Successfully processed document {document_id}")
            
            return {
                'success': True,
                'document_id': document_id,
                'chunks_created': len(chunks),
                'total_pages': parse_metadata.get('total_pages', 1),
                'message': f'Document processed successfully. Created {len(chunks)} chunks.'
            }
        
        except Exception as e:
            logger.error(f"Error processing document: {str(e)}")
            db.session.rollback()
            return {
                'success': False,
                'error': str(e),
                'message': f'Error processing document: {str(e)}'
            }
    
    def reprocess_document(self, document_id):
        """Reprocess an existing document"""
        try:
            document = Document.query.get(document_id)
            if not document:
                raise ValueError(f"Document {document_id} not found")
            
            file_path = document.file_path
            if not os.path.exists(file_path):
                raise ValueError(f"File not found: {file_path}")
            
            # Remove old embeddings
            self.vector_store.delete_document_vectors(document_id)
            DocumentEmbedding.query.filter_by(document_id=document_id).delete()
            db.session.commit()
            
            # Reprocess
            return self.process_document(document_id, file_path, document.user_id)
        
        except Exception as e:
            logger.error(f"Error reprocessing document: {str(e)}")
            return {
                'success': False,
                'error': str(e)
            }
