
# MiniRAG — Grounded Document Question Answering System

MiniRAG is a simple, transparent Retrieval-Augmented Generation (RAG) pipeline designed to retrieve relevant information from internal documents and generate answers strictly grounded in the retrieved content.

---

## Objective

- Retrieve relevant information from provided documents
- Generate answers only from retrieved document chunks
- Avoid hallucinations
- Clearly display retrieved context and final answers

---

## Supported Input Formats

- PDF (.pdf)
- Word (.docx)
- Markdown (.md)

---

## System Architecture

Documents → Chunking → Embeddings → FAISS → Retrieval → Grounded LLM → Answer

---

## Models Used

### Embeddings
- all-MiniLM-L6-v2 (SentenceTransformers)

### LLM
- Llama 3.2 via Ollama (local)

---

## Chunking Strategy

- Sentence-based chunks
- ~500 characters per chunk

---

## Vector Search

- FAISS IndexFlatIP
- Normalized embeddings for cosine similarity

---

## Grounded Answer Generation

The LLM is instructed to:
- Use only retrieved chunks
- Say “Not found in the provided documents” if context is missing

---

## API Endpoints

POST /api/files/upload/
GET /api/files/
GET /api/files/<file_id>/chunks/
POST /api/rag/query/

---

## Running Locally

pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
ollama pull llama3.2