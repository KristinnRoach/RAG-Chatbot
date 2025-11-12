# Simple RAG Web App

A minimal RAG (Retrieval-Augmented Generation) chatbot with full UI control, built with FastAPI + React + ShadCN.

## Why This Project?

This is a simplified version of the Chainlit-based RAG chatbot, giving you complete control over the UI while maintaining the same powerful RAG capabilities.

**Key Differences:**

- ✅ Full control over UI (React + ShadCN)
- ✅ Simple REST API (FastAPI)
- ✅ No framework limitations
- ✅ Easy to customize and extend
- ✅ Same RAG engine (LangChain + FAISS + Groq)

## Features

- 💬 Clean chat interface
- 📎 File upload with drag & drop
- 💾 Save files to persistent storage
- 🔍 Source citations for answers
- ⚡ Real-time document processing
- 🎨 Modern UI with ShadCN components

## Tech Stack

**Backend:**

- FastAPI - Web framework
- LangChain - RAG orchestration
- FAISS - Vector database
- Groq - LLM API
- HuggingFace - Embeddings

**Frontend:**

- React 18 - UI framework
- Vite - Build tool
- ShadCN/ui - Component library
- Tailwind CSS - Styling

## Project Structure

```
new-web-mvp/
├── backend/              # FastAPI backend
│   ├── main.py          # API endpoints
│   ├── rag_engine.py    # RAG logic
│   ├── models.py        # Pydantic models
│   └── requirements.txt
├── frontend/            # React frontend
│   ├── src/
│   │   ├── components/  # UI components
│   │   ├── lib/         # API client
│   │   └── App.tsx
│   └── package.json
├── persistent-files/    # Permanent document storage
└── temp-uploads/        # Temporary uploads
```

## Setup

### Prerequisites

- Python 3.10+
- Node.js 18+
- Groq API key

### Backend Setup

```bash
cd backend
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt

# Create .env file
echo "GROQ_API_KEY=your-key-here" > .env

# Start backend
uvicorn main:app --reload
```

Backend runs on `http://localhost:8000`

### Frontend Setup

```bash
cd frontend
npm install
npm run dev
```

Frontend runs on `http://localhost:5173`

## Usage

1. Open `http://localhost:5173` in your browser
2. Upload documents using the file upload button
3. Click "Save to Persistent" to make files available across sessions
4. Ask questions about your documents in the chat
5. View source citations below each answer

## Development

- Backend auto-reloads on code changes
- Frontend hot-reloads on code changes
- API docs available at `http://localhost:8000/docs`

## Production Build

```bash
# Build frontend
cd frontend
npm run build

# Serve from backend
cd ../backend
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Deployment

See [DEPLOYMENT.md](DEPLOYMENT.md) for deployment guides.

## License

MIT

## Acknowledgments

Based on the original Chainlit RAG chatbot, reimagined with full UI control.
