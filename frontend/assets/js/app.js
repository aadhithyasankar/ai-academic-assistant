// API Configuration
const API_BASE_URL = 'http://localhost:5000/api';
let authToken = localStorage.getItem('authToken');
let currentUser = JSON.parse(localStorage.getItem('currentUser') || '{}');

// Application State
const app = {
    currentPage: 'login',
    documents: [],
    chatHistory: [],
    selectedDocument: null,
    darkMode: !localStorage.getItem('lightMode')
};

// API Helper Functions
async function apiCall(endpoint, method = 'GET', data = null) {
    const options = {
        method,
        headers: {
            'Content-Type': 'application/json',
            ...(authToken && { 'Authorization': `Bearer ${authToken}` })
        }
    };
    
    if (data) {
        options.body = JSON.stringify(data);
    }
    
    try {
        const response = await fetch(`${API_BASE_URL}${endpoint}`, options);
        
        if (response.status === 401) {
            handleLogout();
            return null;
        }
        
        const result = await response.json();
        
        if (!response.ok) {
            throw new Error(result.error || `HTTP ${response.status}`);
        }
        
        return result;
    } catch (error) {
        showNotification(error.message, 'danger');
        console.error('API Error:', error);
        return null;
    }
}

// Authentication Functions
async function handleRegister(e) {
    e.preventDefault();
    
    const formData = {
        username: document.getElementById('regUsername').value,
        email: document.getElementById('regEmail').value,
        password: document.getElementById('regPassword').value,
        full_name: document.getElementById('regFullName').value
    };
    
    const result = await apiCall('/auth/register', 'POST', formData);
    if (result) {
        showNotification('Registration successful! Please login.', 'success');
        setTimeout(() => {
            showLoginForm();
        }, 1000);
    }
}

async function handleLogin(e) {
    e.preventDefault();
    
    const formData = {
        email: document.getElementById('loginEmail').value,
        password: document.getElementById('loginPassword').value
    };
    
    const result = await apiCall('/auth/login', 'POST', formData);
    if (result) {
        authToken = result.access_token;
        currentUser = result.user;
        localStorage.setItem('authToken', authToken);
        localStorage.setItem('currentUser', JSON.stringify(currentUser));
        
        showNotification('Login successful!', 'success');
        loadDashboard();
    }
}

function handleLogout() {
    authToken = null;
    currentUser = {};
    localStorage.removeItem('authToken');
    localStorage.removeItem('currentUser');
    showLoginForm();
}

// Page Navigation
function showPage(pageName) {
    app.currentPage = pageName;
    const appDiv = document.getElementById('app');
    
    switch(pageName) {
        case 'login':
            showLoginForm();
            break;
        case 'register':
            showRegisterForm();
            break;
        case 'dashboard':
            loadDashboard();
            break;
        case 'upload':
            showUploadPage();
            break;
        case 'chat':
            showChatPage();
            break;
    }
}

