# Development Guide & Advanced Topics

## 🔧 Development Workflow

### 1. Local Development Setup

```bash
# Clone project
git clone <repo>
cd rag_work_1

# Setup environment
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt

# Configure
cp .env.example .env
# Edit .env with your settings

# Initialize DB
python init_db.py

# Run dev server
python run.py
```

### 2. Code Structure Best Practices

**Backend Organization:**
```
backend/
├── routes/        → HTTP handlers (thin layer)
├── services/      → Business logic (core layer)
├── models/        → Data definitions (thin layer)
├── utils/         → Helpers & utilities
└── config/        → Configuration
```

**Adding a New Feature:**
1. Create route in `backend/routes/`
2. Create service in `backend/services/`
3. Update models if needed
4. Add tests
5. Update documentation

---

## 🧪 Testing

### Unit Tests

```python
# backend/tests/test_services.py
import unittest
from backend.services.embedding_service import EmbeddingService

class TestEmbeddings(unittest.TestCase):
    def setUp(self):
        self.embedding_service = EmbeddingService()
    
    def test_generate_embedding(self):
        text = "This is a test"
        embedding = self.embedding_service.generate_embedding(text)
        self.assertEqual(len(embedding), 384)  # Model dimension

if __name__ == '__main__':
    unittest.main()
```

### Integration Tests

```python
# backend/tests/test_rag_flow.py
def test_full_rag_pipeline():
    # 1. Upload document
    # 2. Process document
    # 3. Ask question
    # 4. Verify answer contains source
    pass
```

### Run Tests
```bash
python -m pytest backend/tests/ -v
```

---

## 🛠️ Extending the System

### Add Custom Embedding Model

```python
# backend/services/embedding_service.py

class EmbeddingService:
    def __init__(self, model_name='custom-model'):
        # Load custom model
        self.model = load_custom_model(model_name)
```

### Use Different LLM (Ollama, Llama, etc.)

```python
# backend/services/llm_service.py

class LocalLLMService:
    def __init__(self):
        # Connect to local LLM
        self.client = ollama.Client()
    
    def generate_answer(self, query, chunks):
        response = self.client.generate(
            model='llama2',
            prompt=self.build_prompt(query, chunks)
        )
        return response
```

### Add Database Migration

```bash
# Use Alembic for migrations
alembic init alembic
alembic revision --autogenerate -m "Add new field"
alembic upgrade head
```

### Add Rate Limiting

```python
# backend/app.py
from flask_limiter import Limiter

limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)

@app.route('/api/rag/ask', methods=['POST'])
@limiter.limit("10 per minute")
def ask_question():
    pass
```

### Add Caching

```python
# backend/services/retrieval_service.py
from functools import lru_cache

@lru_cache(maxsize=128)
def retrieve_cached(self, query_hash):
    # Retrieve from cache
    pass
```

---

## 📦 Dependency Management

### Update Dependencies

```bash
# Check for updates
pip list --outdated

# Update specific package
pip install --upgrade package-name

# Update all packages
pip install --upgrade -r requirements.txt

# Generate new requirements
pip freeze > requirements.txt
```

### Virtual Environments

```bash
# Create for different Python versions
python3.9 -m venv venv_py39
python3.10 -m venv venv_py310

# Freeze for reproducibility
pip freeze > requirements-exact.txt
```

---

## 🚀 Performance Tuning

### Profile Code

```python
# backend/utils/profiling.py
import cProfile
import pstats

def profile_function(func):
    def wrapper(*args, **kwargs):
        profiler = cProfile.Profile()
        profiler.enable()
        
        result = func(*args, **kwargs)
        
        profiler.disable()
        stats = pstats.Stats(profiler)
        stats.sort_stats('cumulative')
        stats.print_stats(10)
        
        return result
    return wrapper

# Usage
@profile_function
def my_slow_function():
    pass
```

### Database Query Optimization

```python
# Use eager loading
documents = Document.query.options(
    joinedload(Document.embeddings)
).all()

# Use pagination
documents = Document.query.paginate(page=1, per_page=10)

# Add indexes
db.Index('ix_document_user', Document.user_id)
```

### Vector Search Optimization

```python
# Use approximate search for large indices
index = faiss.IndexIVFFlat(quantizer, 384, nlist=100)
index.train(training_data)
index.add(vectors)

# Enable GPU if available
gpu_index = faiss.index_cpu_to_gpu(res, 0, cpu_index)
```

---

## 📝 Logging & Debugging

### Configure Logging

```python
# backend/utils/logging_config.py
import logging.config

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {
        'file': {
            'class': 'logging.FileHandler',
            'filename': 'app.log',
            'level': 'DEBUG',
        },
        'console': {
            'class': 'logging.StreamHandler',
            'level': 'INFO',
        },
    },
    'root': {
        'handlers': ['file', 'console'],
        'level': 'DEBUG',
    },
}

logging.config.dictConfig(LOGGING)
```

