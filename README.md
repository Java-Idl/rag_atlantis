# RAG Atlantis

This is a backend system for an AI Chatbot that can read your documents and answer questions based on them. It uses a technique called RAG (Retrieval Augmented Generation) to do this.

## How is this different?

Most RAG applications usually stick to one provider for everything (like using only OpenAI or only Google). This can be slow or cost money.

RAG Atlantis is different because it uses a "Hybrid" approach:
1.  **For Thinking (Chat)**: It uses Groq (Llama 3). This is extremely fast compared to standard models.
2.  **For Reading (Embeddings)**: It uses Google Gemini. This is good at understanding document context.
3.  **Automatic Backup**: If you do not provide a Groq key, the system automatically switches to use Google Gemini for everything. You do not need to change any code.

This setup gives you the speed of Llama 3 with the understanding of Gemini, all running in a container that handles the connections for you.

## Technical Stack

We use standard, reliable tools for this project:
- **FastAPI**: For creating the web server. It is fast and easy to test.
- **PostgreSQL + pgvector**: A database to store your chat history and the "vectors" (mathematical representation of your documents).
- **LangChain**: The code library that connects the AI models together.
- **Docker**: To package everything so it runs correctly on any machine.

## Prerequisites

Before running this, you need:
1.  **Docker Desktop** installed on your machine.
2.  **Google Gemini API Key**: This is required for reading the documents.
3.  **Groq API Key** (Optional): This is recommended for faster chat responses.

## Setup Instructions

Follow these steps to get the system running.

1.  **Clone the code**
    Download this repository to your computer.

2.  **Configure environment**
    You need to create a `.env` file with your keys.
    
    Copy the example file:
    ```bash
    cp .env.example .env
    ```
    
    Open `.env` and paste your API keys inside. It should look like this:
    ```ini
    GROQ_API_KEY=gsk_...
    GOOGLE_API_KEY=AIza...
    DATABASE_URL=postgresql+asyncpg://user:password@db:5432/rag_db
    ```

3.  **Start the server**
    Run this command in your terminal:
    ```bash
    docker-compose up --build
    ```

    Wait for a minute. The database will initialize first, and then the backend will start.
    Once visible, the API is running at `http://localhost:8000`.

## Walkthrough

Here is how you can test the application once it is running.

**Step 1: Check the Status**
Open your browser and go to `http://localhost:8000/docs`. This is the Swagger UI where you can see all available endpoints.

**Step 2: Authenticate (Internal)**
The system connects to the database automatically. You do not need to log in.

**Step 3: Upload a Document**
- Expand the **POST /api/upload** section.
- Click "Try it out".
- Select a PDF or Text file from your computer.
- Click "Execute".
- The server will read the file, split it into small parts, and save it to the database.

**Step 4: Chat with the AI**
- Expand the **POST /api/chat** section.
- Click "Try it out".
- In the Request body, enter your question:
  ```json
  {
    "message": "What does the document say about the salary structure?"
  }
  ```
- Click "Execute".
- The AI will look up the relevant parts of your document and give you an answer.

**Troubleshooting Note**:
If the upload fails with a `429` error, it means the Google API is temporarily busy. Please wait for one minute and try again. The chat feature will usually keep working even if uploads are paused.