function showLoginForm() {
    document.getElementById('app').innerHTML = `
        <div class="min-vh-100 d-flex align-items-center justify-content-center" style="background: linear-gradient(135deg, #4a63d6, #1e2a47);">
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-5">
                        <div class="card border-0 shadow-lg">
                            <div class="card-body p-5">
                                <div class="text-center mb-4">
                                    <h2 class="mb-2">
                                        <i class="fas fa-graduation-cap text-primary"></i> AI Academic Assistant
                                    </h2>
                                    <p class="text-muted">Login to your account</p>
                                </div>
                                
                                <form onsubmit="handleLogin(event)">
                                    <div class="mb-3">
                                        <label class="form-label">Email</label>
                                        <input type="email" class="form-control" id="loginEmail" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Password</label>
                                        <input type="password" class="form-control" id="loginPassword" required>
                                    </div>
                                    <button type="submit" class="btn btn-primary w-100 mb-3">Login</button>
                                </form>
                                
                                <p class="text-center text-muted mb-0">
                                    Don't have an account? 
                                    <a href="#" onclick="showRegisterForm()" class="text-primary">Register here</a>
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

function showRegisterForm() {
    document.getElementById('app').innerHTML = `
        <div class="min-vh-100 d-flex align-items-center justify-content-center" style="background: linear-gradient(135deg, #4a63d6, #1e2a47);">
            <div class="container">
                <div class="row justify-content-center">
                    <div class="col-md-5">
                        <div class="card border-0 shadow-lg">
                            <div class="card-body p-5">
                                <div class="text-center mb-4">
                                    <h2 class="mb-2">
                                        <i class="fas fa-user-plus text-primary"></i> Create Account
                                    </h2>
                                    <p class="text-muted">Join AI Academic Assistant</p>
                                </div>
                                
                                <form onsubmit="handleRegister(event)">
                                    <div class="mb-3">
                                        <label class="form-label">Full Name</label>
                                        <input type="text" class="form-control" id="regFullName" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Username</label>
                                        <input type="text" class="form-control" id="regUsername" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Email</label>
                                        <input type="email" class="form-control" id="regEmail" required>
                                    </div>
                                    <div class="mb-3">
                                        <label class="form-label">Password</label>
                                        <input type="password" class="form-control" id="regPassword" required>
                                    </div>
                                    <button type="submit" class="btn btn-primary w-100 mb-3">Register</button>
                                </form>
                                
                                <p class="text-center text-muted mb-0">
                                    Already have an account? 
                                    <a href="#" onclick="showLoginForm()" class="text-primary">Login here</a>
                                </p>
                            </div>
                        </div>
                    </div>
                </div>
            </div>
        </div>
    `;
}

async function loadDashboard() {
    document.getElementById('app').innerHTML = getMainLayout();
    
    // Load dashboard data
    const result = await apiCall('/rag/dashboard', 'GET');
    if (result) {
        displayDashboard(result);
    }
}

function getMainLayout() {
    return `
        <nav class="navbar navbar-expand-lg navbar-dark">
            <div class="container-fluid">
                <a class="navbar-brand" href="#" onclick="loadDashboard()">
                    <i class="fas fa-graduation-cap"></i> AI Academic Assistant
                </a>
                <button class="navbar-toggler" type="button" data-bs-toggle="collapse" data-bs-target="#navbarNav">
                    <span class="navbar-toggler-icon"></span>
                </button>
                <div class="collapse navbar-collapse" id="navbarNav">
                    <ul class="navbar-nav ms-auto">
                        <li class="nav-item">
                            <span class="navbar-text me-3">Welcome, ${currentUser.full_name}</span>
                        </li>
                        <li class="nav-item">
                            <a class="nav-link" href="#" onclick="handleLogout()">Logout</a>
                        </li>
                    </ul>
                </div>
            </div>
        </nav>
        
        <div class="container-fluid">
            <div class="row">
                <div class="col-md-2 sidebar">
                    <ul class="sidebar-menu">
                        <li><a href="#" onclick="loadDashboard()" class="active"><i class="fas fa-th-large"></i> Dashboard</a></li>
                        <li><a href="#" onclick="showUploadPage()"><i class="fas fa-upload"></i> Upload</a></li>
                        <li><a href="#" onclick="showChatPage()"><i class="fas fa-comments"></i> Chat</a></li>
                        <li><a href="#" onclick="loadDocuments()"><i class="fas fa-file"></i> My Documents</a></li>
                    </ul>
                </div>
                <div class="col-md-10 p-4">
                    <div id="content"></div>
                </div>
            </div>
        </div>
    `;
}

function displayDashboard(data) {
    const content = `
        <div class="row mb-4">
            <div class="col-md-3">
                <div class="card">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="text-muted">Documents</h6>
                                <h3>${data.total_documents}</h3>
                            </div>
                            <i class="fas fa-file fa-2x text-primary" style="opacity: 0.2;"></i>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="text-muted">Processed</h6>
                                <h3>${data.processed_documents}</h3>
                            </div>
                            <i class="fas fa-check-circle fa-2x text-success" style="opacity: 0.2;"></i>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card">
                    <div class="card-body">
                        <div class="d-flex justify-content-between align-items-center">
                            <div>
                                <h6 class="text-muted">Questions Asked</h6>
                                <h3>${data.total_questions_asked}</h3>
                            </div>
                            <i class="fas fa-question-circle fa-2x text-info" style="opacity: 0.2;"></i>
                        </div>
                    </div>
                </div>
            </div>
            <div class="col-md-3">
                <div class="card">
                    <div class="card-body">
                        <button class="btn btn-primary w-100" onclick="showUploadPage()">
                            <i class="fas fa-plus"></i> Upload Document
                        </button>
                    </div>
                </div>
            </div>
        </div>
        
        <div class="row">
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="card-title"><i class="fas fa-history"></i> Recent Documents</h5>
                    </div>
                    <div class="card-body">
                        ${data.recent_documents.length ? data.recent_documents.map(doc => `
                            <div class="d-flex justify-content-between align-items-center mb-3 pb-3 border-bottom">
                                <div>
                                    <h6>${doc.filename}</h6>
                                    <small class="text-muted">${new Date(doc.created_at).toLocaleDateString()}</small>
                                </div>
                                <span class="badge ${doc.is_processed ? 'bg-success' : 'bg-warning'}">
                                    ${doc.is_processed ? 'Processed' : 'Pending'}
                                </span>
                            </div>
                        `).join('') : '<p class="text-muted">No documents yet</p>'}
                    </div>
                </div>
            </div>
            
            <div class="col-md-6">
                <div class="card">
                    <div class="card-header">
                        <h5 class="card-title"><i class="fas fa-comments"></i> Recent Questions</h5>
                    </div>
                    <div class="card-body">
                        ${data.recent_chats.length ? data.recent_chats.map(chat => `
                            <div class="mb-3 pb-3 border-bottom">
                                <h6>${chat.question}</h6>
                                <small class="text-muted">${new Date(chat.created_at).toLocaleDateString()}</small>
                            </div>
                        `).join('') : '<p class="text-muted">No questions yet</p>'}
                    </div>
                </div>
            </div>
        </div>
    `;
    
    document.getElementById('content').innerHTML = content;
}

async function showUploadPage() {
    const content = `
        <div class="card">
            <div class="card-header">
                <h5 class="card-title"><i class="fas fa-upload"></i> Upload Study Materials</h5>
            </div>
            <div class="card-body">
                <div class="file-upload-area" id="fileUploadArea">
                    <i class="fas fa-cloud-upload-alt fa-3x mb-3 text-primary"></i>
                    <h5>Drag and drop files here</h5>
                    <p class="text-muted">or click to browse</p>
                    <small class="text-muted">Supported: PDF, TXT, DOCX (Max 100MB)</small>
                    <input type="file" id="fileInput" style="display: none;" multiple accept=".pdf,.txt,.docx">
                </div>
                
                <div id="uploadList" class="mt-4"></div>
            </div>
        </div>
    `;
    
    document.getElementById('content').innerHTML = content;
    
    // Setup drag and drop
    const uploadArea = document.getElementById('fileUploadArea');
    const fileInput = document.getElementById('fileInput');
    
    uploadArea.addEventListener('click', () => fileInput.click());
    uploadArea.addEventListener('dragover', (e) => {
        e.preventDefault();
        uploadArea.classList.add('dragover');
    });
    uploadArea.addEventListener('dragleave', () => {
        uploadArea.classList.remove('dragover');
    });
    uploadArea.addEventListener('drop', (e) => {
        e.preventDefault();
        uploadArea.classList.remove('dragover');
        handleFileSelect(e.dataTransfer.files);
    });
    
    fileInput.addEventListener('change', (e) => handleFileSelect(e.target.files));
    
    // Load existing documents
    loadDocuments();
}

async function handleFileSelect(files) {
    for (let file of files) {
        await uploadFile(file);
    }
}

async function uploadFile(file) {
    const formData = new FormData();
    formData.append('file', file);
    
    // Show uploading notification
    showNotification(`Uploading ${file.name}...`, 'info');
    
    try {
        const response = await fetch(`${API_BASE_URL}/documents/upload`, {
            method: 'POST',
            headers: {
                'Authorization': `Bearer ${authToken}`
            },
            body: formData
        });
        
        const result = await response.json();
        
        if (response.ok) {
            showNotification(`${file.name} uploaded successfully! Processing...`, 'success');
            
            // Process document with better error handling
            try {
                await processDocument(result.document.id, file.name);
            } catch (processError) {
                showNotification(`Error processing ${file.name}: ${processError.message}`, 'danger');
            }
            
            loadDocuments();
        } else {
            throw new Error(result.error);
        }
    } catch (error) {
        showNotification(`Error uploading ${file.name}: ${error.message}`, 'danger');
    }
}

async function processDocument(documentId, fileName) {
    try {
        const response = await fetch(`${API_BASE_URL}/documents/process/${documentId}`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
                'Authorization': `Bearer ${authToken}`
            }
        });
        
        const result = await response.json();
        
        if (response.ok) {
            if (result.success) {
                showNotification(`✓ ${fileName || 'Document'} processed successfully! Created ${result.chunks_created} chunks.`, 'success');
            } else {
                showNotification(`Processing completed with issues: ${result.message}`, 'warning');
            }
        } else {
            throw new Error(result.error || 'Processing failed');
        }
    } catch (error) {
        console.error('Process document error:', error);
        throw error;
    }
}

async function loadDocuments() {
    const result = await apiCall('/documents/list', 'GET');
    if (result) {
        const listHtml = `
            <div class="mt-4">
                <h5>Your Documents</h5>
                ${result.documents.length === 0 ? '<p class="text-muted">No documents uploaded yet. Upload your first document above!</p>' : ''}
                <div class="list-group">
                    ${result.documents.map(doc => `
                        <div class="list-group-item">
                            <div class="d-flex w-100 justify-content-between align-items-center">
                                <div class="flex-grow-1">
                                    <h6 class="mb-1">${doc.filename}</h6>
                                    <small class="text-muted">
                                        ${(doc.file_size / 1024 / 1024).toFixed(2)}MB
                                        ${doc.chunks_count > 0 ? ` | ${doc.chunks_count} chunks` : ''}
                                        | ${new Date(doc.created_at).toLocaleDateString()}
                                    </small>
                                </div>
                                <div class="ms-3">
                                    ${doc.is_processed ? 
                                        '<span class="badge bg-success"><i class="fas fa-check"></i> Ready</span>' : 
                                        '<span class="badge bg-warning"><i class="fas fa-spinner fa-spin"></i> Processing...</span>'
                                    }
                                </div>
                            </div>
                        </div>
                    `).join('')}
                </div>
            </div>
        `;
        
        document.getElementById('uploadList').innerHTML = listHtml;
    }
}

async function showChatPage() {
    const content = `
        <div class="card">
            <div class="card-header">
                <h5 class="card-title"><i class="fas fa-comments"></i> Ask Questions</h5>
            </div>
            <div class="card-body">
                <div class="chat-container" id="chatMessages"></div>
                
                <div class="mt-3">
                    <form onsubmit="handleAskQuestion(event)">
                        <div class="input-group">
                            <input type="text" class="form-control" id="questionInput" placeholder="Ask a question about your documents..." required>
                            <button class="btn btn-primary" type="submit">
                                <i class="fas fa-paper-plane"></i>
                            </button>
                        </div>
                    </form>
                </div>
            </div>
        </div>
    `;
    
    document.getElementById('content').innerHTML = content;
    loadChatHistory();
}

async function handleAskQuestion(e) {
    e.preventDefault();
    
    const question = document.getElementById('questionInput').value;
    if (!question.trim()) return;
    
    // Add user message to chat
    addMessageToChat(question, 'user');
    document.getElementById('questionInput').value = '';
    
    // Show loading
    addMessageToChat('Thinking...', 'assistant');
    
    const result = await apiCall('/rag/ask', 'POST', { question });
    
    if (result) {
        // Remove loading message
        const messages = document.querySelectorAll('.message');
        messages[messages.length - 1].remove();
        
        // Add assistant response
        addMessageToChat(result.answer, 'assistant', result.source_details);
    }
}

function addMessageToChat(message, sender, sources = null) {
    const chatDiv = document.getElementById('chatMessages');
    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${sender}`;
    
    let sourcesHtml = '';
    if (sources && sources.length > 0) {
        sourcesHtml = `
            <div class="mt-2 pt-2 border-top">
                <small class="text-muted">
                    <i class="fas fa-file"></i>
                    ${sources.map(s => `${s.document_name} (${(s.similarity * 100).toFixed(0)}%)`).join(', ')}
                </small>
            </div>
        `;
    }
    
    messageDiv.innerHTML = `
        <div class="message-content">
            ${message}
            ${sourcesHtml}
        </div>
    `;
    
    chatDiv.appendChild(messageDiv);
    chatDiv.scrollTop = chatDiv.scrollHeight;
}

