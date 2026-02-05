# RAG Chatbot Backend

A robust backend API for an AI chatbot featuring Retrieval Augmented Generation (RAG) capabilities. Built with FastAPI, LangChain, and PostgreSQL (pgvector).

## Features

- **Chat Interface**: Interact with the chatbot via a REST API.
- **RAG Support**: Upload PDF or Text files to provide context for the AI.
- **History Aware**: Maintains conversation history for context-aware responses.
- **Session Management**: Supports multiple user sessions.
- **Configurable LLM**: Supports Google Gemini (default) and OpenAI.
- **Vector Database**: Uses PostgreSQL with `pgvector` for efficient similarity search.

## Tech Stack

- **Framework**: FastAPI
- **Database**: PostgreSQL + pgvector
- **ORM**: SQLAlchemy (Async)
- **AI Orchestration**: LangChain
- **Containerization**: Docker & Docker Compose

## Prerequisites

- Docker & Docker Compose
- Google AI Studio API Key (for Gemini) OR OpenAI API Key

## Setup & Execution

### 1. Clone the Repository
```bash
git clone <repository-url>
cd rag_atlantis
```

### 2. Configure Environment
Copy the example environment file and update it with your API keys:
```bash
cp .env.example .env
```
Open `.env` and set `GOOGLE_API_KEY` (or `OPENAI_API_KEY`).

### 3. Run with Docker
Start the database and backend services:
```bash
docker-compose up --build
```
The API will be available at `http://localhost:8000`.

### 4. API Documentation
Once running, visit the interactive Swagger UI at:
`http://localhost:8000/docs`

## API Usage

### 1. Upload a Document
**POST** `/api/v1/upload`
- **Form Data**:
    - `file`: (Binary) The PDF or Text file.
    - `session_id`: (String, Optional) A unique session ID.

### 2. Chat with the Bot
**POST** `/api/v1/chat`
- **JSON Body**:
    ```json
    {
      "message": "What is the summary of the uploaded document?",
      "conversation_id": null,
      "session_id": "optional-session-id"
    }
    ```
- **Response**:
    ```json
    {
      "response": "Based on the document...",
      "conversation_id": 1
    }
    ```

## Architecture

![Architecture Diagram](architecture.mermaid)

1. **User** sends a message or file.
2. **FastAPI** handles the request.
3. **Files** are processed, chunked, and embedded.
4. **Embeddings** are stored in **PostgreSQL (pgvector)**.
5. **Chat requests** query the vector DB for context.
6. **LangChain** orchestrates the LLM (Gemini/OpenAI) with context + history.
7. **Response** is saved to DB and returned to user.
