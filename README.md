# 🔎 Deep Research Agent — Multi-Agent Research Pipeline

An automated research assistant built with **LangChain**, **Mistral AI**, and **Tavily**.
Give it a topic, and a team of four cooperating AI components will search the
web, read the best source in depth, write a structured report, and critique
its own output — all wrapped in a simple **Streamlit** UI.

---

## 1. How it works

The system is a **4-stage pipeline**, where each stage is either an *agent*
(an LLM that can autonomously decide to call a tool) or a *chain* (a fixed
prompt → LLM → output flow).

```
   topic
     │
     ▼
┌─────────────────┐   uses tool: web_search (Tavily)
│  1. Search Agent │──────────────────────────────────► list of sources
└─────────────────┘
     │
     ▼
┌─────────────────┐   uses tool: scrape_url
│  2. Reader Agent │──────────────────────────────────► full page content
└─────────────────┘
     │
     ▼
┌─────────────────┐
│  3. Writer Chain │──────────────────────────────────► draft report
└─────────────────┘   (Intro / Body / Conclusion / References)
     │
     ▼
┌─────────────────┐
│  4. Critic Chain │──────────────────────────────────► score + feedback
└─────────────────┘   (Strengths / Weaknesses / Verdict)
```

### Stage 1 — Search Agent
Built with `create_agent()` and equipped with a `web_search` tool. Given the
topic, it autonomously decides what to search for and returns a summary of
recent, reliable sources (including URLs).

### Stage 2 — Reader Agent
Built the same way, but equipped with a `scrape_url` tool instead. It reads
the Search Agent's output, picks the single most relevant URL, and scrapes
that page for deeper detail than a search snippet could provide.

### Stage 3 — Writer Chain
A plain prompt → LLM → string chain (no tools, no autonomy). It receives the
topic plus the combined research from stages 1 and 2, and writes a report
with four fixed sections: **Introduction, Body, Conclusion, References**.

### Stage 4 — Critic Chain
Another prompt → LLM → string chain. It reviews the Writer's report and
returns a structured critique: a **score out of 10**, **strengths**,
**weaknesses**, and a **one-line verdict**. This acts as an automatic
quality check / self-review loop.

All four stages share the same underlying model
(`ChatMistralAI`, `mistral-small-2506`, temperature `0.7`).

---

## 2. Project structure

```
.
├── agents.py        # Defines the 4 pipeline components (search/reader agents, writer/critic chains)
├── pipeline.py       # CLI entry point — runs the pipeline start-to-finish and prints to console
├── app.py            # NEW — Streamlit UI wrapping the pipeline with live step-by-step feedback
├── tools.py           # Your existing file — must define `web_search` and `scrape_url` (Tavily-backed)
├── .env               # API keys (not committed to version control)
└── README.md          # This file
```

> `tools.py` isn't included in this delivery — it's assumed to already exist
> in your project (as referenced by `agents.py`) and to define `web_search`
> and `scrape_url`, most likely using the **Tavily API**.

---

## 3. Setup

### 3.1 Install dependencies

```bash
pip install streamlit langchain langchain-mistralai langchain-core python-dotenv tavily-python
```

(Add/remove packages depending on exactly how your `tools.py` implements
`web_search` / `scrape_url`.)

### 3.2 Configure API keys

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_mistral_api_key_here
TAVILY_API_KEY=your_tavily_api_key_here
```

`agents.py` already calls `load_dotenv()`, so these will be picked up
automatically.

---

## 4. Running the project

### Option A — Streamlit UI (recommended)

```bash
streamlit run app.py
```

This opens a browser tab where you can:
- Type in a research topic and click **Run Research**
- Watch each of the 4 pipeline stages complete in real time (with expandable
  status panels showing intermediate output)
- View the final results in tabs: **Final Report**, **Critic Feedback**,
  **Raw Search Result**, and **Scraped Content**
- Download the finished report as a Markdown file
- Revisit past runs from the sidebar **History** panel (kept for the current
  browser session)

### Option B — Command line

```bash
python pipeline.py
```

This prompts you for a topic in the terminal and prints each stage's output
as it runs (search result → scraped content → report → feedback).

---

## 5. Output

Each run produces a `state` dictionary with four keys:

| Key               | Description                                          |
|-------------------|-------------------------------------------------------|
| `search_result`   | Raw output from the Search Agent                      |
| `scraped_content` | Full scraped text of the chosen source                |
| `report`          | Final structured report (Intro/Body/Conclusion/Refs)  |
| `feedback`        | Critic's score, strengths, weaknesses, and verdict     |

---

## 6. Customization ideas

- **Swap the model**: change `model="mistral-small-2506"` in `agents.py` to
  a larger Mistral model for higher-quality output (at higher cost/latency).
- **Multi-source reading**: extend the Reader Agent to scrape 2–3 URLs
  instead of just one, for broader coverage.
- **Feedback loop**: feed the Critic's feedback back into the Writer Chain
  to auto-revise the report until it hits a target score.
- **Export formats**: add PDF/Word export alongside the Markdown download
  already in the Streamlit app.

---

## 7. Notes & limitations

- The pipeline calls the Mistral API 4+ times per run (2 agent calls, each
  of which may itself call a tool + reasoning step, plus 2 chain calls), so
  expect each research run to take anywhere from ~20–90 seconds depending on
  topic complexity and API latency.
- Search/scrape quality depends entirely on Tavily's results — very niche or
  very recent topics may return sparse information.
- No persistent storage: history in the Streamlit app only lasts for the
  current browser session (nothing is saved to disk or a database).
