
import streamlit as st
import requests

# =========================================================
# CONFIGURATION
# =========================================================

BACKEND_URL = "http://127.0.0.1:8000"

PAGES = {
    "Dashboard": "⌂",
    "Search Papers": "⌕",
    "Summarize Papers": "▤",
    "Compare Papers": "⇄",
    "Research Assistant": "✧"
}

st.set_page_config(
    page_title="PaperScout",
    page_icon="📚",
    layout="wide",
    initial_sidebar_state="expanded"
)

# =========================================================
# SESSION STATE
# =========================================================

if "navigation" not in st.session_state:
    saved = st.query_params.get("page", "Dashboard")
    st.session_state.navigation = (
        saved if saved in PAGES else "Dashboard"
    )

if "search_results" not in st.session_state:
    st.session_state.search_results = []

if "selected_paper" not in st.session_state:
    st.session_state.selected_paper = None

if "chat_history" not in st.session_state:
    st.session_state.chat_history = []

if "uploaded_names" not in st.session_state:
    st.session_state.uploaded_names = []


def navigate_to(page):
    st.session_state.navigation = page
    st.query_params["page"] = page


def open_summarizer(paper):
    st.session_state.selected_paper = paper
    st.session_state.summary_title = paper["title"]
    st.session_state.summary_abstract = paper["abstract"]
    navigate_to("Summarize Papers")


# =========================================================
# PROFESSIONAL UI STYLING
# =========================================================

