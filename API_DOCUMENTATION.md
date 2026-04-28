# AI Academic Assistant - API Documentation

## Base URL
```
http://localhost:5000/api
```

## Authentication
All endpoints (except /auth/register and /auth/login) require JWT token in header:
```
Authorization: Bearer <access_token>
```

---

## 📌 Authentication Endpoints

### Register User
```
POST /auth/register
Content-Type: application/json

{
  "username": "john_doe",
  "email": "john@example.com",
  "password": "password123",
  "full_name": "John Doe"
}

Response (201):
{
  "message": "User registered successfully",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

### Login
```
POST /auth/login
Content-Type: application/json

{
  "email": "john@example.com",
  "password": "password123"
}

Response (200):
{
  "message": "Login successful",
  "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "created_at": "2024-01-15T10:30:00"
  }
}
```

### Get Profile
```
GET /auth/profile
Authorization: Bearer <token>

Response (200):
{
  "user": {
    "id": 1,
    "username": "john_doe",
    "email": "john@example.com",
    "full_name": "John Doe",
    "created_at": "2024-01-15T10:30:00"
  },
  "documents_count": 5,
  "chats_count": 12
}
```

### Update Profile
```
PUT /auth/profile
Authorization: Bearer <token>
Content-Type: application/json

{
  "full_name": "John Doe Updated",
  "password": "newpassword123"  // optional
}

Response (200):
{
  "message": "Profile updated successfully",
  "user": { ... }
}
```

---

## 📁 Document Endpoints

### Upload Document
```
POST /documents/upload
Authorization: Bearer <token>
Content-Type: multipart/form-data

Form Data:
  file: <binary>

Response (201):
{
  "message": "Document uploaded successfully",
  "document": {
    "id": 1,
    "filename": "study_notes.pdf",
    "file_type": "pdf",
    "file_size": 1024000,
    "total_pages": 50,
    "chunks_count": 0,
    "is_processed": false,
    "created_at": "2024-01-15T10:35:00"
  }
}
```

### List Documents
```
GET /documents/list?page=1&per_page=10
Authorization: Bearer <token>

Response (200):
{
  "documents": [
    {
      "id": 1,
      "filename": "study_notes.pdf",
      "file_type": "pdf",
      "file_size": 1024000,
      "total_pages": 50,
      "chunks_count": 125,
      "is_processed": true,
      "created_at": "2024-01-15T10:35:00"
    }
  ],
  "total": 5,
  "pages": 1,
  "current_page": 1
}
```

### Get Document Details
```
GET /documents/<document_id>
Authorization: Bearer <token>

Response (200):
{
  "document": {
    "id": 1,
    "filename": "study_notes.pdf",
    ...
  }
}
```

### Delete Document
```
DELETE /documents/<document_id>/delete
Authorization: Bearer <token>

Response (200):
{
  "message": "Document deleted successfully"
}
```

### Rename Document
```
PUT /documents/<document_id>/rename
Authorization: Bearer <token>
Content-Type: application/json

{
  "filename": "physics_notes.pdf"
}

Response (200):
{
  "message": "Document renamed successfully",
  "document": { ... }
}
```

### Process Document
```
POST /documents/process/<document_id>
Authorization: Bearer <token>

Response (200):
{
  "success": true,
  "document_id": 1,
  "chunks_created": 125,
  "total_pages": 50,
  "message": "Document processed successfully. Created 125 chunks."
}
```

---

## 💬 RAG & Q&A Endpoints

### Ask Question
```
POST /rag/ask
Authorization: Bearer <token>
Content-Type: application/json

{
  "question": "What is a quadratic equation?",
  "document_ids": [1, 2]  // optional
}

Response (200):
{
  "chat_id": 1,
  "question": "What is a quadratic equation?",
  "answer": "A quadratic equation is an equation of the form ax² + bx + c = 0...",
  "sources": [1, 2],
  "retrieved_chunks": 5,
  "relevance_scores": [0.92, 0.87, 0.85, 0.82, 0.78],
  "source_details": [
    {
      "document_id": 1,
      "document_name": "math_notes.pdf",
      "page_number": 3,
      "similarity": 0.92
    }
  ]
}
```

### Get Chat History
```
GET /rag/chat-history?page=1&per_page=20
Authorization: Bearer <token>