### Debug Mode

```python
# backend/app.py
if app.config['DEBUG']:
    from flask_debugtoolbar import DebugToolbarExtension
    toolbar = DebugToolbarExtension(app)
```

---

## 🔄 Git Workflow

```bash
# Create feature branch
git checkout -b feature/new-feature

# Make changes
git add .
git commit -m "Add new feature"

# Push to GitHub
git push origin feature/new-feature

# Create pull request
# Review, merge when ready
git checkout main
git pull
git branch -d feature/new-feature
```

---

## 📚 Documentation

### Update Documentation

```markdown
# Document new endpoints
## POST /api/new-endpoint
### Description
### Request Body
### Response
### Error Cases
```

### Code Documentation

```python
def process_document(document_id, file_path, user_id):
    """
    Process uploaded document.
    
    Args:
        document_id (int): Document ID from database
        file_path (str): Path to uploaded file
        user_id (int): User ID
        
    Returns:
        dict: Processing result with metadata
        
    Raises:
        DocumentProcessingError: If processing fails
        
    Example:
        >>> result = process_document(1, '/path/to/file.pdf', 1)
        >>> print(result['chunks_created'])
        125
    """
    pass
```

---

## 🎨 UI/Frontend Development

### Add New Page

```javascript
// frontend/assets/js/app.js

function showNewPage() {
    const content = `
        <div class="card">
            <div class="card-header">
                <h5>New Feature</h5>
            </div>
            <div class="card-body">
                <!-- Content here -->
            </div>
        </div>
    `;
    document.getElementById('content').innerHTML = content;
}

// Add to navigation
// Update sidebar menu
```

### Add Dark/Light Mode

```javascript
function toggleTheme() {
    const html = document.documentElement;
    html.classList.toggle('light-mode');
    localStorage.setItem('theme', 
        html.classList.contains('light-mode') ? 'light' : 'dark'
    );
}

// On load
if (localStorage.getItem('theme') === 'light') {
    document.documentElement.classList.add('light-mode');
}
```

---

## 🔐 Security Best Practices

### Input Validation

```python
from backend.utils.validation import validate_email

@app.route('/api/user', methods=['POST'])
@jwt_required()
def create_user():
    data = request.get_json()
    
    try:
        validate_email(data.get('email'))
        # Process...
    except ValidationError as e:
        return jsonify({'error': str(e)}), 400
```

### CSRF Protection

```python
# For forms (if using server-side rendering)
from flask_wtf.csrf import CSRFProtect
csrf = CSRFProtect(app)
```

### SQL Injection Prevention

```python
# ✅ Safe (using ORM)
user = User.query.filter_by(email=email).first()

# ✅ Safe (parameterized)
user = User.query.filter(User.email == email).first()

# ❌ Unsafe (string formatting)
query = f"SELECT * FROM users WHERE email='{email}'"
```

---

## 🐳 Docker Development

### Build Locally

```bash
# Build image
docker build -t rag-assistant:dev .

# Run container
docker run -p 5000:5000 \
  -e OPENAI_API_KEY=sk-... \
  -v $(pwd):/app \
  rag-assistant:dev

# Interactive shell
docker run -it rag-assistant:dev /bin/bash
```

### Docker Compose Development

```bash
# Start services
docker-compose up

# Rebuild services
docker-compose up --build

# View logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

---

## 🚀 CI/CD Pipeline (GitHub Actions)

```yaml
# .github/workflows/test.yml
name: Tests

on: [push, pull_request]

jobs:
  test:
    runs-on: ubuntu-latest
    
    steps:
    - uses: actions/checkout@v2
    
    - name: Set up Python
      uses: actions/setup-python@v2
      with:
        python-version: 3.9
    
    - name: Install dependencies
      run: |
        pip install -r requirements.txt
    
    - name: Run tests
      run: |
        python -m pytest backend/tests/
    
    - name: Build Docker image
      run: |
        docker build -t rag-assistant .
```

---

## 📊 Monitoring & Analytics

### Track API Usage

```python
# backend/utils/analytics.py
def log_api_call(endpoint, user_id, duration):
    analytics = {
        'endpoint': endpoint,
        'user_id': user_id,
        'duration': duration,
        'timestamp': datetime.utcnow()
    }
    # Store in analytics DB
```

### Monitor Performance

```python
# Track slow queries
from flask import g
from time import time

@app.before_request
def before_request():
    g.start = time()

@app.after_request
def after_request(response):
    diff = time() - g.start
    if diff > 1:  # Slow request > 1 second
        logger.warning(f"Slow request: {request.path} took {diff}s")
    return response
```

---

## 🎓 Learning Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy](https://docs.sqlalchemy.org/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS Paper](https://arxiv.org/abs/1702.08734)
- [RAG Papers](https://arxiv.org/abs/2005.11401)

---

**Last Updated**: 2024
