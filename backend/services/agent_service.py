from langchain.tools import tool
from services.arxiv_service import search_papers
from services.llm_service import llm
from services.rag_service import (
    answer_question,
    compare_uploaded_papers,
    get_uploaded_papers
)
from services.llm_service import generate_response


@tool
def search_research_papers(topic: str):
    """Search for research papers on a given research topic using arXiv."""
    papers = search_papers(topic, limit=5)

    return str(papers)

@tool
def summarize_research_paper(title: str, abstract: str):
    """Summarize a research paper using its title and abstract."""

    prompt = f"""
    Summarize the following research paper.

    Title: {title}

    Abstract: {abstract}

    Provide:
    1. Research objective
    2. Methodology
    3. Key findings
    4. Conclusion

    Keep the explanation simple and concise.
    """

    return generate_response(prompt)

@tool
def compare_research_papers(
    title1: str,
    abstract1: str,
    title2: str,
    abstract2: str
):
    """Compare two research papers based on their objectives, methodologies, datasets, findings, strengths and limitations."""

    prompt = f"""
    Compare these two research papers.

    PAPER 1:
    Title: {title1}
    Abstract: {abstract1}

    PAPER 2:
    Title: {title2}
    Abstract: {abstract2}

    Compare based on:
    1. Research objectives
    2. Methodologies
    3. Datasets
    4. Key findings
    5. Strengths and limitations

    Provide an overall comparison.
    """

    return generate_response(prompt)

@tool
def chat_with_research_paper(question: str):
    """Answer questions about research papers previously uploaded and indexed in the vector database using RAG."""

    return answer_question(question)

from langchain_core.messages import SystemMessage, HumanMessage, ToolMessage

tools = [
    search_research_papers,
    summarize_research_paper,
    compare_research_papers,
    chat_with_research_paper
]

llm_with_tools = llm.bind_tools(tools)





def run_agent(user_prompt: str):

    prompt_lower = user_prompt.lower()

    # 1. Search requests should go to arXiv
    search_keywords = [
        "find papers",
        "search papers",
        "find research papers",
        "search research papers",
        "find me papers",
        "search for papers"
    ]

    # 2. Comparison requests involving uploaded PDFs
    comparison_keywords = [
        "compare",
        "comparison",
        "differences between",
        "similarities between"
    ]

    if (
        any(keyword in prompt_lower for keyword in comparison_keywords)
        and "uploaded" in prompt_lower
    ):

        print("DEBUG: UPLOADED PAPER COMPARISON ROUTING ACTIVATED")

        filenames = get_uploaded_papers()
        if len(filenames) < 2:
            return "Please upload at least two research papers before comparing."


        result = compare_uploaded_papers(
            question=user_prompt,
            filenames=filenames
        )

        return result

    # 3. Search routing
    if any(keyword in prompt_lower for keyword in search_keywords):

        print("DEBUG: SEARCH ROUTING ACTIVATED")

        result = search_research_papers.invoke({
            "topic": user_prompt
        })

        return result

    # 4. Questions about uploaded papers should go to RAG
    paper_keywords = [
        "uploaded paper",
        "this paper",
        "the paper",
        "methodology",
        "architecture",
        "dataset",
        "experiments",
        "results",
        "conclusion",
        "findings",
        "efficientnet",
        "u-net",
        "unet",
        "brats",
        "segmentation",
        "proposed model",
        "future",
        "limitations",
        "improvements",
        "proposed approach"
    ]

    if any(keyword in prompt_lower for keyword in paper_keywords):

        result = chat_with_research_paper.invoke({
            "question": user_prompt
        })

        return result

    # 5. Normal agent workflow
    messages = [
        SystemMessage(
            content="""
            You are PaperScout, an AI research paper assistant.

            Select the appropriate tool based on the user's request.

            TOOL SELECTION:

            - Use search_research_papers to find papers by topic.
            - Use summarize_research_paper to summarize a paper
              when its title and abstract are available.
            - Use compare_research_papers to compare two papers
              when their titles and abstracts are available.
            - Use chat_with_research_paper to answer questions
              about uploaded research papers.

            Do not invent research paper details.
            Ask for missing information when necessary.
            """
        ),
        HumanMessage(content=user_prompt)
    ]

    for _ in range(5):

        response = llm_with_tools.invoke(messages)

        messages.append(response)

        if not response.tool_calls:
            return response.content

        for tool_call in response.tool_calls:

            selected_tool = next(
                tool for tool in tools
                if tool.name == tool_call["name"]
            )

            result = selected_tool.invoke(tool_call["args"])

            messages.append(
                ToolMessage(
                    content=str(result),
                    tool_call_id=tool_call["id"]
                )
            )

    return "Unable to complete the request within the allowed tool calls."

