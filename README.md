# Advanced RAG AI System (LangChain + FastAPI + Next.js)

A production-ready Retrieval-Augmented Generation (RAG) system that supports PDF, CSV, and TXT ingestion with advanced retrieval and optimization techniques.

---

## Features

* **Hybrid Search (Vector + Keyword)** for improved retrieval accuracy
* **Reranking (Cross-Encoder)** for better document relevance
* **Conversational Memory** for multi-turn chat
* **Prompt Engineering** with strict hallucination control
* **Evaluation using RAGAS** (Faithfulness, Relevance)
* **Performance Optimization** (Caching, Async Processing, Streaming)

---

## Tech Stack

### Backend

* FastAPI
* LangChain
* ChromaDB
* Ollama (LLM)
* HuggingFace Embeddings

### Frontend

* Next.js

---

## Setup Instructions

### 1. Clone Repository

```bash
https://github.com/vaanichoudhary/HybridRAG-AI.git
cd HybridRAG-AI
```

---

### 2. Install Ollama

Download and install Ollama from:

https://ollama.com/download

Pull a model:

```bash
ollama pull mistral
# or
ollama pull llama3
```

Run the model:

```bash
ollama run mistral
```

---

### 3. Create Virtual Environment

```bash
python -m venv venv
source venv/bin/activate   # Mac/Linux
venv\Scripts\activate      # Windows
```

---

### 4. Install Dependencies

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install fastapi uvicorn langchain chromadb sentence-transformers \
langchain-community ollama rank_bm25 ragas datasets
```

---

### 5. Run Backend

```bash
uvicorn app.main:app --reload
```

Backend will run at:

http://localhost:8000

---

### 6. Run Frontend

```bash
cd frontend
npm install
npm run dev
```

---

## API Endpoint

### POST `/ask`

#### Request

```json
{
  "query": "What is AWS?"
}
```

#### Response

```json
{
  "answer": "AWS is a cloud platform..."
}
```

---

## RAG Pipeline

```
User Query
   ↓
Hybrid Search (Vector + Keyword)
   ↓
MMR (Diversity Optimization)
   ↓
Reranking (Cross Encoder)
   ↓
Context Building
   ↓
Prompt Engineering
   ↓
LLM (Ollama)
   ↓
Memory Update
   ↓
Response
```

---

## Key Concepts

### Hybrid Search

Combines semantic vector search with keyword-based retrieval to improve recall and precision.

### Reranking

Uses cross-encoder models to reorder retrieved documents based on deeper relevance scoring.

### Conversational Memory

Maintains chat history across multiple turns to enable context-aware responses.

### Prompt Engineering

Applies strict system prompts and structured templates to reduce hallucinations and enforce grounded answers.

### Evaluation (RAGAS)

Measures:

* Faithfulness (grounding in context)
* Relevance (answer quality)

### Performance Optimization

* Caching responses to reduce latency and cost
* Async processing for handling multiple requests
* Streaming responses for better user experience

---

## Example Flow

1. User submits a query
2. System retrieves relevant documents
3. Documents are reranked
4. Context is constructed
5. LLM generates grounded answer
6. Memory is updated
7. Response is returned

---

## Future Improvements

* Query rewriting
* Multi-query retrieval
* Agentic RAG with tools
* Redis-based caching
* Cloud deployment (AWS/GCP)

---

## License

This project is open-source and available under the MIT License.
