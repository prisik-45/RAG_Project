# 🤖 RAG HR Assistant

> **AI-Powered Document Intelligence System** | Built with FastAPI, React, Pinecone & Ollama

[![Python](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-19-61dafb.svg)](https://reactjs.org/)
[![License](https://img.shields.io/badge/License-MIT-yellow.svg)](LICENSE)

A production-ready **Retrieval-Augmented Generation (RAG)** system that transforms HR documents into an intelligent Q&A assistant. Upload PDFs or DOCX files, and get instant, context-aware answers powered by local LLMs.

---

## ✨ Features

### 🎯 Core Capabilities
- **📄 Smart Document Processing** - Automatic text extraction from PDF and DOCX files
- **🧠 Intelligent Chunking** - Context-aware text segmentation for optimal retrieval
- **🔍 Vector Search** - Lightning-fast semantic search using Pinecone
- **💬 Natural Conversations** - Chat interface powered by Ollama (Llama 3.2)
- **📚 Source Citations** - Every answer includes relevant document excerpts

### 🎨 Modern UI/UX
- **🌙 Claude-Style Dark Theme** - Premium, eye-friendly interface
- **📱 Fully Responsive** - Works seamlessly on desktop and mobile
- **⚡ Real-time Updates** - Instant feedback with typing indicators
- **🎭 Smooth Animations** - Polished micro-interactions

### 🔒 Enterprise-Ready
- **🛡️ Secure by Default** - Environment-based configuration
- **📊 Comprehensive Logging** - Full request/response tracking
- **🚀 Production Deployment** - Ready for Render.com deployment
- **⚙️ Health Checks** - Built-in monitoring endpoints

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                     Frontend (React)                        │
│  • Claude-style Dark Theme  • Drag-and-Drop Upload          │
│  • Real-time Chat Interface • Source Citations             │
└────────────────────┬────────────────────────────────────────┘
                     │ REST API
┌────────────────────▼────────────────────────────────────────┐
│                   Backend (FastAPI)                         │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐     │
│  │  Document    │  │  Embeddings  │  │  RAG Engine  │     │
│  │  Processor   │  │   Service    │  │   Service    │     │
│  └──────────────┘  └──────────────┘  └──────────────┘     │
└───────┬──────────────────┬──────────────────┬──────────────┘
        │                  │                  │
        ▼                  ▼                  ▼
┌──────────────┐  ┌──────────────┐  ┌──────────────┐
│   PyPDF2     │  │   Pinecone   │  │    Ollama    │
│   python-    │  │  Vector DB   │  │  Llama 3.2   │
│   docx       │  │              │  │              │
└──────────────┘  └──────────────┘  └──────────────┘
```

### Tech Stack

**Backend:**
- **FastAPI** - High-performance async API framework
- **Pinecone** - Managed vector database for semantic search
- **Ollama** - Local LLM inference (Llama 3.2)
- **Sentence Transformers** - Text embedding generation
- **UV** - Lightning-fast Python package manager

**Frontend:**
- **React 19** - Modern UI library
- **Vite** - Next-generation build tool
- **Axios** - HTTP client
- **Custom CSS** - Claude-inspired design system

---

## 🚀 Quick Start

### Prerequisites

- **Python 3.12+**
- **Node.js 18+**
- **UV** (Python package manager)
- **Ollama** (for local LLM)
- **Pinecone Account** (free tier available)

### 1️⃣ Clone the Repository

```bash
git clone https://github.com/yourusername/HR_Assistant.git
cd HR_Assistant
```

### 2️⃣ Backend Setup

```bash
cd backend

# Install UV (if not already installed)
curl -LsSf https://astral.sh/uv/install.sh | sh

# Create virtual environment and install dependencies
uv venv
uv pip install -r requirements.txt

# Configure environment variables
cp .env.example .env
# Edit .env with your API keys (see Configuration section)

# Setup Pinecone index
uv run python scripts/setup_pinecone.py

# Start the backend server
uv run uvicorn app.main:app --reload
```

Backend will be running at `http://localhost:8000`

### 3️⃣ Frontend Setup

```bash
cd frontend

# Install dependencies
npm install

# Configure environment variables
cp .env.example .env
# Edit .env if needed (default: http://localhost:8000)

# Start the development server
npm run dev
```

Frontend will be running at `http://localhost:5173`

### 4️⃣ Install Ollama & Download Model

```bash
# Install Ollama (Windows/Mac/Linux)
# Visit: https://ollama.ai/download

# Download Llama 3.2 model
ollama pull llama3.2

# Verify installation
ollama list
```

---

## ⚙️ Configuration

### Backend Environment Variables

Create `backend/.env` file:

```env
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

# Application Settings
CHUNK_SIZE=500
CHUNK_OVERLAP=50
MAX_FILE_SIZE_MB=10
```

### Frontend Environment Variables

Create `frontend/.env` file:

```env
VITE_API_BASE_URL=http://localhost:8000
```

---

## 📖 Usage

### 1. Upload a Document

- Drag and drop a PDF or DOCX file
- Or click "Choose File" to browse
- Wait for processing (automatic chunking and embedding)

### 2. Ask Questions

- Type your question in the chat input
- Press Enter or click the send button
- Get instant answers with source citations

### 3. Review Sources

- Each answer includes relevant document excerpts
- Click on sources to see the exact text used

---

## 🎯 Use Cases

- **HR Onboarding** - Answer employee questions about policies
- **Document Q&A** - Query technical documentation
- **Knowledge Base** - Build searchable company wikis
- **Research Assistant** - Analyze research papers
- **Legal Review** - Search through contracts and agreements

---

## 🛠️ Development

### Project Structure

```
HR_Assistant/
├── backend/
│   ├── app/
│   │   ├── api/           # API routes
│   │   ├── services/      # Business logic
│   │   ├── config.py      # Settings
│   │   ├── models.py      # Pydantic models
│   │   └── main.py        # FastAPI app
│   ├── scripts/           # Utility scripts
│   ├── pyproject.toml     # Dependencies
│   └── .env               # Environment variables
├── frontend/
│   ├── src/
│   │   ├── App.jsx        # Main component
│   │   ├── App.css        # Component styles
│   │   └── index.css      # Global styles
│   ├── package.json       # Dependencies
│   └── .env               # Environment variables
└── README.md
```

### Running Tests

```bash
# Backend tests
cd backend
uv run pytest

# Frontend tests
cd frontend
npm test
```

### Code Quality

```bash
# Backend linting
cd backend
uv run ruff check .

# Frontend linting
cd frontend
npm run lint
```

---

## 🚢 Deployment

### Deploy to Render.com

The project includes `render.yaml` for easy deployment:

1. **Push to GitHub**
2. **Connect Render to your repository**
3. **Set environment variables** in Render dashboard
4. **Deploy!**

See [deployment guide](docs/deployment.md) for detailed instructions.

---

## 🤝 Contributing

Contributions are welcome! Please follow these steps:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

---

## 📝 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

---

## 🙏 Acknowledgments

- **Ollama** - For making local LLMs accessible
- **Pinecone** - For powerful vector search
- **FastAPI** - For the amazing web framework
- **React** - For the UI library

---

## 📧 Contact

**Your Name** - [@yourtwitter](https://twitter.com/yourtwitter)

Project Link: [https://github.com/yourusername/HR_Assistant](https://github.com/yourusername/HR_Assistant)

---

<div align="center">

**⭐ Star this repo if you find it helpful!**

Made with ❤️ by [Your Name]

</div>
