import logging
from flask import Blueprint, request, jsonify, current_app
from flask_jwt_extended import jwt_required, get_jwt_identity
from datetime import datetime
from backend.models.database import db, ChatHistory, Document
from backend.services.embedding_service import EmbeddingService, VectorStore, RetrieverService
from backend.services.llm_service import LLMService, DummyLLMService

rag_bp = Blueprint('rag', __name__, url_prefix='/api/rag')
logger = logging.getLogger(__name__)

# Initialize services
embedding_service = None
vector_store = None
retriever_service = None
llm_service = None

def init_services(app):
    """Initialize RAG services"""
    global embedding_service, vector_store, retriever_service, llm_service
    
    embedding_service = EmbeddingService(
        model_name=app.config['EMBEDDINGS_MODEL']
    )
    vector_store = VectorStore(
        index_path=app.config['FAISS_INDEX_PATH'],
        embedding_dim=embedding_service.get_embedding_dimension()
    )
    retriever_service = RetrieverService(embedding_service, vector_store)
    
    # Initialize LLM service
    api_key = app.config.get('OPENAI_API_KEY')
    if api_key:
        llm_service = LLMService(api_key, model=app.config['LLM_MODEL'])
    else:
        logger.warning("OpenAI API key not set, using dummy LLM service")
        llm_service = DummyLLMService()

@rag_bp.route('/ask', methods=['POST'])
@jwt_required()
def ask_question():
    """Ask a question and get RAG-based answer"""
    try:
        user_id = int(get_jwt_identity())
        data = request.get_json()
        
        query = data.get('question')
        if not query or not query.strip():
            return jsonify({'error': 'Question is required'}), 400
        
        document_ids = data.get('document_ids', [])
        
        logger.info(f"Question from user {user_id}: {query}")
        
        # Retrieve relevant chunks
        top_k = current_app.config['TOP_K_RESULTS']
        retrieved_chunks = retriever_service.retrieve(query, top_k=top_k)
        
        if not retrieved_chunks:
            return jsonify({
                'question': query,
                'answer': 'No relevant information found in the uploaded documents. Please try another question or upload more relevant materials.',
                'sources': [],
                'retrieved_chunks': 0
            }), 200
        
        # Filter by document if specified
        if document_ids:
            retrieved_chunks = [c for c in retrieved_chunks if c['document_id'] in document_ids]
        
        # Generate answer using LLM
        result = llm_service.generate_answer(query, retrieved_chunks)
        
        # Extract sources
        sources = list(set([c['document_id'] for c in retrieved_chunks]))
        
        # Save to chat history
        try:
            chat = ChatHistory(
                user_id=user_id,
                question=query,
                answer=result['answer'],
                document_ids=','.join(map(str, sources)),
                source_chunks=len(retrieved_chunks),
                relevance_score=sum(c['similarity'] for c in retrieved_chunks) / len(retrieved_chunks),
                model_used=result.get('model', 'unknown'),
                tokens_used=result.get('tokens_used', 0)
            )
            db.session.add(chat)
            db.session.commit()
            chat_id = chat.id
        except Exception as e:
            logger.warning(f"Failed to save chat history: {str(e)}")
            chat_id = None
        
        return jsonify({
            'chat_id': chat_id,
            'question': query,
            'answer': result['answer'],
            'sources': sources,
            'retrieved_chunks': len(retrieved_chunks),
            'relevance_scores': [c['similarity'] for c in retrieved_chunks],
            'source_details': [{
                'document_id': c['document_id'],
                'document_name': c['document_name'],
                'page_number': c.get('page_number'),
                'similarity': c['similarity']
            } for c in retrieved_chunks]
        }), 200
    
    except Exception as e:
        logger.error(f"Error asking question: {str(e)}")
        return jsonify({'error': str(e)}), 500

