# System Architecture & Design

## 🏛️ High-Level Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    USER INTERFACE                            │
│  Frontend: HTML/CSS/JavaScript (Bootstrap)                  │
│  - Login/Registration                                        │
│  - Dashboard with stats                                      │
│  - Document upload & management                              │
│  - Chat interface                                            │
│  - Settings & Profile                                        │
└────────────────────────┬────────────────────────────────────┘
                         │
                    REST API (JSON)
                         │
┌────────────────────────▼────────────────────────────────────┐
│                  BACKEND (Flask)                             │
├─────────────────────────────────────────────────────────────┤
│                                                              │
│  ┌──────────────────────────────────────────────────────┐  │
│  │         Routes Layer (HTTP Handlers)                 │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │ • auth_routes.py      - Authentication              │  │
│  │ • document_routes.py  - Document management         │  │
│  │ • rag_routes.py       - Q&A and RAG operations      │  │
│  └──────────────────────────────────────────────────────┘  │
│                         ↓                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │      Services Layer (Business Logic)                 │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │                                                      │  │
│  │  ┌─────────────────────────────────────────────┐   │  │
│  │  │  Document Processing Service               │   │  │
│  │  ├─────────────────────────────────────────────┤   │  │
│  │  │ 1. File Parsing (PDF/DOCX/TXT)            │   │  │
│  │  │ 2. Text Extraction & Cleaning              │   │  │
│  │  │ 3. Text Chunking                           │   │  │
│  │  │ 4. Metadata Storage                        │   │  │
│  │  └─────────────────────────────────────────────┘   │  │
│  │                                                      │  │
│  │  ┌─────────────────────────────────────────────┐   │  │
│  │  │  Embedding Service                          │   │  │
│  │  ├─────────────────────────────────────────────┤   │  │
│  │  │ • Generate embeddings from text            │   │  │
│  │  │ • Use Sentence Transformers                │   │  │
│  │  │ • Return vector representations            │   │  │
│  │  └─────────────────────────────────────────────┘   │  │
│  │                                                      │  │
│  │  ┌─────────────────────────────────────────────┐   │  │
│  │  │  Retrieval Service (RAG Core)               │   │  │
│  │  ├─────────────────────────────────────────────┤   │  │
│  │  │ 1. Embed user query                        │   │  │
│  │  │ 2. Search vector database (FAISS)          │   │  │
│  │  │ 3. Return top-k similar chunks             │   │  │
│  │  │ 4. Score relevance                         │   │  │
│  │  └─────────────────────────────────────────────┘   │  │
│  │                                                      │  │
│  │  ┌─────────────────────────────────────────────┐   │  │
│  │  │  LLM Service                                │   │  │
│  │  ├─────────────────────────────────────────────┤   │  │
│  │  │ 1. Build context from retrieved chunks     │   │  │
│  │  │ 2. Engineer prompt with context            │   │  │
│  │  │ 3. Call OpenAI API                         │   │  │
│  │  │ 4. Parse & return response                 │   │  │
│  │  └─────────────────────────────────────────────┘   │  │
│  │                                                      │  │
│  └──────────────────────────────────────────────────────┘  │
│                         ↓                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │      Models Layer (Data Structures)                  │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │ • User (id, email, password, profile)               │  │
│  │ • Document (id, user_id, file_info)                 │  │
│  │ • DocumentEmbedding (embeddings metadata)           │  │
│  │ • ChatHistory (conversations)                       │  │
│  └──────────────────────────────────────────────────────┘  │
│                         ↓                                    │
│  ┌──────────────────────────────────────────────────────┐  │
│  │      Utils Layer (Helper Functions)                  │  │
│  ├──────────────────────────────────────────────────────┤  │
│  │ • file_parser.py      - Parse PDF/DOCX/TXT         │  │
│  │ • validation.py       - Input validation            │  │
│  │ • helpers.py          - Common utilities            │  │
│  │ • environment.py      - Setup & config              │  │
│  └──────────────────────────────────────────────────────┘  │
│                                                              │
└────────────────────────┬────────────────────────────────────┘
                         │
        ┌────────────────┼────────────────┐
        │                │                │
