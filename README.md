# Audio Customer Support Agent

## Architecture
Audio Input → STT (Whisper) → LLM (Groq llama3) + RAG (ChromaDB) → TTS (Edge TTS) → Audio Output

## Setup Instructions

### 1. Install Dependencies
pip install -r requirements.txt
pip install groq langchain langchain-groq chromadb sentence-transformers edge-tts openai-whisper python-dotenv fastapi uvicorn python-multipart

### 2. Environment Variables
Create a `.env` file:
GROQ_API_KEY=your_groq_api_key_here

### 3. Run the Server
python -m uvicorn src.api.server:app --reload --host 0.0.0.0 --port 8000

### 4. Run the UI
streamlit run streamlit_app.py

## Components
- **STT**: OpenAI Whisper (local, free)
- **LLM**: Groq API with llama3-8b-8192 (free)
- **RAG**: ChromaDB with 16 customer support documents
- **TTS**: Microsoft Edge TTS (free)

## Testing
- Text Chat: http://localhost:8501
- Health Check: http://localhost:8000/health
- API Docs: http://localhost:8000/docs