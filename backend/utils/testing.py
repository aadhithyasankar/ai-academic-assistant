"""
Testing utilities for RAG system
"""

import os
import json

def create_test_documents():
    """Create test documents for demonstration"""
    test_docs = {
        'sample_math.txt': """
        Quadratic Equations
        
        A quadratic equation is an equation of the form ax² + bx + c = 0, 
        where a, b, c are constants and a ≠ 0.
        
        Solutions can be found using the quadratic formula:
        x = (-b ± √(b² - 4ac)) / 2a
        
        The discriminant Δ = b² - 4ac determines the nature of roots:
        - If Δ > 0: Two distinct real roots
        - If Δ = 0: One repeated real root
        - If Δ < 0: Two complex conjugate roots
        
        Example: For x² - 5x + 6 = 0
        a = 1, b = -5, c = 6
        Δ = 25 - 24 = 1
        x = (5 ± 1) / 2
        x = 3 or x = 2
        """,
        
        'sample_history.txt': """
        The French Revolution (1789-1799)
        
        The French Revolution was a period of radical social upheaval 
        that fundamentally transformed French society and had lasting 
        impacts on European and world history.
        
        Key Events:
        - 1789: Storming of Bastille
        - 1789: Declaration of Rights of Man and Citizen
        - 1792: Abolition of Monarchy
        - 1793: Execution of King Louis XVI
        - 1794: The Reign of Terror ends
        - 1799: Napoleon takes power
        
        Key Figures:
        - Maximilien Robespierre
        - Georges Danton
        - Jean-Paul Marat
        - Marquis de Lafayette
        - Napoleon Bonaparte
        
        Causes:
        - Financial crisis
        - Famine and poverty
        - Enlightenment ideas
        - Resentment of royal authority
        """
    }
    
    os.makedirs('sample_docs', exist_ok=True)
    
    for filename, content in test_docs.items():
        with open(f'sample_docs/{filename}', 'w') as f:
            f.write(content)
    
    print("✓ Sample documents created in 'sample_docs/' directory")
    return list(test_docs.keys())

def get_system_info():
    """Get system information for debugging"""
    import platform
    import torch
    
    info = {
        'python_version': platform.python_version(),
        'platform': platform.system(),
        'processor': platform.processor(),
        'torch_available': torch.is_available() if 'torch' in dir() else False,
        'cuda_available': torch.cuda.is_available() if 'torch' in dir() else False,
    }
    return info

def log_performance(operation, duration):
    """Log operation performance"""
    print(f"⏱️ {operation}: {duration:.2f}s")
