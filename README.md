# 🎓 AI Academic Assistant

A powerful RAG (Retrieval-Augmented Generation) based AI assistant designed to help students study by answering questions about their uploaded documents.

![Python](https://img.shields.io/badge/Python-3.11+-blue.svg)
![Flask](https://img.shields.io/badge/Flask-2.3.3-green.svg)
![License](https://img.shields.io/badge/License-MIT-yellow.svg)

## ✨ Features

- 📄 **Multi-Format Document Support**: Upload PDF, DOCX, and TXT files
- 🔍 **Semantic Search**: Advanced vector-based search using FAISS
- 🤖 **AI-Powered Q&A**: Get intelligent answers with source citations
- 📊 **Dashboard**: Track your documents and questions
- 💬 **Chat Interface**: Interactive conversation with your study materials
- 🔐 **User Authentication**: Secure JWT-based authentication
- 📈 **Relevance Scoring**: See how relevant each source is to your question
- 🎯 **Source Citations**: Every answer includes document references

## 🚀 Quick Start

### Prerequisites

- Python 3.11 or higher
- pip (Python package manager)
- Git

### Installation

1. **Clone the repository**
```bash
git clone https://github.com/yourusername/ai-academic-assistant.git
cd ai-academic-assistant
```

2. **Create virtual environment**
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Linux/Mac
python3 -m venv venv
source venv/bin/activate
```

3. **Install dependencies**
```bash
pip install -r requirements.txt
```

4. **Set up environment variables**
```bash
# Copy the example environment file
cp .env.example .env

# Edit .env and add your OpenAI API key (optional)
# OPENAI_API_KEY=sk-your-api-key-here
```

5. **Initialize the database**
```bash
python init_db.py
```

6. **Run the application**
```bash
python run.py
```

7. **Open your browser**
```
http://localhost:5000
```

## 📖 Usage

### 1. Register & Login
- Create an account on the registration page
- Login with your credentials

### 2. Upload Documents
- Click "Upload" in the sidebar
- Drag and drop or browse for files (PDF, DOCX, TXT)
- Wait for processing to complete (5-60 seconds depending on file size)

### 3. Ask Questions
- Click "Chat" in the sidebar
- Type your question about the uploaded documents
- Get AI-powered answers with source citations

### 4. View Dashboard
- See statistics about your documents and questions
- Track recent activity

## 🏗️ Architecture

### Tech Stack

**Backend:**
- Flask 2.3.3 - Web framework
- SQLAlchemy - ORM for database management
- Flask-JWT-Extended - JWT authentication
- Sentence Transformers - Text embeddings
- FAISS - Vector similarity search
- OpenAI API - Language model (optional)

**Frontend:**
- HTML5, CSS3, JavaScript
- Bootstrap 5 - UI framework
- Font Awesome - Icons

**Database:**
- SQLite (development)
- PostgreSQL/MySQL compatible (production)

### Project Structure

```
ai-academic-assistant/
├── backend/
│   ├── config/          # Configuration files
│   ├── models/          # Database models
│   ├── routes/          # API endpoints
│   ├── services/        # Business logic (RAG, LLM, embeddings)
│   └── utils/           # Helper functions
├── frontend/
│   ├── assets/
│   │   ├── css/        # Stylesheets
│   │   └── js/         # JavaScript
│   └── index.html      # Main HTML file
├── data/               # FAISS index and embeddings (gitignored)
├── uploads/            # Uploaded documents (gitignored)
├── instance/           # SQLite database (gitignored)
├── .env.example        # Environment variables template
├── requirements.txt    # Python dependencies
├── run.py             # Application entry point
└── init_db.py         # Database initialization
```

## 🔧 Configuration

### Environment Variables

Create a `.env` file based on `.env.example`:

```env
# Flask Configuration
FLASK_ENV=development
SECRET_KEY=your-secret-key-here
JWT_SECRET_KEY=your-jwt-secret-here

# Database
DATABASE_URL=sqlite:///academic_assistant.db

# OpenAI API (Optional - system works without it)
OPENAI_API_KEY=sk-your-api-key-here
LLM_MODEL=gpt-3.5-turbo

# RAG Settings
CHUNK_SIZE=500
CHUNK_OVERLAP=100
TOP_K_RESULTS=5
EMBEDDINGS_MODEL=sentence-transformers/all-MiniLM-L6-v2
```

### Without OpenAI API Key

The system works perfectly without an OpenAI API key! It will:
- ✅ Upload and process documents
- ✅ Generate embeddings (offline)
- ✅ Perform semantic search
- ✅ Find relevant content
- ✅ Show source citations with relevance scores
- ⚠️ Provide demonstration answers instead of AI-generated responses

To enable real AI-generated answers, add your OpenAI API key to the `.env` file.

## 📚 API Documentation

### Authentication Endpoints

- `POST /api/auth/register` - Register new user
- `POST /api/auth/login` - Login user
- `GET /api/auth/profile` - Get user profile

### Document Endpoints

- `POST /api/documents/upload` - Upload document
- `POST /api/documents/process/{id}` - Process document
- `GET /api/documents/list` - List all documents
- `GET /api/documents/{id}` - Get document details
- `DELETE /api/documents/{id}` - Delete document

### RAG Endpoints

- `POST /api/rag/ask` - Ask a question
- `GET /api/rag/chat-history` - Get chat history
- `GET /api/rag/dashboard` - Get dashboard statistics

See [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for detailed API documentation.

## 🐳 Docker Deployment

```bash
# Build and run with Docker Compose
docker-compose up -d

# Access the application
http://localhost:5000
```

## 🧪 Testing

The application has been thoroughly tested with:
- ✅ Document upload (PDF, DOCX, TXT)
- ✅ Document processing and chunking
- ✅ Embedding generation
- ✅ Vector search
- ✅ Q&A with source citations
- ✅ User authentication
- ✅ Dashboard functionality

## 🤝 Contributing

Contributions are welcome! Please feel free to submit a Pull Request.

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## 🙏 Acknowledgments

- [Sentence Transformers](https://www.sbert.net/) for embeddings
- [FAISS](https://github.com/facebookresearch/faiss) for vector search
- [OpenAI](https://openai.com/) for language models
- [Flask](https://flask.palletsprojects.com/) for the web framework

## 📧 Contact

For questions or support, please open an issue on GitHub.

## 🎯 Roadmap

- [ ] Add support for more document formats (PPTX, EPUB)
- [ ] Implement document sharing between users
- [ ] Add export functionality for Q&A sessions
- [ ] Mobile app development
- [ ] Advanced search filters
- [ ] Document summarization
- [ ] Quiz generation from documents
- [ ] Multi-language support

---

**Made with ❤️ for students everywhere**