st.markdown("""
<style>

/* GLOBAL */

.stApp {
    background: #0b1020;
    color: #e5e7eb;
}

.block-container {
    max-width: 1250px;
    padding-top: 2rem;
    padding-bottom: 5rem;
}

header[data-testid="stHeader"] {
    background: transparent;
}

/* SIDEBAR */

[data-testid="stSidebar"] {
    background: #0e1525;
    border-right: 1px solid #202b40;
}

[data-testid="stSidebar"] > div:first-child {
    padding: 28px 18px;
}

.brand {
    font-size: 27px;
    font-weight: 800;
    letter-spacing: -1px;
    color: #f8fafc;
    padding: 4px 8px;
}

.brand span {
    color: #818cf8;
}

.brand-subtitle {
    color: #64748b;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 2px;
    padding: 3px 9px 22px;
}

.nav-label {
    color: #64748b;
    font-size: 10px;
    font-weight: 700;
    letter-spacing: 1.5px;
    padding: 10px 9px;
}

/* Navigation buttons */

[data-testid="stSidebar"] div.stButton > button {
    width: 100%;
    min-height: 45px;
    text-align: left;
    justify-content: flex-start;
    padding: 0 15px;
    border-radius: 9px;
    border: 1px solid transparent;
    background: transparent;
    color: #94a3b8;
    font-size: 14px;
    font-weight: 500;
    box-shadow: none;
    transition: all 0.2s ease;
}

[data-testid="stSidebar"] div.stButton > button:hover {
    background: #1b2740;
    border-color: #293752;
    color: #ffffff;
}

[data-testid="stSidebar"] div.stButton > button[kind="primary"] {
    background: #222c50;
    color: #a5b4fc;
    border: 1px solid #394477;
    font-weight: 650;
}

/* Sidebar footer */

.sidebar-footer {
    color: #64748b;
    font-size: 11px;
    line-height: 1.8;
    padding: 15px 8px;
}

/* HEADINGS */

h1, h2, h3 {
    color: #f8fafc !important;
    letter-spacing: -0.5px;
}

.page-subtitle {
    color: #94a3b8;
    font-size: 14px;
    margin-top: -10px;
    margin-bottom: 25px;
}

/* HERO */

.hero {
    padding: 38px;
    border-radius: 18px;
    background:
        radial-gradient(circle at 90% 10%,
        rgba(99,102,241,.22), transparent 35%),
        linear-gradient(120deg,#151f37,#171b39);
    border: 1px solid #303b60;
    margin-bottom: 30px;
}

.hero h1 {
    font-size: 34px;
    margin-bottom: 10px;
}

.hero p {
    color: #a5b4c9;
    font-size: 15px;
}

/* CARDS */

[data-testid="stVerticalBlockBorderWrapper"] {
    background: #121b2d;
    border-color: #26334b;
    border-radius: 13px;
}

.paper-card {
    background: #121b2d;
    border: 1px solid #26334b;
    padding: 20px;
    border-radius: 12px;
}

/* BUTTONS */

.stApp div.stButton > button {
    border-radius: 9px;
    min-height: 42px;
    font-weight: 600;
    transition: all .2s ease;
}

.stApp div.stButton > button[kind="primary"] {
    background: #6366f1;
    color: white;
    border: 1px solid #6366f1;
}

.stApp div.stButton > button[kind="primary"]:hover {
    background: #4f46e5;
    border-color: #4f46e5;
}

/* INPUTS */

.stApp input,
.stApp textarea {
    background: #111a2b !important;
    color: #f1f5f9 !important;
    border: 1px solid #334155 !important;
    border-radius: 9px !important;
}

.stApp input:focus,
.stApp textarea:focus {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 1px #818cf8 !important;
}

[data-baseweb="select"] > div {
    background: #111a2b;
    border-color: #334155;
    border-radius: 9px;
}

/* EXPANDERS */

[data-testid="stExpander"] {
    background: #111a2b;
    border: 1px solid #29364d;
    border-radius: 12px;
}

/* =====================================================
   CHAT INTERFACE
   ===================================================== */

/* Chat workspace */

.chat-heading {
    font-size: 25px;
    font-weight: 700;
    color: #f8fafc;
    letter-spacing: -0.6px;
}

.chat-description {
    color: #8492a8;
    font-size: 13px;
    margin-top: 5px;
}

/* Common message layout */

[data-testid="stChatMessage"] {
    display: flex;
    width: 100%;
    padding: 10px 0;
    gap: 12px;
    background: transparent;
    border: none;
    margin-bottom: 13px;
    align-items: flex-start;
}

/* Assistant message stays LEFT */

[data-testid="stChatMessage"]:has(
    [data-testid="chatAvatarIcon-assistant"]
) {
    flex-direction: row;
    justify-content: flex-start;
}

/* User message moves RIGHT */

[data-testid="stChatMessage"]:has(
    [data-testid="chatAvatarIcon-user"]
) {
    flex-direction: row-reverse;
    justify-content: flex-start;
}

/* Message content */

[data-testid="stChatMessage"] [data-testid="stChatMessageContent"] {
    max-width: 78%;
    width: fit-content;
    padding: 14px 19px;
    border-radius: 16px;
    line-height: 1.7;
    font-size: 14px;
}

/* Assistant bubble */

[data-testid="stChatMessage"]:has(
    [data-testid="chatAvatarIcon-assistant"]
) [data-testid="stChatMessageContent"] {
    background: #151f32;
    border: 1px solid #29364d;
    border-top-left-radius: 5px;
    color: #e2e8f0;
    margin-right: auto;
}

/* User bubble */

[data-testid="stChatMessage"]:has(
    [data-testid="chatAvatarIcon-user"]
) [data-testid="stChatMessageContent"] {
    background: #343b83;
    border: 1px solid #4b52a0;
    border-top-right-radius: 5px;
    color: #ffffff;
    margin-left: auto;
}

/* Chat text */

[data-testid="stChatMessage"] p {
    font-size: 14px;
    line-height: 1.75;
}

/* Chat composer */

[data-testid="stChatInput"] {
    background: #151f32 !important;
    border: 1px solid #394761 !important;
    border-radius: 18px !important;
    padding: 5px 8px;
    box-shadow: 0 8px 30px rgba(0,0,0,.2);
}

[data-testid="stChatInput"]:focus-within {
    border-color: #818cf8 !important;
    box-shadow: 0 0 0 1px #818cf8,
                0 8px 30px rgba(0,0,0,.2);
}

[data-testid="stChatInput"] textarea {
    background: transparent !important;
    border: none !important;
    box-shadow: none !important;
    color: #f8fafc !important;
    font-size: 14px !important;
    padding: 12px 10px !important;
}

[data-testid="stChatInput"] textarea::placeholder {
    color: #7c8ba3 !important;
}

/* Chat avatars */

[data-testid="stChatMessageAvatarUser"],
[data-testid="stChatMessageAvatarAssistant"] {
    margin-top: 3px;
}

/* Welcome screen */

.chat-welcome {
    text-align: center;
    padding: 65px 20px 50px;
    margin: 35px 0;
}

.chat-welcome-icon {
    font-size: 48px;
    margin-bottom: 15px;
}

.chat-welcome h2 {
    font-size: 25px;
    font-weight: 700;
}

.chat-welcome p {
    color: #94a3b8;
    font-size: 14px;
}

/* DIVIDERS */

hr {
    border-color: #253149;
}

/* LINKS */

a {
    color: #a5b4fc !important;
}

/* METRICS */

[data-testid="stMetric"] {
    background: #121b2d;
    border: 1px solid #29364d;
    border-radius: 12px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# =========================================================
# SIDEBAR NAVIGATION
# =========================================================

with st.sidebar:

    st.markdown(
        '<div class="brand">Paper<span>Scout.</span></div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="brand-subtitle">AI RESEARCH WORKSPACE</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="nav-label">WORKSPACE</div>',
        unsafe_allow_html=True
    )

    for name, symbol in PAGES.items():

        active = st.session_state.navigation == name

        st.button(
            f"{symbol}     {name}",
            key=f"navigation_{name}",
            type="primary" if active else "secondary",
            use_container_width=True,
            on_click=navigate_to,
            args=(name,)
        )

    st.markdown("<br>", unsafe_allow_html=True)

    st.divider()

    st.markdown("""
    <div class="sidebar-footer">
        <b style="color:#cbd5e1;">PaperScout AI</b><br>
        Research discovery and analysis<br><br>
        Powered by LangChain · Groq · arXiv
    </div>
    """, unsafe_allow_html=True)


page = st.session_state.navigation


# =========================================================
# DASHBOARD
# =========================================================

if page == "Dashboard":

    st.markdown("""
    <div class="hero">
        <h1>Discover Research. Understand More.</h1>
        <p>
            Your AI-powered workspace to discover, analyze,
            compare and explore academic research papers.
        </p>
    </div>
    """, unsafe_allow_html=True)

    st.markdown("## Welcome to PaperScout")

    st.markdown(
        '<p class="page-subtitle">Your research workspace at a glance.</p>',
        unsafe_allow_html=True
    )

    col1, col2 = st.columns(2)

    with col1:
        with st.container(border=True):
            st.markdown("### 🔍 Paper Discovery")
            st.write("Find relevant academic publications using arXiv.")
            if st.button("Explore papers", key="dash_search"):
                navigate_to("Search Papers")
                st.rerun()

        with st.container(border=True):
            st.markdown("### 📄 Paper Summarization")
            st.write("Understand research objectives, methods and findings.")
            if st.button("Summarize a paper", key="dash_summary"):
                navigate_to("Summarize Papers")
                st.rerun()

    with col2:
        with st.container(border=True):
            st.markdown("### ⚖️ Paper Comparison")
            st.write("Compare research methodologies and findings.")
            if st.button("Compare papers", key="dash_compare"):
                navigate_to("Compare Papers")
                st.rerun()

        with st.container(border=True):
            st.markdown("### ✧ AI Research Assistant")
            st.write("Chat with your uploaded research papers.")
            if st.button("Open assistant", key="dash_assistant"):
                navigate_to("Research Assistant")
                st.rerun()


# =========================================================
# SEARCH PAPERS
# =========================================================

elif page == "Search Papers":

    st.title("Research Paper Discovery")

    st.markdown(
        '<p class="page-subtitle">Discover academic publications through arXiv.</p>',
        unsafe_allow_html=True
    )

    topic = st.text_input(
        "Research topic",
        placeholder="e.g. Deep learning for medical image analysis"
    )

    col1, col2 = st.columns([1, 4])

    with col1:
        limit = st.selectbox("Number of results", [5, 10, 15, 20])

    with col2:
        st.write("")
        search_clicked = st.button(
            "Search Papers",
            type="primary",
            use_container_width=True
        )

    if search_clicked:

        if not topic.strip():
            st.warning("Please enter a research topic.")

        else:
            try:
                with st.spinner("Searching arXiv..."):

                    response = requests.get(
                        f"{BACKEND_URL}/papers/search",
                        params={"topic": topic, "limit": limit},
                        timeout=90
                    )

                    response.raise_for_status()

                    st.session_state.search_results = (
                        response.json()["papers"]
                    )

            except requests.exceptions.RequestException as error:
                st.error(f"Search failed: {error}")

    papers = st.session_state.search_results

    if papers:

        st.divider()
        st.markdown(f"### Search Results · {len(papers)} papers")

        for paper in papers:

            with st.container(border=True):

                st.markdown(f"### {paper['title']}")

                st.caption(
                    f"arXiv ID: {paper['id']} · "
                    f"Published: {paper['published'][:10]}"
                )

                st.write(
                    "**Authors:** " + ", ".join(paper["authors"])
                )

                st.write(paper["abstract"])

                col1, col2 = st.columns([1, 4])

                with col1:
                    if paper.get("pdf_url"):
                        st.link_button(
                            "Download PDF",
                            paper["pdf_url"]
                        )

                with col2:
                    st.button(
                        "Summarize",
                        key=f"summarize_{paper['id']}",
                        on_click=open_summarizer,
                        args=(paper,)
                    )

    else:
        st.info("Enter a topic to discover research papers.")


# =========================================================
# SUMMARIZE PAPERS
# =========================================================

elif page == "Summarize Papers":

    st.title("Research Paper Summarizer")

    st.markdown(
        '<p class="page-subtitle">Generate structured insights from research abstracts.</p>',
        unsafe_allow_html=True
    )

    title = st.text_input(
        "Paper title",
        key="summary_title",
        placeholder="Enter paper title"
    )

    abstract = st.text_area(
        "Paper abstract",
        key="summary_abstract",
        placeholder="Paste the research paper abstract...",
        height=230
    )

    if st.button(
        "Generate AI Summary",
        type="primary",
        use_container_width=True
    ):

        if not title.strip() or not abstract.strip():
            st.warning("Please provide both title and abstract.")

        else:
            try:
                with st.spinner("Analyzing paper..."):

                    response = requests.post(
                        f"{BACKEND_URL}/papers/summarize",
                        json={
                            "title": title,
                            "abstract": abstract
                        },
                        timeout=120
                    )

                    response.raise_for_status()
                    result = response.json()

                st.divider()
                st.markdown("### AI-Generated Summary")
                st.markdown(result["summary"])

            except requests.exceptions.RequestException as error:
                st.error(f"Summarization failed: {error}")


# =========================================================
# COMPARE PAPERS
# =========================================================

elif page == "Compare Papers":

    st.title("Research Paper Comparison")

    st.markdown(
        '<p class="page-subtitle">Compare methodologies, datasets and research findings.</p>',
        unsafe_allow_html=True
    )

    papers = st.session_state.search_results

    if len(papers) < 2:

        st.info("Search for at least two papers first.")

    else:

        paper_options = {
            paper["title"]: paper
            for paper in papers
        }

        selected_titles = st.multiselect(
            "Select research papers",
            list(paper_options.keys()),
            max_selections=5,
            placeholder="Choose 2 to 5 papers"
        )

        if st.button(
            "Compare Selected Papers",
            type="primary",
            use_container_width=True
        ):

            if len(selected_titles) < 2:
                st.warning("Select at least two papers.")

            else:

                selected_papers = [
                    {
                        "title": paper_options[t]["title"],
                        "abstract": paper_options[t]["abstract"]
                    }
                    for t in selected_titles
                ]

                try:
                    with st.spinner("Comparing research papers..."):

                        response = requests.post(
                            f"{BACKEND_URL}/papers/compare",
                            json={"papers": selected_papers},
                            timeout=180
                        )

                        response.raise_for_status()
                        result = response.json()

                    if "comparison" in result:
                        st.divider()
                        st.markdown("### Comparison Results")
                        st.markdown(result["comparison"])
                    else:
                        st.error(result.get("error", "Comparison failed."))

                except requests.exceptions.RequestException as error:
                    st.error(f"Comparison failed: {error}")


# =========================================================
# RESEARCH ASSISTANT
# =========================================================

elif page == "Research Assistant":

    # Compact header

    st.markdown(
        '<div class="chat-heading">PaperScout AI</div>',
        unsafe_allow_html=True
    )

    st.markdown(
        '<div class="chat-description">'
        'Your intelligent research companion'
        '</div>',
        unsafe_allow_html=True
    )

    st.write("")

    # Upload section

    with st.expander("＋  Add research papers (PDF)"):

        st.caption(
            "Upload PDF documents to ask questions about their content."
        )

        uploaded_files = st.file_uploader(
            "Select PDF files",
            type=["pdf"],
            accept_multiple_files=True,
            label_visibility="collapsed"
        )

        if uploaded_files:

            st.write(f"{len(uploaded_files)} file(s) selected")

            if st.button(
                "Upload and Process",
                type="primary",
                use_container_width=True
            ):

                successful = []
                failed = []

                progress = st.progress(0)

                for index, file in enumerate(uploaded_files):

                    try:
                        with st.spinner(f"Processing {file.name}..."):

                            response = requests.post(
                                f"{BACKEND_URL}/papers/upload",
                                files={
                                    "file": (
                                        file.name,
                                        file.getvalue(),
                                        "application/pdf"
                                    )
                                },
                                timeout=300
                            )

                            response.raise_for_status()

                            successful.append(response.json())
                            st.session_state.uploaded_names.append(file.name)

                    except requests.exceptions.RequestException as error:
                        failed.append(file.name)
                        st.error(f"{file.name}: {error}")

                    progress.progress(
                        (index + 1) / len(uploaded_files)
                    )

                st.success(f"{len(successful)} paper(s) uploaded successfully.")

                if failed:
                    st.warning(f"{len(failed)} upload(s) failed.")

                if successful:
                    with st.expander("Upload details"):
                        for item in successful:
                            st.json(item)

    # Chat divider

    st.markdown(
        '<div style="height:1px;background:#253149;margin:20px 0;"></div>',
        unsafe_allow_html=True
    )

    # Welcome screen

    if not st.session_state.chat_history:

        st.markdown("""
        <div class="chat-welcome">
            <div class="chat-welcome-icon">✧</div>
            <h2>How can I help with your research?</h2>
            <p>
                Discover papers, understand complex research,
                compare studies and explore uploaded documents.
            </p>
        </div>
        """, unsafe_allow_html=True)

    # Conversation history

    for message in st.session_state.chat_history:

        with st.chat_message(
            message["role"],
            avatar="👤" if message["role"] == "user" else "🤖"
        ):
            st.markdown(message["content"])

    # Chat composer

    user_prompt = st.chat_input(
        "Message PaperScout...",
        key="paperscout_chat_input"
    )

    if user_prompt:

        st.session_state.chat_history.append({
            "role": "user",
            "content": user_prompt
        })

        with st.chat_message("user", avatar="👤"):
            st.markdown(user_prompt)

        with st.chat_message("assistant", avatar="🤖"):

            with st.spinner("Thinking..."):

                try:

                    response = requests.post(
                        f"{BACKEND_URL}/agent/ask",
                        json={"prompt": user_prompt},
                        timeout=180
                    )

                    response.raise_for_status()

                    result = response.json()

                    answer = result.get(
                        "response",
                        result.get("answer", str(result))
                    )

                    st.markdown(answer)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": answer
                    })

                except requests.exceptions.RequestException as error:

                    error_message = f"Unable to get response: {error}"

                    st.error(error_message)

                    st.session_state.chat_history.append({
                        "role": "assistant",
                        "content": error_message
                    })

