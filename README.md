# 🤖 RAG HR Assistant

A production-ready AI-powered HR chatbot that uses **Retrieval-Augmented Generation (RAG)** to answer employee questions about company policies, benefits, and procedures. Built with FastAPI, React, Ollama (Llama 3.2), and Pinecone.

![License](https://img.shields.io/badge/license-MIT-blue.svg)
![Python](https://img.shields.io/badge/python-3.10+-blue.svg)
![React](https://img.shields.io/badge/react-19.0-blue.svg)

---

## 📋 Table of Contents

- [Overview](#overview)
- [Architecture](#architecture)
- [Tech Stack](#tech-stack)
- [Features](#features)
- [Prerequisites](#prerequisites)
- [Installation](#installation)
- [Configuration](#configuration)
- [Running Locally](#running-locally)
- [API Documentation](#api-documentation)
- [Deployment](#deployment)
- [Example Questions](#example-questions)
- [Troubleshooting](#troubleshooting)
- [Performance Tips](#performance-tips)
- [Security Notes](#security-notes)
- [Future Enhancements](#future-enhancements)
- [Contributing](#contributing)
- [License](#license)

---

## 🎯 Overview

The RAG HR Assistant helps employees get instant, accurate answers to HR-related questions by:

1. **Ingesting** HR documents (PDFs, DOCX) and converting them into searchable embeddings
2. **Retrieving** relevant context from a vector database when users ask questions
3. **Generating** natural language answers using a local LLM (Llama 3.2)

**Key Benefits:**
- ✅ **Privacy-First**: LLM runs locally via Ollama (no data sent to external APIs)
- ✅ **Accurate**: RAG ensures answers are grounded in your actual HR documents
- ✅ **Fast**: Optimized embedding model and vector search
- ✅ **Scalable**: Ready for deployment on Render or any cloud platform

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────────┐
│                         USER INTERFACE                          │
│                    (React + Vite Frontend)                      │
│                                                                 │
│  ┌──────────────┐              ┌──────────────────┐           │
│  │ Chat UI      │              │ Document Upload  │           │
│  │ - Questions  │              │ - PDF/DOCX       │           │
│  │ - Answers    │              │ - Drag & Drop    │           │
│  └──────────────┘              └──────────────────┘           │
└────────────────────────┬────────────────────────────────────────┘
                         │
                         │ HTTP/REST API
                         ▼
┌─────────────────────────────────────────────────────────────────┐
│                      BACKEND (FastAPI)                          │
│                                                                 │
│  ┌──────────────────────────────────────────────────────────┐  │
│  │                   RAG PIPELINE                           │  │
│  │                                                          │  │
│  │  1. Document Processing                                 │  │
│  │     ├─ PDF/DOCX Parser                                  │  │
│  │     └─ Intelligent Chunking (500 chars, 50 overlap)    │  │
│  │                                                          │  │
│  │  2. Embedding Generation                                │  │
│  │     └─ sentence-transformers/all-MiniLM-L6-v2          │  │
│  │        (384 dimensions, runs locally)                   │  │
│  │                                                          │  │
│  │  3. Vector Storage                                      │  │
│  │     └─ Pinecone (cosine similarity)                     │  │
│  │                                                          │  │
│  │  4. Retrieval                                           │  │
│  │     └─ Top-3 relevant chunks                            │  │
│  │                                                          │  │
│  │  5. Answer Generation                                   │  │
│  │     └─ Ollama (Llama 3.2, local inference)             │  │
│  └──────────────────────────────────────────────────────────┘  │
└─────────────────────────────────────────────────────────────────┘
                         │                    │
                         ▼                    ▼
              ┌──────────────────┐  ┌──────────────────┐
              │  Pinecone Cloud  │  │  Ollama (Local)  │
              │  Vector Database │  │  Llama 3.2 LLM   │
              └──────────────────┘  └──────────────────┘
```

---

## 🛠️ Tech Stack

### Backend
- **Framework**: FastAPI (Python 3.10+)
- **Environment**: UV (modern Python package manager)
- **LLM**: Ollama with Llama 3.2 (local inference)
- **Embeddings**: sentence-transformers/all-MiniLM-L6-v2 (local)
- **Vector DB**: Pinecone (cloud-hosted)
- **Document Processing**: PyPDF2, python-docx

### Frontend
- **Framework**: React 19
- **Build Tool**: Vite
- **Styling**: Vanilla CSS (dark theme)
- **HTTP Client**: Axios
- **Icons**: React Icons

### Deployment
- **Platform**: Render (or any cloud provider)
- **Backend**: Uvicorn ASGI server
- **Frontend**: Static site hosting

---

## ✨ Features

### Document Management
- 📄 Upload PDF and DOCX files
- 🔪 Intelligent text chunking with overlap
- 🧠 Local embedding generation (no API costs)
- 💾 Automatic vector storage in Pinecone

### Chat Interface
- 💬 Natural language Q&A
- 📚 Source citations with relevance scores
- ⚡ Real-time responses
- 🎨 Beautiful dark-themed UI

### Technical
- 🔒 Privacy-first (local LLM)
- 📊 Health monitoring
- 🚀 Production-ready error handling
- 📱 Mobile responsive
- 🔄 CORS configured
- 📝 Comprehensive logging

---

## 📦 Prerequisites

Before you begin, ensure you have:

1. **Python 3.10+** installed
2. **Node.js 18+** and npm installed
3. **UV** package manager ([Install UV](https://github.com/astral-sh/uv))
4. **Ollama** installed ([Install Ollama](https://ollama.ai))
5. **Pinecone account** (free tier available at [pinecone.io](https://www.pinecone.io))

---

## 🚀 Installation

### 1. Clone the Repository

```bash
git clone <your-repo-url>
cd HR_Assisstant
```

### 2. Install Ollama and Pull Llama 3.2

```bash
# Install Ollama (macOS/Linux)
curl -fsSL https://ollama.ai/install.sh | sh

# Windows: Download from https://ollama.ai

# Pull the Llama 3.2 model
ollama pull llama3.2

# Verify installation
ollama list
```

### 3. Set Up Backend

```bash
cd backend

# Install dependencies with UV
uv sync

# Or use pip
pip install -r requirements.txt

# Copy environment template
cp .env.example .env

# Edit .env and add your Pinecone API key
# PINECONE_API_KEY=your_api_key_here
```

### 4. Set Up Pinecone

```bash
# Create Pinecone index (run once)
uv run python scripts/setup_pinecone.py

# Test Ollama connectivity
uv run python scripts/test_ollama.py
```

### 5. Set Up Frontend

```bash
cd ../frontend

# Install dependencies
npm install

# Copy environment template
cp .env.example .env

# Edit .env if needed (default: http://localhost:8000)
```

---

## ⚙️ Configuration

### Backend Environment Variables

Edit `backend/.env`:

```bash
# Pinecone Configuration
PINECONE_API_KEY=your_pinecone_api_key_here
PINECONE_ENVIRONMENT=us-east-1
PINECONE_INDEX_NAME=hr-assistant

# Ollama Configuration
OLLAMA_BASE_URL=http://localhost:11434
OLLAMA_MODEL=llama3.2

# Embedding Model
EMBEDDING_MODEL=sentence-transformers/all-MiniLM-L6-v2
EMBEDDING_DIMENSION=384

# Application
DEBUG=False
ALLOWED_ORIGINS=http://localhost:5173,http://localhost:3000

# Document Processing
CHUNK_SIZE=500
CHUNK_OVERLAP=50
MAX_FILE_SIZE_MB=10

# RAG Configuration
TOP_K_RESULTS=3
TEMPERATURE=0.7
MAX_TOKENS=512
```

### Frontend Environment Variables

Edit `frontend/.env`:

```bash
VITE_API_URL=http://localhost:8000
```

---

## 🏃 Running Locally

### Start Backend

```bash
cd backend

# Make sure Ollama is running
ollama serve

# Start FastAPI server
uv run uvicorn app.main:app --reload --host 0.0.0.0 --port 8000

# Or with Python
python -m uvicorn app.main:app --reload
```

Backend will be available at: **http://localhost:8000**
API docs: **http://localhost:8000/docs**

### Start Frontend

```bash
cd frontend

# Start development server
npm run dev
```

Frontend will be available at: **http://localhost:5173**

---

## 📚 API Documentation

### Endpoints

#### `POST /api/upload`
Upload and process HR documents.

**Request:**
```bash
curl -X POST http://localhost:8000/api/upload \
  -F "file=@employee_handbook.pdf"
```

**Response:**
```json
{
  "message": "Document uploaded and processed successfully",
  "filename": "employee_handbook.pdf",
  "chunks_created": 42,
  "vectors_upserted": 42
}
```

#### `POST /api/query`
Ask a question to the HR assistant.

**Request:**
```bash
curl -X POST http://localhost:8000/api/query \
  -H "Content-Type: application/json" \
  -d '{"question": "What is the vacation policy?"}'
```

**Response:**
```json
{
  "question": "What is the vacation policy?",
  "answer": "According to the employee handbook, full-time employees receive 15 days of paid vacation per year...",
  "sources": [
    {
      "text": "Vacation Policy: All full-time employees...",
      "score": 0.89,
      "metadata": {
        "filename": "employee_handbook.pdf",
        "chunk_index": 5
      }
    }
  ]
}
```

#### `GET /api/health`
Check system health.

**Response:**
```json
{
  "status": "healthy",
  "app_name": "RAG HR Assistant",
  "version": "1.0.0",
  "ollama_status": "connected",
  "pinecone_status": "connected"
}
```

---

## 🌐 Deployment

### Deploy to Render

1. **Create Render Account**: Sign up at [render.com](https://render.com)

2. **Create Pinecone Index**: Run the setup script locally first

3. **Push to GitHub**: Push your code to a GitHub repository

4. **Create New Blueprint**: In Render dashboard, create a new Blueprint

5. **Connect Repository**: Connect your GitHub repo

6. **Configure Environment Variables**: Add these in Render dashboard:
   - `PINECONE_API_KEY`
   - `PINECONE_ENVIRONMENT`
   - `PINECONE_INDEX_NAME`
   - Other variables from `.env.example`

7. **Deploy**: Render will automatically deploy using `render.yaml`

**Note**: Ollama cannot run on Render's free tier. For production, consider:
- Using OpenAI API instead of Ollama
- Deploying Ollama on a separate VM (AWS EC2, DigitalOcean)
- Using Render's paid plans with custom Docker images

### Alternative: Deploy with Docker

```bash
# Build backend
cd backend
docker build -t rag-hr-backend .

# Build frontend
cd ../frontend
docker build -t rag-hr-frontend .

# Run with docker-compose
docker-compose up
```

---

## 💡 Example Questions

Once you've uploaded HR documents, try asking:

- "What is the vacation policy for new employees?"
- "How do I request parental leave?"
- "What are the health insurance options?"
- "What is the remote work policy?"
- "How does the 401k matching work?"
- "What are the performance review procedures?"
- "How do I report workplace harassment?"
- "What are the sick leave policies?"

---

## 🔧 Troubleshooting

### Ollama Connection Issues

```bash
# Check if Ollama is running
curl http://localhost:11434/api/tags

# Restart Ollama
ollama serve

# Check model availability
ollama list
```

### Pinecone Connection Issues

```bash
# Verify API key
python -c "from app.config import settings; print(settings.PINECONE_API_KEY)"

# Re-run setup script
uv run python scripts/setup_pinecone.py
```

### Frontend Can't Connect to Backend

- Check CORS settings in `backend/app/config.py`
- Verify `VITE_API_URL` in `frontend/.env`
- Ensure backend is running on port 8000

### Embedding Model Download Issues

```bash
# Manually download model
python -c "from sentence_transformers import SentenceTransformer; SentenceTransformer('sentence-transformers/all-MiniLM-L6-v2')"
```

---

## ⚡ Performance Tips

1. **GPU Acceleration**: If you have a GPU, PyTorch will automatically use it for embeddings
2. **Batch Processing**: Upload multiple documents at once for better efficiency
3. **Chunk Size**: Adjust `CHUNK_SIZE` based on your document structure (default: 500)
4. **Top-K Results**: Increase `TOP_K_RESULTS` for more context (default: 3)
5. **Caching**: Consider adding Redis for frequently asked questions

---

## 🔒 Security Notes

### Current Implementation
- ✅ CORS configured for specific origins
- ✅ File type validation (PDF/DOCX only)
- ✅ File size limits (10MB max)
- ✅ Environment variable management
- ✅ No hardcoded secrets

### Production Recommendations
- 🔐 Add authentication (JWT, OAuth)
- 🔐 Implement rate limiting
- 🔐 Use HTTPS only
- 🔐 Add input sanitization
- 🔐 Implement audit logging
- 🔐 Regular security updates
- 🔐 Encrypt sensitive data at rest

---

## 🚀 Future Enhancements

### Short Term
- [ ] **Chat History**: Persist conversation history in database
- [ ] **Multi-file Upload**: Batch upload multiple documents
- [ ] **Document Management**: View, delete, and update uploaded documents
- [ ] **Export Conversations**: Download chat history as PDF

### Medium Term
- [ ] **User Authentication**: Role-based access control (RBAC)
- [ ] **Multi-language Support**: Translate questions and answers
- [ ] **Document Versioning**: Track changes to HR policies
- [ ] **Advanced Search**: Filter by document, date, or category
- [ ] **Analytics Dashboard**: Track usage, popular questions, satisfaction

### Long Term
- [ ] **SSO Integration**: SAML, OAuth, Active Directory
- [ ] **Fine-tuning**: Custom model trained on company data
- [ ] **Voice Input**: Speech-to-text for questions
- [ ] **Hybrid Search**: Combine vector search with keyword search
- [ ] **Redis Caching**: Cache frequent queries
- [ ] **Multi-tenant Support**: Separate data for different organizations
- [ ] **Slack/Teams Integration**: Chatbot in workplace tools
- [ ] **Mobile Apps**: Native iOS and Android apps

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📄 License

This project is licensed under the MIT License - see the LICENSE file for details.

---

## 🙏 Acknowledgments

- **Ollama** for local LLM inference
- **Pinecone** for vector database
- **Hugging Face** for sentence-transformers
- **FastAPI** for the excellent web framework
- **React** and **Vite** for modern frontend development

---

## 📞 Support

For issues, questions, or suggestions:
- Open an issue on GitHub
- Contact: your-email@example.com

---

**Built with ❤️ for better HR experiences**
