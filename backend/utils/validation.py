"""
Error handling and validation middleware
"""

import logging

logger = logging.getLogger(__name__)

class ValidationError(Exception):
    """Custom validation error"""
    pass

class AuthenticationError(Exception):
    """Custom authentication error"""
    pass

class DocumentProcessingError(Exception):
    """Custom document processing error"""
    pass

def validate_email(email):
    """Validate email format"""
    import re
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    if not re.match(pattern, email):
        raise ValidationError("Invalid email format")
    return True

def validate_file_size(file_size, max_size):
    """Validate file size"""
    if file_size > max_size:
        raise ValidationError(f"File size exceeds maximum of {max_size / 1024 / 1024}MB")
    return True

def validate_document_content(content):
    """Validate document content"""
    if not content or len(content.strip()) == 0:
        raise DocumentProcessingError("Document has no readable content")
    if len(content) < 100:
        raise DocumentProcessingError("Document content is too short (minimum 100 characters)")
    return True
