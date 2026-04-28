"""
Environment setup and validation
"""

import os
import sys
from pathlib import Path

def check_environment():
    """Check if environment is properly configured"""
    issues = []
    
    # Check Python version
    if sys.version_info < (3, 8):
        issues.append("Python 3.8+ is required")
    
    # Check required directories
    required_dirs = ['backend', 'frontend', 'uploads', 'data']
    for dir_name in required_dirs:
        if not os.path.exists(dir_name):
            issues.append(f"Missing directory: {dir_name}")
    
    # Check required files
    required_files = ['requirements.txt', 'run.py', '.env']
    for file_name in required_files:
        if file_name == '.env' and not os.path.exists(file_name):
            issues.append(f"Missing {file_name} - copy .env.example to .env")
        elif file_name != '.env' and not os.path.exists(file_name):
            issues.append(f"Missing file: {file_name}")
    
    return issues

def print_startup_banner():
    """Print startup banner"""
    banner = """
    ╔════════════════════════════════════════════════════╗
    ║   AI Academic Assistant - RAG Study Helper         ║
    ║                                                    ║
    ║   🎓 Retrieval-Augmented Generation System        ║
    ║   📚 Intelligent Document Analysis                ║
    ║   🤖 AI-Powered Question Answering                ║
    ╚════════════════════════════════════════════════════╝
    """
    print(banner)

def print_status(message, status='info'):
    """Print formatted status message"""
    icons = {
        'info': 'ℹ️',
        'success': '✓',
        'warning': '⚠️',
        'error': '✗',
        'debug': '🔧'
    }
    
    icon = icons.get(status, 'ℹ️')
    print(f"{icon} {message}")