@rag_bp.route('/chat-history', methods=['GET'])
@jwt_required()
def get_chat_history():
    """Get chat history for user"""
    try:
        user_id = int(get_jwt_identity())
        
        page = request.args.get('page', 1, type=int)
        per_page = request.args.get('per_page', 20, type=int)
        
        chats = ChatHistory.query.filter_by(user_id=user_id).order_by(
            ChatHistory.created_at.desc()
        ).paginate(
            page=page,
            per_page=per_page,
            error_out=False
        )
        
        return jsonify({
            'chats': [chat.to_dict() for chat in chats.items],
            'total': chats.total,
            'pages': chats.pages,
            'current_page': page
        }), 200
    except Exception as e:
        logger.error(f"Error getting chat history: {str(e)}")
        return jsonify({'error': str(e)}), 500

@rag_bp.route('/chat/<int:chat_id>', methods=['GET'])
@jwt_required()
def get_chat(chat_id):
    """Get specific chat"""
    try:
        user_id = int(get_jwt_identity())
        chat = ChatHistory.query.filter_by(id=chat_id, user_id=user_id).first()
        
        if not chat:
            return jsonify({'error': 'Chat not found'}), 404
        
        return jsonify(chat.to_dict()), 200
    except Exception as e:
        logger.error(f"Error getting chat: {str(e)}")
        return jsonify({'error': str(e)}), 500

@rag_bp.route('/summary/<int:document_id>', methods=['GET'])
@jwt_required()
def get_summary(document_id):
    """Get summary of document"""
    try:
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        if not document.is_processed:
            return jsonify({'error': 'Document not yet processed'}), 400
        
        # Get document content
        from backend.utils.file_parser import FileParser
        parser = FileParser()
        text, _ = parser.parse_file(document.file_path)
        
        # Generate summary
        summary = llm_service.generate_summary(text, max_length=500)
        
        return jsonify({
            'document_id': document_id,
            'document_name': document.original_filename,
            'summary': summary
        }), 200
    except Exception as e:
        logger.error(f"Error generating summary: {str(e)}")
        return jsonify({'error': str(e)}), 500

@rag_bp.route('/quiz/<int:document_id>', methods=['GET'])
@jwt_required()
def get_quiz(document_id):
    """Generate quiz from document"""
    try:
        user_id = int(get_jwt_identity())
        document = Document.query.filter_by(id=document_id, user_id=user_id).first()
        
        if not document:
            return jsonify({'error': 'Document not found'}), 404
        
        if not document.is_processed:
            return jsonify({'error': 'Document not yet processed'}), 400
        
        # Get document content
        from backend.utils.file_parser import FileParser
        parser = FileParser()
        text, _ = parser.parse_file(document.file_path)
        
        num_questions = request.args.get('num_questions', 5, type=int)
        
        # Generate quiz
        quiz = llm_service.generate_quiz(text, num_questions=num_questions)
        
        return jsonify({
            'document_id': document_id,
            'document_name': document.original_filename,
            'quiz': quiz
        }), 200
    except Exception as e:
        logger.error(f"Error generating quiz: {str(e)}")
        return jsonify({'error': str(e)}), 500

@rag_bp.route('/dashboard', methods=['GET'])
@jwt_required()
def get_dashboard():
    """Get dashboard statistics"""
    try:
        user_id = int(get_jwt_identity())
        
        total_documents = Document.query.filter_by(user_id=user_id).count()
        processed_documents = Document.query.filter_by(user_id=user_id, is_processed=True).count()
        total_chats = ChatHistory.query.filter_by(user_id=user_id).count()
        
        # Get recent activity
        recent_documents = Document.query.filter_by(user_id=user_id).order_by(
            Document.created_at.desc()
        ).limit(5).all()
        
        recent_chats = ChatHistory.query.filter_by(user_id=user_id).order_by(
            ChatHistory.created_at.desc()
        ).limit(5).all()
        
        return jsonify({
            'total_documents': total_documents,
            'processed_documents': processed_documents,
            'total_questions_asked': total_chats,
            'recent_documents': [doc.to_dict() for doc in recent_documents],
            'recent_chats': [chat.to_dict() for chat in recent_chats]
        }), 200
    except Exception as e:
        logger.error(f"Error getting dashboard: {str(e)}")
        return jsonify({'error': str(e)}), 500
