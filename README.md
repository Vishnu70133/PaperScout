# PaperScout – AI Research Paper Discovery & Analysis System

PaperScout is an AI-powered research assistant that helps users discover, summarize, compare, and understand academic research papers. It combines Large Language Models (LLMs), LangChain agents, and Retrieval-Augmented Generation (RAG) to simplify research paper analysis.

## Key Features

- **Research Paper Discovery:** Search academic papers by topic using the arXiv API.
- **Paper Summarization:** Generate concise summaries of research papers using LLMs.
- **Paper Comparison:** Compare multiple research papers based on objectives, methodologies, datasets, approaches, and findings.
- **PDF Upload:** Upload multiple research papers in PDF format.
- **RAG-Based Question Answering:** Ask questions about uploaded research papers and receive context-aware answers.
- **AI Agent:** Uses LangChain tools to route user requests to appropriate operations such as paper search, summarization, comparison, and document question answering.

## Technology Stack

| Component | Technologies |
|---|---|
| Frontend | Streamlit |
| Backend | Python, FastAPI |
| LLM | Groq API |
| LLM Framework | LangChain |
| Paper Discovery | arXiv API |
| Vector Database | ChromaDB |
| Embeddings | HuggingFace Sentence Transformers |
| PDF Processing | PyPDF |

## System Architecture

```text
                 User
                  |
                  v
          Streamlit Frontend
                  |
                  v
             FastAPI Backend
                  |
          +-------+-------+
          |               |
          v               v
     LangChain Agent   Paper Services
          |               |
          v               v
      Agent Tools      arXiv API
          |
    +-----+------------------+
    |          |             |
    v          v             v
  Search    Summarize     Compare
    |
    v
  RAG Pipeline
    |
    v
 PDF Extraction
    |
    v
 Text Chunking
    |
    v
 HuggingFace Embeddings
    |
    v
   ChromaDB
    |
    v
 Relevant Context
    |
    v
   Groq LLM
    |
    v
  AI Response
```

## RAG Workflow

1. User uploads research papers in PDF format.
2. Text is extracted from the uploaded documents.
3. Extracted text is divided into smaller chunks using Recursive Character Text Splitter.
4. HuggingFace embedding models convert text chunks into vector representations.
5. Embeddings and document metadata are stored in ChromaDB.
6. When a user asks a question, relevant chunks are retrieved using semantic similarity search.
7. Retrieved context is passed to the LLM to generate a context-aware response.

## Project Structure

```text
PaperScout/
│
├── backend/
│   ├── services/
│   │   ├── agent_service.py
│   │   ├── arxiv_service.py
│   │   ├── llm_service.py
│   │   └── rag_service.py
│   │
│   ├── main.py
│   └── .gitignore
│
├── frontend/
│   └── app.py
│
└── .gitignore
```

## Running the Project Locally

### Prerequisites

- Python 3.11 or later
- Groq API key

### 1. Clone the Repository

```bash
git clone https://github.com/Vishnu70133/PaperScout.git
cd PaperScout
```

### 2. Set Up the Backend

```bash
cd backend
python -m venv .venv
source .venv/bin/activate
```

Install the required Python packages used by the project.

### 3. Configure Environment Variables

Create a `.env` file inside the backend directory:

```env
GROQ_API_KEY=your_groq_api_key
```

### 4. Start the Backend

```bash
uvicorn main:app --reload
```

Backend: http://127.0.0.1:8000

API documentation: http://127.0.0.1:8000/docs

### 5. Start the Frontend

Open another terminal:

```bash
cd PaperScout/frontend
source ../backend/.venv/bin/activate
streamlit run app.py
```

Frontend: http://localhost:8501

## Future Improvements

- Compare papers directly from previous search results within the AI assistant.
- Support additional academic paper sources.
- Improve research paper retrieval and comparison capabilities.

## Author

**Vishnu Dasari**

GitHub: [Vishnu70133](https://github.com/Vishnu70133)

---

*PaperScout – Making academic research easier to discover, analyze, and understand.*