async function loadChatHistory() {
    const result = await apiCall('/rag/chat-history', 'GET');
    if (result && result.chats.length > 0) {
        const chatDiv = document.getElementById('chatMessages');
        chatDiv.innerHTML = '';
        
        result.chats.reverse().forEach(chat => {
            addMessageToChat(chat.question, 'user');
            addMessageToChat(chat.answer, 'assistant');
        });
    }
}

function showNotification(message, type = 'info') {
    const alertDiv = document.createElement('div');
    alertDiv.className = `alert alert-${type} position-fixed bottom-0 end-0 m-3 shadow-lg`;
    alertDiv.style.zIndex = '10000';
    alertDiv.style.minWidth = '300px';
    alertDiv.style.maxWidth = '500px';
    
    // Add icon based on type
    let icon = 'info-circle';
    if (type === 'success') icon = 'check-circle';
    if (type === 'danger') icon = 'exclamation-circle';
    if (type === 'warning') icon = 'exclamation-triangle';
    
    alertDiv.innerHTML = `
        <div class="d-flex align-items-center">
            <i class="fas fa-${icon} me-2"></i>
            <div>${message}</div>
        </div>
    `;
    document.body.appendChild(alertDiv);
    
    // Auto-remove after delay (longer for errors)
    const delay = type === 'danger' ? 10000 : (type === 'success' ? 7000 : 5000);
    setTimeout(() => {
        alertDiv.style.opacity = '0';
        alertDiv.style.transition = 'opacity 0.5s';
        setTimeout(() => alertDiv.remove(), 500);
    }, delay);
}

// Initialize app
document.addEventListener('DOMContentLoaded', () => {
    if (authToken) {
        loadDashboard();
    } else {
        showLoginForm();
    }
});