┌───────▼────┐   ┌──────▼──────┐   ┌────▼──────┐
│  Database  │   │ Vector DB   │   │  External │
│            │   │             │   │  Services │
│ SQLite/    │   │ FAISS       │   │           │
│ PostgreSQL │   │ (Local)     │   │ OpenAI    │
│            │   │             │   │ API       │
├────────────┤   ├─────────────┤   ├───────────┤
│ Users      │   │ Vectors     │   │ Chat      │
│ Documents  │   │ (384-dim)   │   │ Models    │
│ Chat Hist. │   │ Metadata    │   │           │
│ Embeddings │   │ Indices     │   │           │
└────────────┘   └─────────────┘   └───────────┘
```

---

## 📊 Data Flow Diagram

### Document Upload & Processing Flow

```
┌─────────────┐
│  User       │
│  Uploads    │
│  Document  │
└──────┬──────┘
       │
       ▼
┌──────────────────────┐
│ Document Validation  │
│ - File type check    │
│ - Size check         │
│ - Store metadata     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ File Parsing         │
│ - PDF → text         │
│ - DOCX → text        │
│ - TXT → text         │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Text Processing      │
│ - Clean whitespace   │
│ - Remove boilerplate │
│ - Normalize text     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Text Chunking        │
│ - Split by sentences │
│ - 500 chars/chunk    │
│ - 100 char overlap   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Generate Embeddings  │
│ - Load model         │
│ - Encode chunks      │
│ - 384-dim vectors    │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Vector DB Storage    │
│ - Add to FAISS       │
│ - Store metadata     │
│ - Save indices       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Database Update      │
│ - Mark processed     │
│ - Store chunk count  │
│ - Update timestamp   │
└──────────────────────┘
```

### Question Answering (RAG) Flow

```
┌──────────────┐
│ User Query   │
│ "How to      │
│  solve x²=4" │
└──────┬───────┘
       │
       ▼
┌──────────────────────┐
│ Generate Query Vec   │
│ - Encode question    │
│ - 384-dim vector     │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Vector Search        │
│ - L2 distance calc   │
│ - Top-5 similar      │
│ - Score: 0.92, 0.87  │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Retrieve Chunks      │
│ From Documents:      │
│ "The solution..."    │
│ "Using formula..."   │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Build Context        │
│ "Based on your docs: │
│  [Chunk 1]           │
│  [Chunk 2]           │
│  [Chunk 3]"          │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Create Prompt        │
│ System: "You are..." │
│ User: "Context +     │
│        Query"        │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Call LLM (OpenAI)    │
│ - Send prompt        │
│ - Get response       │
│ - Count tokens       │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Parse Response       │
│ - Extract answer     │
│ - Get source refs    │
│ - Calculate relevance│
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Save to DB           │
│ - Store question     │
│ - Store answer       │
│ - Store sources      │
│ - Track tokens used  │
└──────┬───────────────┘
       │
       ▼
