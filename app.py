"""
Streamlit UI for the Multi-Agent Deep Research Pipeline
==========================================================
Wraps the Search Agent -> Reader Agent -> Writer Chain -> Critic Chain
pipeline (agents.py / pipeline.py) in an interactive web UI.

Run with:
    streamlit run app.py
"""

import streamlit as st
from datetime import datetime

from agents import (
    build_search_agent,
    build_reader_agent,
    writer_chain,
    critic_chain,
)

# ----------------------------------------------------------------------
# Page config
# ----------------------------------------------------------------------
st.set_page_config(
    page_title="Deep Research Agent",
    page_icon="🔎",
    layout="wide",
)

# ----------------------------------------------------------------------
# Session state
# ----------------------------------------------------------------------
if "state" not in st.session_state:
    st.session_state.state = None
if "history" not in st.session_state:
    st.session_state.history = []  # list of {topic, timestamp, state}

# ----------------------------------------------------------------------
# Sidebar
# ----------------------------------------------------------------------
with st.sidebar:
    st.title("🔎 Deep Research Agent")
    st.markdown(
        "A multi-agent pipeline that **searches**, **reads**, **writes**, "
        "and **critiques** a research report on any topic — powered by "
        "**Mistral AI** and **Tavily**."
    )

    st.divider()
    st.subheader("Pipeline")
    st.markdown(
        """
        1. 🔍 **Search Agent** — finds recent, reliable sources
        2. 📖 **Reader Agent** — scrapes the most relevant page
        3. ✍️ **Writer Chain** — drafts a structured report
        4. 🧐 **Critic Chain** — scores and reviews the draft
        """
    )

    st.divider()
    if st.session_state.history:
        st.subheader("History")
        for i, item in enumerate(reversed(st.session_state.history)):
            if st.button(f"🕘 {item['topic'][:30]}", key=f"hist_{i}"):
                st.session_state.state = item["state"]
                st.rerun()

    st.divider()
    st.caption(
        "Requires `MISTRAL_API_KEY` and `TAVILY_API_KEY` set in your "
        "`.env` file. See README.md for setup."
    )

# ----------------------------------------------------------------------
# Main area — input
# ----------------------------------------------------------------------
st.header("Start a new research run")

col1, col2 = st.columns([4, 1])
with col1:
    topic = st.text_input(
        "Research topic",
        placeholder="e.g. The impact of quantum computing on cryptography",
        max_chars=300,
        label_visibility="collapsed",
    )
with col2:
    run_clicked = st.button("🚀 Run Research", type="primary", use_container_width=True)

# ----------------------------------------------------------------------
# Pipeline execution (with live status updates in the UI)
# ----------------------------------------------------------------------
def run_pipeline_with_ui(topic: str) -> dict:
    state = {}

    # Step 1 — Search agent
    with st.status("🔍 Step 1/4 — Search agent is finding sources...", expanded=True) as status:
        search_agent = build_search_agent()
        search_result = search_agent.invoke(
            {"messages": [("user", f"find recent, reliable and detailed information about {topic}")]}
        )
        state["search_result"] = search_result["messages"][-1].content
        st.write(state["search_result"][:1500] + ("..." if len(state["search_result"]) > 1500 else ""))
        status.update(label="✅ Step 1/4 — Search complete", state="complete", expanded=False)

    # Step 2 — Reader agent
    with st.status("📖 Step 2/4 — Reader agent is scraping the best source...", expanded=True) as status:
        reader_agent = build_reader_agent()
        reader_result = reader_agent.invoke({
            "messages": [(
                "user",
                f"based on the following search result about '{topic}', "
                f"pick the most relevant URL and scrape it for deeper content.\n\n"
                f"search result:\n\n{state['search_result'][:8000]}"
            )]
        })
        state["scraped_content"] = reader_result["messages"][-1].content
        st.write(state["scraped_content"][:1500] + ("..." if len(state["scraped_content"]) > 1500 else ""))
        status.update(label="✅ Step 2/4 — Scraping complete", state="complete", expanded=False)

    # Step 3 — Writer chain
    with st.status("✍️ Step 3/4 — Writer chain is drafting the report...", expanded=True) as status:
        research_combined = (
            f"search result:\n{state['search_result']}\n\n"
            f"detailed scraped content:\n{state['scraped_content']}"
        )
        state["report"] = writer_chain.invoke({
            "topic": topic,
            "research": research_combined,
        })
        st.write(state["report"][:1500] + ("..." if len(state["report"]) > 1500 else ""))
        status.update(label="✅ Step 3/4 — Report drafted", state="complete", expanded=False)

    # Step 4 — Critic chain
    with st.status("🧐 Step 4/4 — Critic is reviewing the report...", expanded=True) as status:
        state["feedback"] = critic_chain.invoke({"report": state["report"]})
        st.write(state["feedback"])
        status.update(label="✅ Step 4/4 — Review complete", state="complete", expanded=False)

    return state


if run_clicked:
    if not topic.strip():
        st.warning("Please enter a research topic before running.")
    else:
        try:
            result_state = run_pipeline_with_ui(topic.strip())
            st.session_state.state = result_state
            st.session_state.history.append({
                "topic": topic.strip(),
                "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
                "state": result_state,
            })
            st.success("Research pipeline finished! Scroll down for the results. 🎉")
        except Exception:
            st.error("The research pipeline failed. Check the server logs for details; internal errors are not shown in the browser.")

# ----------------------------------------------------------------------
# Results display
# ----------------------------------------------------------------------
if st.session_state.state:
    state = st.session_state.state
    st.divider()
    st.header("Results")

    tab_report, tab_feedback, tab_search, tab_scraped = st.tabs(
        ["📄 Final Report", "🧐 Critic Feedback", "🔍 Raw Search Result", "📖 Scraped Content"]
    )

    with tab_report:
        st.markdown(state.get("report", "_No report generated._"))
        st.download_button(
            "⬇️ Download report as Markdown",
            data=state.get("report", ""),
            file_name="research_report.md",
            mime="text/markdown",
        )

    with tab_feedback:
        st.markdown(state.get("feedback", "_No feedback generated._"))

    with tab_search:
        st.text(state.get("search_result", "_No search result._"))

    with tab_scraped:
        st.text(state.get("scraped_content", "_No scraped content._"))