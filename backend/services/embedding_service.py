import numpy as np
import faiss
import os
import json
import logging
from sentence_transformers import SentenceTransformer
from pathlib import Path

logger = logging.getLogger(__name__)

class EmbeddingService:
    """Generate and manage embeddings using Sentence Transformers"""
    
    def __init__(self, model_name='sentence-transformers/all-MiniLM-L6-v2', cache_path='data/embeddings_cache'):
        """
        Initialize embedding service
        
        Args:
            model_name (str): Name of the sentence transformer model
            cache_path (str): Path to cache embeddings
        """
        self.model_name = model_name
        self.cache_path = cache_path
        self.model = SentenceTransformer(model_name)
        self.embedding_dim = self.model.get_sentence_embedding_dimension()
        Path(cache_path).mkdir(parents=True, exist_ok=True)
        logger.info(f"Initialized embedding service with model: {model_name}")
    
    def generate_embeddings(self, texts):
        """
        Generate embeddings for texts
        
        Args:
            texts (list): List of text strings
            
        Returns:
            np.ndarray: Array of embeddings
        """
        try:
            embeddings = self.model.encode(texts, normalize_embeddings=True)
            return embeddings
        except Exception as e:
            logger.error(f"Error generating embeddings: {str(e)}")
            raise
    
    def generate_embedding(self, text):
        """Generate embedding for single text"""
        return self.generate_embeddings([text])[0]
    
    def get_embedding_dimension(self):
        """Get embedding dimension"""
        return self.embedding_dim

class VectorStore:
    """Manage FAISS vector database for efficient similarity search"""
    
    def __init__(self, index_path='data/faiss_index', embedding_dim=384):
        """
        Initialize vector store
        
        Args:
            index_path (str): Path to store FAISS index
            embedding_dim (int): Dimension of embeddings
        """
        self.index_path = index_path
        self.embedding_dim = embedding_dim
        self.index = None
        self.metadata = {}  # Store chunk metadata
        Path(index_path).parent.mkdir(parents=True, exist_ok=True)
        self._load_or_create_index()
    
    def _load_or_create_index(self):
        """Load existing index or create new one"""
        index_file = os.path.join(self.index_path, 'index.faiss')
        metadata_file = os.path.join(self.index_path, 'metadata.json')
        
        if os.path.exists(index_file):
            self.index = faiss.read_index(index_file)
            with open(metadata_file, 'r') as f:
                self.metadata = json.load(f)
            logger.info(f"Loaded FAISS index with {self.index.ntotal} vectors")
        else:
            # Create new index
            self.index = faiss.IndexFlatL2(self.embedding_dim)
            logger.info("Created new FAISS index")
    
    def add_vectors(self, embeddings, metadata_list):
        """
        Add vectors to index
        
        Args:
            embeddings (np.ndarray): Embedding vectors
            metadata_list (list): List of metadata dicts
        """
        try:
            # Convert to float32 for FAISS
            embeddings = embeddings.astype(np.float32)
            
            start_idx = self.index.ntotal
            self.index.add(embeddings)
            
            # Store metadata
            for i, metadata in enumerate(metadata_list):
                self.metadata[str(start_idx + i)] = metadata
            
            self._save_index()
            logger.info(f"Added {len(embeddings)} vectors to index")
        except Exception as e:
            logger.error(f"Error adding vectors: {str(e)}")
            raise
    
    def search(self, query_embedding, top_k=5):
        """
        Search for similar vectors
        
        Args:
            query_embedding (np.ndarray): Query embedding
            top_k (int): Number of results to return
            
        Returns:
            list: List of (distance, metadata) tuples
        """
        if self.index.ntotal == 0:
            return []
        
        query_embedding = query_embedding.astype(np.float32).reshape(1, -1)
        distances, indices = self.index.search(query_embedding, min(top_k, self.index.ntotal))
        
        results = []
        for distance, idx in zip(distances[0], indices[0]):
            if idx >= 0:  # Valid index
                metadata = self.metadata.get(str(idx), {})
                results.append({
                    'distance': float(distance),
                    'similarity': 1 / (1 + float(distance)),  # Convert distance to similarity
                    'index': int(idx),
                    'metadata': metadata
                })
        
        return results
    
    def _save_index(self):
        """Save index to disk"""
        os.makedirs(self.index_path, exist_ok=True)
        faiss.write_index(self.index, os.path.join(self.index_path, 'index.faiss'))
        with open(os.path.join(self.index_path, 'metadata.json'), 'w') as f:
            json.dump(self.metadata, f)
    
    def delete_document_vectors(self, document_id):
        """Remove vectors associated with a document"""
        # Note: FAISS doesn't support deletion, so we'd need to rebuild
        # For now, we mark as deleted in metadata
        for idx, metadata in self.metadata.items():
            if metadata.get('document_id') == document_id:
                metadata['deleted'] = True
        self._save_index()

class RetrieverService:
    """Service for retrieving relevant chunks from documents"""
    
    def __init__(self, embedding_service, vector_store):
        """
        Initialize retriever
        
        Args:
            embedding_service: Embedding service instance
            vector_store: Vector store instance
        """
        self.embedding_service = embedding_service
        self.vector_store = vector_store
    
    def retrieve(self, query, top_k=5, min_similarity=0.3):
        """
        Retrieve relevant chunks for a query
        
        Args:
            query (str): User query
            top_k (int): Number of results to return
            min_similarity (float): Minimum similarity threshold
            
        Returns:
            list: List of relevant chunks with metadata
        """
        try:
            # Generate query embedding
            query_embedding = self.embedding_service.generate_embedding(query)
            
            # Search vector store
            results = self.vector_store.search(query_embedding, top_k=top_k*2)
            
            # Filter by similarity threshold and remove deleted
            filtered_results = []
            for result in results:
                if result['similarity'] >= min_similarity and not result['metadata'].get('deleted'):
                    filtered_results.append({
                        'content': result['metadata'].get('content', ''),
                        'document_id': result['metadata'].get('document_id'),
                        'document_name': result['metadata'].get('document_name'),
                        'page_number': result['metadata'].get('page_number'),
                        'similarity': result['similarity'],
                        'index': result['index']
                    })
            
            return filtered_results[:top_k]
        except Exception as e:
            logger.error(f"Error retrieving chunks: {str(e)}")
            raise
    
    def retrieve_with_reranking(self, query, chunks, top_k=5):
        """
        Retrieve with reranking for better results
        
        Args:
            query (str): User query
            chunks (list): Pre-filtered chunks
            top_k (int): Number of results to return
            
        Returns:
            list: Reranked results
        """
        # For now, use basic similarity ranking
        # Can be enhanced with cross-encoder reranking later
        return chunks[:top_k]
