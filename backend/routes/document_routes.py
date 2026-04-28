import logging
import os
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from werkzeug.utils import secure_filename
from datetime import datetime
from backend.models.database import db, Document
from backend.utils.helpers import allowed_file, ensure_directory_exists

document_bp = Blueprint('documents', __name__, url_prefix='/api/documents')
logger = logging.getLogger(__name__)

@document_bp.route('/upload', methods=['POST'])
@jwt_required()
def upload_document():
    """Upload a document"""
    try:
        user_id = int(get_jwt_identity())
        
        # Check if file is in request
        if 'file' not in request.files:
            return jsonify({'error': 'No file provided'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # Validate file type
        if not allowed_file(file.filename, current_app.config['ALLOWED_EXTENSIONS']):
            return jsonify({'error': f"File type not allowed. Allowed: {', '.join(current_app.config['ALLOWED_EXTENSIONS'])}"}), 400
        
        # Check file size
        file.seek(0, os.SEEK_END)
        file_size = file.tell()
        file.seek(0)
        
        if file_size > current_app.config['MAX_CONTENT_LENGTH']:
            return jsonify({'error': 'File too large'}), 413
        
        # Save file
        ensure_directory_exists(current_app.config['UPLOAD_FOLDER'])
        filename = secure_filename(file.filename)
        
        # Add timestamp to filename to avoid conflicts
        timestamp = datetime.utcnow().strftime('%Y%m%d_%H%M%S_')
        filename = timestamp + filename
        
        file_path = os.path.join(current_app.config['UPLOAD_FOLDER'], filename)
        file.save(file_path)
        
        # Create database record
        document = Document(
            user_id=user_id,
            filename=filename,
            original_filename=file.filename,
            file_path=file_path,
            file_type=file.filename.rsplit('.', 1)[1].lower(),
            file_size=file_size,
            is_processed=False
        )
        
        db.session.add(document)
        db.session.commit()
        
        logger.info(f"Document uploaded: {filename} by user {user_id}")
        
        return jsonify({
            'message': 'Document uploaded successfully',
            'document': document.to_dict()
        }), 201
    
    except Exception as e:
        db.session.rollback()
        logger.error(f"Upload error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@document_bp.route('/list', methods=['GET'])
@jwt_required()
def list_documents():
    """List user's documents"""
    try:
        user_id = int(get_jwt_identity())
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 10, type=int)
        
        documents = Document.query.filter_by(user_id=user_id).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'documents': [doc.to_dict() for doc in documents.items],
            'total': documents.total,
            'pages': documents.pages,
            'current_page': page
        }), 200
    except Exception as e:
        logger.error(f"List documents error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:document_id>', methods=['GET'])
@jwt_required()
def get_document(document_id):
    """Get document details"""
    try:
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        return jsonify({
            'document': document.to_dict()
        }), 200
    except Exception as e:
        logger.error(f"Get document error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:document_id>/delete', methods=['DELETE'])
@jwt_required()
def delete_document(document_id):
    """Delete a document"""
    try:
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        # Delete file
        if os.path.exists(document.file_path):
            os.remove(document.file_path)
        
        # Delete from database
        db.session.delete(document)
        db.session.commit()
        
        logger.info(f"Document deleted: {document_id}")
        
        return jsonify({'message': 'Document deleted successfully'}), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Delete document error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@document_bp.route('/<int:document_id>/rename', methods=['PUT'])
@jwt_required()
def rename_document(document_id):
    """Rename a document"""
    try:
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        data = request.get_json()
        new_name = data.get('filename')
        
        if not new_name:
            return jsonify({'error': 'New filename required'}), 400
        
        document.original_filename = new_name
        document.updated_at = datetime.utcnow()
        db.session.commit()
        
        logger.info(f"Document renamed: {document_id}")
        
        return jsonify({
            'message': 'Document renamed successfully',
            'document': document.to_dict()
        }), 200
    except Exception as e:
        db.session.rollback()
        logger.error(f"Rename document error: {str(e)}")
        return jsonify({'error': str(e)}), 500

@document_bp.route('/process/<int:document_id>', methods=['POST'])
@jwt_required()
def process_document(document_id):
    """Process document for RAG"""
    try:
        from backend.services.document_service import DocumentProcessingService
        from backend.routes.rag_routes import embedding_service, vector_store
        
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        if not os.path.exists(document.file_path):
            return jsonify({'error': 'File not found'}), 404
        
        # Use the global services instead of creating new ones
        doc_service = DocumentProcessingService(
            embedding_service, 
            vector_store,
            chunk_size=current_app.config['CHUNK_SIZE'],
            chunk_overlap=current_app.config['CHUNK_OVERLAP']
        )
        
        # Process document
        result = doc_service.process_document(document_id, document.file_path, user_id)
        
        if result['success']:
            return jsonify(result), 200
        else:
            return jsonify(result), 400
    
    except Exception as e:
        logger.error(f"Process document error: {str(e)}")
        return jsonify({'error': str(e)}), 500
