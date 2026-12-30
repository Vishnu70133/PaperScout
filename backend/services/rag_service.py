
from pypdf import PdfReader
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_huggingface import HuggingFaceEmbeddings
from langchain_chroma import Chroma
from services.llm_service import generate_response

def extract_text(pdf_path: str):

    reader = PdfReader(pdf_path)

    text = ""

    for page in reader.pages:
        page_text = page.extract_text()

        if page_text:
            text += page_text + "\n"

    return text

def split_text(text: str):

    splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=200
    )

    chunks = splitter.split_text(text)

    return chunks



def create_vector_store(chunks, filename):

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    metadatas = [
        {"source": filename}
        for chunk in chunks
    ]

    vector_store = Chroma.from_texts(
        texts=chunks,
        embedding=embeddings,
        metadatas=metadatas,
        persist_directory="./chroma_db",
        collection_name="research_papers"
    )

    return vector_store


def get_uploaded_papers():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="research_papers",
        embedding_function=embeddings
    )

    data = vector_store.get(include=["metadatas"])

    filenames = set()

    for metadata in data["metadatas"]:
        filename = metadata.get("source")

        if filename:
            filenames.add(filename)

    return sorted(list(filenames))


def retrieve_relevant_chunks(question: str, filename=None, k=4):

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="research_papers",
        embedding_function=embeddings
    )

    search_kwargs = {
        "query": question,
        "k": k
    }

    if filename:
        search_kwargs["filter"] = {"source": filename}

    results = vector_store.similarity_search(**search_kwargs)

    return results


def answer_question(question: str):

    relevant_chunks = retrieve_relevant_chunks(question)

    context = "\n\n".join(
        [chunk.page_content for chunk in relevant_chunks]
    )

    prompt = f"""
    You are a research paper assistant.

    Answer the user's question using only the
    information provided in the context.

    If the answer is not available in the context,
    say that the paper does not provide this information.

    Context:
    {context}

    Question:
    {question}

    Provide a clear and simple answer.
    """

    answer = generate_response(prompt)

    return answer


def retrieve_chunks_from_multiple_papers(question: str, filenames: list, k=4):

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="research_papers",
        embedding_function=embeddings
    )

    all_results = []

    for filename in filenames:

        results = vector_store.similarity_search(
            query=question,
            k=k,
            filter={"source": filename}
        )

        all_results.extend(results)

    return all_results



def compare_uploaded_papers(question: str, filenames: list):

    relevant_chunks = retrieve_chunks_from_multiple_papers(
        question=question,
        filenames=filenames,
        k=4
    )

    context = "\n\n".join(
        [
            f"Source: {chunk.metadata.get('source', 'Unknown')}\n"
            f"Content: {chunk.page_content}"
            for chunk in relevant_chunks
        ]
    )

    prompt = f"""
    You are an expert research paper analysis assistant.

    Compare the uploaded research papers using only the
    information provided in the context.

    Important instructions:
    1. Identify which paper is a review paper and which is
       an original research paper, if the context supports it.
    2. Compare both papers based on the user's requested criteria.
    3. Clearly distinguish information belonging to each paper.
    4. Do not invent information.
    5. If information is missing for either paper, explicitly
       mention that it was not found in the retrieved context.

    Context:
    {context}

    User's comparison request:
    {question}
    """

    return generate_response(prompt)




def check_uploaded_papers():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="research_papers",
        embedding_function=embeddings
    )

    data = vector_store.get(include=["metadatas"])

    counts = {}

    for metadata in data["metadatas"]:
        source = metadata.get("source", "Unknown")
        counts[source] = counts.get(source, 0) + 1

    return {
        "total_chunks": len(data["ids"]),
        "papers": counts
    }



def clear_vector_store():

    embeddings = HuggingFaceEmbeddings(
        model_name="sentence-transformers/all-MiniLM-L6-v2"
    )

    vector_store = Chroma(
        persist_directory="./chroma_db",
        collection_name="research_papers",
        embedding_function=embeddings
    )

    vector_store.delete_collection()
