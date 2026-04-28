import os
import logging
from flask import Flask, jsonify, send_from_directory
from flask_cors import CORS
from flask_jwt_extended import JWTManager
from datetime import timedelta

from backend.config.config import config
from backend.models.database import db
from backend.routes.auth_routes import auth_bp
from backend.routes.document_routes import document_bp
from backend.routes.rag_routes import rag_bp, init_services

def create_app(config_name='development'):
    """Application factory"""
    
    # Create Flask app
    app = Flask(__name__)
    
    # Load config
    app.config.from_object(config[config_name])
    
    # Setup logging
    logging.basicConfig(
        level=logging.INFO,
        format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
    )
    logger = logging.getLogger(__name__)
    logger.info(f"Creating app with config: {config_name}")
    
    # Initialize extensions
    db.init_app(app)
    CORS(app)
    jwt = JWTManager(app)
    
    # JWT configuration
    app.config['JWT_SECRET_KEY'] = os.getenv('JWT_SECRET_KEY', 'your-secret-key-change-in-production')
    app.config['JWT_ACCESS_TOKEN_EXPIRES'] = timedelta(days=30)
    
    # Create upload and data directories
    os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
    os.makedirs(app.config['DATA_FOLDER'], exist_ok=True)
    
    # Register blueprints
    app.register_blueprint(auth_bp)
    app.register_blueprint(document_bp)
    app.register_blueprint(rag_bp)
    
    # Initialize database
    with app.app_context():
        db.create_all()
        logger.info("Database initialized")
        
        # Initialize RAG services
        init_services(app)
    
    # Health check endpoint
    @app.route('/api/health', methods=['GET'])
    def health_check():
        return jsonify({
            'status': 'healthy',
            'message': 'AI Academic Assistant is running'
        }), 200
    
    # Error handlers
    @app.errorhandler(404)
    def not_found(error):
        return jsonify({'error': 'Endpoint not found'}), 404
    
    @app.errorhandler(500)
    def internal_error(error):
        logger.error(f"Internal server error: {str(error)}")
        return jsonify({'error': 'Internal server error'}), 500
    
    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({'error': 'Unauthorized - please login'}), 401
    
    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({'error': 'Forbidden'}), 403
    
    # Serve frontend (optional)
    @app.route('/')
    def index():
        """Serve index.html"""
        frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
        try:
            return send_from_directory(frontend_path, 'index.html')
        except Exception as e:
            logger.error(f"Error serving index.html: {str(e)}")
            return jsonify({'message': 'AI Academic Assistant API'}), 200
    
    @app.route('/<path:path>')
    def serve_static(path):
        """Serve static files"""
        frontend_path = os.path.join(os.path.dirname(os.path.dirname(__file__)), 'frontend')
        try:
            if path != '' and os.path.exists(os.path.join(frontend_path, path)):
                return send_from_directory(frontend_path, path)
        except Exception as e:
            logger.error(f"Error serving static file {path}: {str(e)}")
            pass
        # Return index for SPA routing
        try:
            return send_from_directory(frontend_path, 'index.html')
        except:
            return jsonify({'message': 'AI Academic Assistant API'}), 200
    
    logger.info("Flask app created successfully")
    
    return app

if __name__ == '__main__':
    app = create_app()
    app.run(debug=True, host='0.0.0.0', port=5000)
