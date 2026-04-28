from flask_sqlalchemy import SQLAlchemy
from datetime import datetime
from werkzeug.security import generate_password_hash, check_password_hash

db = SQLAlchemy()

class User(db.Model):
    """User model for authentication"""
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(255), nullable=False)
    full_name = db.Column(db.String(120))
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    documents = db.relationship('Document', backref='owner', lazy=True, cascade='all, delete-orphan')
    chat_history = db.relationship('ChatHistory', backref='user', lazy=True, cascade='all, delete-orphan')
    
    def set_password(self, password):
        """Hash and set password"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Verify password"""
        return check_password_hash(self.password_hash, password)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'full_name': self.full_name,
            'created_at': self.created_at.isoformat(),
        }

class Document(db.Model):
    """Document model for uploaded study materials"""
    __tablename__ = 'documents'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    filename = db.Column(db.String(255), nullable=False)
    original_filename = db.Column(db.String(255), nullable=False)
    file_path = db.Column(db.String(255), nullable=False)
    file_type = db.Column(db.String(10))  # pdf, txt, docx
    file_size = db.Column(db.Integer)  # in bytes
    total_pages = db.Column(db.Integer)  # for PDFs
    chunks_count = db.Column(db.Integer, default=0)  # number of chunks created
    is_processed = db.Column(db.Boolean, default=False)
    embedding_id = db.Column(db.String(255))  # identifier in vector DB
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # Relationships
    embeddings = db.relationship('DocumentEmbedding', backref='document', lazy=True, cascade='all, delete-orphan')
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'filename': self.original_filename,
            'file_type': self.file_type,
            'file_size': self.file_size,
            'total_pages': self.total_pages,
            'chunks_count': self.chunks_count,
            'is_processed': self.is_processed,
            'created_at': self.created_at.isoformat(),
        }

class DocumentEmbedding(db.Model):
    """Store embeddings metadata for retrieval"""
    __tablename__ = 'document_embeddings'
    
    id = db.Column(db.Integer, primary_key=True)
    document_id = db.Column(db.Integer, db.ForeignKey('documents.id'), nullable=False, index=True)
    chunk_index = db.Column(db.Integer)  # order of chunk in document
    chunk_text = db.Column(db.Text)  # original text
    embedding_vector_id = db.Column(db.String(255))  # ID in FAISS
    page_number = db.Column(db.Integer)  # for PDFs
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

class ChatHistory(db.Model):
    """Chat history for tracking conversations"""
    __tablename__ = 'chat_history'
    
    id = db.Column(db.Integer, primary_key=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False, index=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    document_ids = db.Column(db.String(500))  # comma-separated IDs of source documents
    source_chunks = db.Column(db.Integer, default=0)  # number of chunks used
    relevance_score = db.Column(db.Float)  # average relevance score
    model_used = db.Column(db.String(50))  # which LLM model was used
    tokens_used = db.Column(db.Integer)  # token count
    created_at = db.Column(db.DateTime, default=datetime.utcnow, index=True)
    
    def to_dict(self):
        """Convert to dictionary"""
        return {
            'id': self.id,
            'question': self.question,
            'answer': self.answer,
            'source_documents': self.document_ids.split(',') if self.document_ids else [],
            'source_chunks': self.source_chunks,
            'relevance_score': self.relevance_score,
            'created_at': self.created_at.isoformat(),
        }
