# Installation & Setup Guide

## System Requirements

- **OS**: Windows, macOS, or Linux
- **Python**: 3.8 or higher
- **RAM**: Minimum 4GB (8GB recommended for better performance)
- **Disk Space**: 2GB (includes models and data)
- **Internet**: Required for downloading models and OpenAI API

## Step 1: Clone/Download Project

```bash
# Navigate to project directory
cd rag_work_1
```

## Step 2: Set Up Virtual Environment

### Windows
```bash
# Create virtual environment
python -m venv venv

# Activate virtual environment
venv\Scripts\activate

# You should see (venv) in your terminal prompt
```

### macOS/Linux
```bash
# Create virtual environment
python3 -m venv venv

# Activate virtual environment
source venv/bin/activate

# You should see (venv) in your terminal prompt
```

## Step 3: Install Dependencies

```bash
# Upgrade pip
pip install --upgrade pip

# Install all required packages
pip install -r requirements.txt
```

This will install:
- Flask (web framework)
- SQLAlchemy (database ORM)
- Sentence Transformers (embeddings)
- FAISS (vector search)
- PyPDF2 (PDF processing)
- And other dependencies

**Installation may take 5-10 minutes** (first time includes downloading models)

## Step 4: Configure Environment

### Windows
```bash
# Copy example config
copy .env.example .env

# Edit .env with your text editor
notepad .env
```

### macOS/Linux
```bash
# Copy example config
cp .env.example .env

# Edit with nano or vim
nano .env
```

### Required Configuration

```env
# Most Important: OpenAI API Key
OPENAI_API_KEY=sk-your-actual-api-key-here

# Optional: Other settings
LLM_MODEL=gpt-3.5-turbo
DATABASE_URL=sqlite:///academic_assistant.db
```

**To get OpenAI API Key:**
1. Go to https://platform.openai.com/api-keys
2. Create new secret key
3. Copy and paste into .env file

## Step 5: Initialize Database

```bash
# Create database tables
python init_db.py
```

You should see:
```
Creating database tables...
✓ Database initialized successfully
✓ Database: sqlite:///academic_assistant.db
```

## Step 6: Run the Application

```bash
# Start the Flask server
python run.py
```

You should see:
```
* Running on http://0.0.0.0:5000
* Debug mode: on
```

## Step 7: Access the Application

Open your web browser and go to:
```
http://localhost:5000
```

You should see the login page.

---

## 🧪 First Time Testing

1. **Register a new account**
   - Username: `testuser`
   - Email: `test@example.com`
   - Password: `password123`

2. **Upload a sample document**
   - Create a .txt file with some content
   - Upload it through the Upload page

3. **Ask a question**
   - Go to Chat page
   - Ask a question about your document
   - System will retrieve and answer

---

## 🆘 Troubleshooting

### Issue: "ModuleNotFoundError: No module named 'torch'"
```bash
# Install PyTorch separately
pip install torch torchvision torchaudio --index-url https://download.pytorch.org/whl/cpu
```

### Issue: "No module named 'backend'"
```bash
# Make sure you're in the project root directory
cd rag_work_1
python run.py
```

### Issue: "OPENAI_API_KEY not found"
- Edit `.env` file and add your API key
- If no API key, system will use dummy responses

### Issue: "Port 5000 already in use"
```bash
# Use different port
export FLASK_ENV=development  # or set FLASK_ENV on Windows
# Edit run.py and change port to 5001
python run.py
```

### Issue: "FAISS library not found"
```bash
# FAISS has compatibility issues with some systems
# Try CPU-only version:
pip install faiss-cpu
```

### Issue: Database file locked
```bash
# Close any open connections and restart
# Delete academic_assistant.db
# Run init_db.py again
python init_db.py
```

---

## 📱 Production Deployment

### Using Docker

```bash
# Build Docker image
docker build -t rag-assistant .

# Run container
docker run -p 5000:5000 -e OPENAI_API_KEY=sk-... rag-assistant
```

### Using Docker Compose

```bash
# Set environment variables
export OPENAI_API_KEY=sk-your-key

# Start all services
docker-compose up
```

### Deploy to Cloud

#### Railway.app
1. Create account at https://railway.app
2. Connect GitHub repository
3. Set environment variables
4. Deploy

#### Render
1. Create account at https://render.com
2. Create new Web Service
3. Connect GitHub
4. Select Python
5. Set build and start commands
6. Deploy

#### Heroku
```bash
# Install Heroku CLI
npm install -g heroku

# Login to Heroku
heroku login

# Create app
heroku create my-rag-app

# Set environment variables
heroku config:set OPENAI_API_KEY=sk-...

# Deploy
git push heroku main
```

---

## 🔒 Security Checklist for Production

- [ ] Change SECRET_KEY and JWT_SECRET_KEY
- [ ] Use PostgreSQL instead of SQLite
- [ ] Enable HTTPS/SSL
- [ ] Set strong database password
- [ ] Configure CORS properly
- [ ] Use environment variables for secrets
- [ ] Enable rate limiting
- [ ] Set up logging
- [ ] Regular backups
- [ ] Monitor API usage

---

## 📊 Performance Optimization

### For Large Documents
```env
CHUNK_SIZE=1000      # Larger chunks
CHUNK_OVERLAP=200    # More overlap
TOP_K_RESULTS=10     # More results
```

### For Better Quality
```env
EMBEDDINGS_MODEL=sentence-transformers/all-mpnet-base-v2
LLM_MODEL=gpt-4
```

### For Speed
```env
EMBEDDINGS_MODEL=sentence-transformers/all-MiniLM-L6-v2
LLM_MODEL=gpt-3.5-turbo
```

---

## 📚 Additional Resources

- [Flask Documentation](https://flask.palletsprojects.com/)
- [SQLAlchemy ORM](https://docs.sqlalchemy.org/)
- [Sentence Transformers](https://www.sbert.net/)
- [FAISS Documentation](https://github.com/facebookresearch/faiss)
- [OpenAI API Docs](https://platform.openai.com/docs/)

---

## ✅ Common Next Steps

After successful setup:

1. **Customize the UI**: Edit `frontend/assets/css/style.css`
2. **Add more features**: Extend API in `backend/routes/`
3. **Integrate custom LLM**: Modify `backend/services/llm_service.py`
4. **Use Pinecone**: Replace FAISS with Pinecone for cloud
5. **Add more models**: Support additional embedding/LLM models

---

**Need Help?** Check the README.md or open an issue on GitHub.

**Last Updated**: 2024
