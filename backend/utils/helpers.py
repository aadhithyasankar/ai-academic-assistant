import logging
from typing import List, Dict, Any
import os

logger = logging.getLogger(__name__)

class Logger:
    """Setup logging configuration"""
    
    @staticmethod
    def setup():
        """Configure logging"""
        logging.basicConfig(
            level=logging.INFO,
            format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
            handlers=[
                logging.FileHandler('app.log'),
                logging.StreamHandler()
            ]
        )

def allowed_file(filename, allowed_extensions):
    """Check if file has allowed extension"""
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in allowed_extensions

def ensure_directory_exists(directory):
    """Ensure directory exists, create if not"""
    os.makedirs(directory, exist_ok=True)
    return directory

def truncate_text(text, max_length=100):
    """Truncate text for display"""
    if len(text) > max_length:
        return text[:max_length] + "..."
    return text