┌──────────────────────┐
│ Return to User       │
│ Answer + Sources     │
│ + Relevance Scores   │
└──────────────────────┘
```

---

## 🗄️ Database Schema

```sql
-- Users Table
CREATE TABLE users (
    id INTEGER PRIMARY KEY,
    username VARCHAR(80) UNIQUE NOT NULL,
    email VARCHAR(120) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    full_name VARCHAR(120),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Documents Table
CREATE TABLE documents (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    filename VARCHAR(255) NOT NULL,
    original_filename VARCHAR(255) NOT NULL,
    file_path VARCHAR(255) NOT NULL,
    file_type VARCHAR(10),
    file_size INTEGER,
    total_pages INTEGER,
    chunks_count INTEGER,
    is_processed BOOLEAN,
    embedding_id VARCHAR(255),
    created_at TIMESTAMP,
    updated_at TIMESTAMP
);

-- Document Embeddings Table
CREATE TABLE document_embeddings (
    id INTEGER PRIMARY KEY,
    document_id INTEGER NOT NULL REFERENCES documents(id),
    chunk_index INTEGER,
    chunk_text TEXT,
    embedding_vector_id VARCHAR(255),
    page_number INTEGER,
    created_at TIMESTAMP
);

-- Chat History Table
CREATE TABLE chat_history (
    id INTEGER PRIMARY KEY,
    user_id INTEGER NOT NULL REFERENCES users(id),
    question TEXT NOT NULL,
    answer TEXT NOT NULL,
    document_ids VARCHAR(500),
    source_chunks INTEGER,
    relevance_score FLOAT,
    model_used VARCHAR(50),
    tokens_used INTEGER,
    created_at TIMESTAMP
);
```

---

## 🔄 Component Interactions

### Authentication Flow
```
Frontend Login Form
    ↓
POST /auth/login {email, password}
    ↓
Backend: User.check_password()
    ↓
Generate JWT Token
    ↓
Return token to client
    ↓
Client stores in localStorage
    ↓
All future requests: Header Authorization: Bearer <token>
```

### Document Processing Pipeline
```
Upload File
    ↓
FileParser.parse_file() → Extract Text
    ↓
TextCleaner.clean_text() → Normalize
    ↓
TextChunker.chunk_text() → Create Chunks
    ↓
EmbeddingService.generate_embeddings() → 384-dim vectors
    ↓
VectorStore.add_vectors() → Store in FAISS
    ↓
DatabaseService → Save metadata
    ↓
DocumentProcessingService → Update status
```

---

## 🎯 Key Design Decisions

### 1. **Sentence Transformers for Embeddings**
- ✅ Lightweight (384 dimensions)
- ✅ No API key required
- ✅ Fast inference
- ✅ Good semantic understanding
- ✅ Works offline

### 2. **FAISS for Vector Storage**
- ✅ Local, no cloud dependency
- ✅ Extremely fast similarity search
- ✅ Scalable to millions of vectors
- ✅ L2 distance calculation
- ✅ Easy persistence

### 3. **SQLAlchemy ORM**
- ✅ Type-safe queries
- ✅ Automatic migrations possible
- ✅ SQL injection prevention
- ✅ Support for multiple DBs

### 4. **JWT Authentication**
- ✅ Stateless (no sessions)
- ✅ Scalable
- ✅ Mobile-friendly
- ✅ Cross-domain support

### 5. **Modular Services Architecture**
- ✅ Easy to test
- ✅ Easy to extend
- ✅ Separation of concerns
- ✅ Reusable components

---

## 🚀 Performance Considerations

### Optimization Strategies

1. **Embedding Caching**
   - Cache query embeddings
   - Reuse for similar queries

2. **Vector Index Optimization**
   - Use FAISS IndexFlatL2 (exact search)
   - Can upgrade to IndexIVFFlat for millions of vectors

3. **Database Indexing**
   - Index on user_id, document_id
   - Index on created_at for sorting

4. **Frontend Optimization**
   - Lazy load documents
   - Pagination for chat history
   - Client-side caching

### Bottlenecks & Solutions

| Bottleneck | Issue | Solution |
|-----------|-------|----------|
| Large files | Slow parsing | Stream processing |
| Many documents | FAISS index grows | Archive old docs |
| LLM latency | Slow responses | Caching, CDN |
| DB queries | Slow lookups | Add indexes |
| Embedding generation | Slow | GPU acceleration |

---

## 🔐 Security Architecture

### Authentication
```
User Password → Werkzeug.generate_password_hash() → Stored securely
Login → check_password() → JWT token generated
```

### Authorization
```
Every API call (except login/register)
    ↓
Extract JWT from header
    ↓
@jwt_required() decorator validates
    ↓
get_jwt_identity() returns user_id
    ↓
Verify user owns the resource
```

### Data Protection
```
- SQLAlchemy prevents SQL injection
- Input validation on all endpoints
- File type validation
- File size limits
- CORS configuration
```

---

## 📈 Scalability Path

### Phase 1: Current (Single Server)
- SQLite local database
- FAISS local index
- Single Flask instance

### Phase 2: Growth
- PostgreSQL database
- Multi-process Flask
- Nginx load balancer
- Celery background tasks

### Phase 3: Scale
- Distributed database (PostgreSQL)
- Pinecone cloud vector DB
- Kubernetes orchestration
- Microservices

### Phase 4: Enterprise
- Multi-region deployment
- Advanced caching (Redis)
- Vector DB replication
- CDN for frontend

---

## 🔧 Technology Stack Justification

| Component | Choice | Why |
|-----------|--------|-----|
| Backend | Flask | Simple, lightweight, powerful |
| ORM | SQLAlchemy | Flexible, mature, widely used |
| Embeddings | Sentence Transformers | Fast, accurate, offline-capable |
| Vector DB | FAISS | Local, fast, free |
| LLM | OpenAI API | State-of-the-art, reliable |
| Frontend | Vanilla JS + Bootstrap | No build step, lightweight |
| Database | SQLite/PostgreSQL | Simple/Production-ready |

---

**Architecture Version**: 1.0  
**Last Updated**: 2024