Response (200):
{
  "chats": [
    {
      "id": 1,
      "question": "What is a quadratic equation?",
      "answer": "...",
      "source_documents": [1, 2],
      "source_chunks": 5,
      "relevance_score": 0.87,
      "created_at": "2024-01-15T10:40:00"
    }
  ],
  "total": 12,
  "pages": 1,
  "current_page": 1
}
```

### Get Specific Chat
```
GET /rag/chat/<chat_id>
Authorization: Bearer <token>

Response (200):
{
  "id": 1,
  "question": "What is a quadratic equation?",
  "answer": "...",
  "source_documents": [1, 2],
  "source_chunks": 5,
  "relevance_score": 0.87,
  "created_at": "2024-01-15T10:40:00"
}
```

### Generate Summary
```
GET /rag/summary/<document_id>
Authorization: Bearer <token>

Response (200):
{
  "document_id": 1,
  "document_name": "math_notes.pdf",
  "summary": "This document covers quadratic equations, their solutions, and applications. Key topics include the quadratic formula, discriminant analysis, and real-world examples..."
}
```

### Generate Quiz
```
GET /rag/quiz/<document_id>?num_questions=5
Authorization: Bearer <token>

Response (200):
{
  "document_id": 1,
  "document_name": "math_notes.pdf",
  "quiz": "Q1: What is the quadratic formula?\nA) x = (-b ± √(b² - 4ac)) / 2a\nB) x = (-b ± √(b² + 4ac)) / 2a\nC) x = (b ± √(b² - 4ac)) / 2a\nD) None of above\nAnswer: A\n\n..."
}
```

### Get Dashboard Statistics
```
GET /rag/dashboard
Authorization: Bearer <token>

Response (200):
{
  "total_documents": 5,
  "processed_documents": 4,
  "total_questions_asked": 12,
  "recent_documents": [ ... ],
  "recent_chats": [ ... ]
}
```

---

## ❌ Error Responses

### 400 Bad Request
```json
{
  "error": "Missing required fields: email, password"
}
```

### 401 Unauthorized
```json
{
  "error": "Unauthorized - please login"
}
```

### 404 Not Found
```json
{
  "error": "Document not found"
}
```

### 409 Conflict
```json
{
  "error": "Email already registered"
}
```

### 500 Internal Server Error
```json
{
  "error": "Internal server error"
}
```

---

## 🔄 Typical User Workflow

1. **Register/Login**
   ```bash
   POST /auth/register
   POST /auth/login → get access_token
   ```

2. **Upload Documents**
   ```bash
   POST /documents/upload → get document_id
   POST /documents/process/<document_id> → wait for processing
   ```

3. **Ask Questions**
   ```bash
   POST /rag/ask {question: "..."}
   GET /rag/chat-history
   ```

4. **Generate Study Materials**
   ```bash
   GET /rag/summary/<document_id>
   GET /rag/quiz/<document_id>
   ```

---

## 📊 Rate Limiting (Future Enhancement)

Currently not implemented, but can be added with Flask-Limiter:
```python
limiter = Limiter(
    app=app,
    key_func=get_remote_address,
    default_limits=["200 per day", "50 per hour"]
)
```

---

## 🔐 Security Headers (Production)

Add to nginx.conf or Flask:
```
X-Content-Type-Options: nosniff
X-Frame-Options: DENY
X-XSS-Protection: 1; mode=block
Strict-Transport-Security: max-age=31536000
```

---

## 📈 Performance Tips

1. **Pagination**: Use `page` and `per_page` parameters
2. **Filtering**: Filter documents before asking questions
3. **Caching**: Responses are cached on client-side
4. **Batch Operations**: Process multiple documents in background

---

**Last Updated**: 2024  
**API Version**: 1.0.0
