
from fastapi import FastAPI, Query
from services.arxiv_service import search_papers
from services.llm_service import generate_response
from services.rag_service import (
    answer_question,
    compare_uploaded_papers,
    extract_text,
    split_text,
    create_vector_store
)
from pydantic import BaseModel
from fastapi import UploadFile, File
from services.agent_service import run_agent


import shutil
import os

from services.rag_service import (
    extract_text,
    split_text,
    create_vector_store
)

app = FastAPI(title="PaperScout API")


@app.get("/")
def home():
    return {"message": "Welcome to PaperScout API"}


@app.get("/health")
def health_check():
    return {"status": "PaperScout is running"}


@app.get("/papers/search")
def search_research_papers(
    topic: str = Query(..., description="Research topic"),
    limit: int = Query(10, ge=1, le=50)
):
    papers = search_papers(topic, limit)

    return {
        "topic": topic,
        "total_results": len(papers),
        "papers": papers
    }

@app.get("/llm/test")
def test_llm():
    response = generate_response(
        "Explain what deep learning is in two sentences."
    )

    return {"response": response}

@app.post("/papers/upload")
def upload_paper(file: UploadFile = File(...)):

    os.makedirs("uploads", exist_ok=True)

    file_path = f"uploads/{file.filename}"

    with open(file_path, "wb") as buffer:
        shutil.copyfileobj(file.file, buffer)

    text = extract_text(file_path)

    chunks = split_text(text)

    create_vector_store(chunks, file.filename)

    return {
        "filename": file.filename,
        "total_chunks": len(chunks),
        "message": "Paper uploaded and indexed successfully"
    }
    
class PaperRequest(BaseModel):
    title: str
    abstract: str


@app.post("/papers/summarize")
def summarize_paper(paper: PaperRequest):

    prompt = f"""
    You are a research paper analysis assistant.

    Summarize the following research paper.

    Title: {paper.title}

    Abstract: {paper.abstract}

    Provide:
    1. Research objective
    2. Methodology
    3. Key findings
    4. Conclusion

    Keep the explanation simple and concise.
    """

    summary = generate_response(prompt)

    return {
        "title": paper.title,
        "summary": summary
    }


class PaperComparisonRequest(BaseModel):
    papers: list[PaperRequest]


@app.post("/papers/compare")
def compare_papers(request: PaperComparisonRequest):

    if len(request.papers) < 2 or len(request.papers) > 5:
        return {
            "error": "Please provide between 2 and 5 research papers."
        }

    paper_details = ""

    for index, paper in enumerate(request.papers, start=1):
        paper_details += f"""
        PAPER {index}:
        Title: {paper.title}
        Abstract: {paper.abstract}
        """

    prompt = f"""
    Compare the following research papers:

    {paper_details}

    Compare them based on:
    1. Research objectives
    2. Methodologies
    3. Datasets
    4. Key findings
    5. Strengths and limitations

    Provide an overall comparison.
    Use clear headings and simple explanations.
    """

    comparison = generate_response(prompt)

    return {
        "total_papers": len(request.papers),
        "comparison": comparison
    }




class ChatRequest(BaseModel):
    question: str

@app.post("/papers/chat")
def chat_with_paper(request: ChatRequest):

    answer = answer_question(request.question)

    return {
        "question": request.question,
        "answer": answer
    }

class AgentRequest(BaseModel):
    prompt: str


@app.post("/agent/ask")
def ask_agent(request: AgentRequest):
    response = run_agent(request.prompt)

    return {
        "prompt": request.prompt,
        "response": response
    }


class UploadedPaperComparisonRequest(BaseModel):
    question: str
    filenames: list[str]


@app.post("/papers/compare-uploaded")
def compare_uploaded_papers_endpoint(
    request: UploadedPaperComparisonRequest
):

    if len(request.filenames) != 2:
        return {
            "error": "Please provide exactly two uploaded paper filenames."
        }

    comparison = compare_uploaded_papers(
        question=request.question,
        filenames=request.filenames
    )

    return {
        "filenames": request.filenames,
        "comparison": comparison
    }


@app.get("/debug/papers")
def debug_papers():
    from services.rag_service import check_uploaded_papers
    return check_uploaded_papers()

@app.delete("/debug/clear-papers")
def clear_papers():
    from services.rag_service import clear_vector_store

    clear_vector_store()

    return {"message": "Old paper collection cleared successfully"}

from services.rag_service import get_uploaded_papers

@app.get("/debug/uploaded-papers")
def debug_uploaded_papers():
    return {
        "uploaded_papers": get_uploaded_papers()
    }