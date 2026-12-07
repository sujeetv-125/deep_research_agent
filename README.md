# Deep Research Agent

A Streamlit-based research assistant that turns a topic into a structured report through a four-stage LangChain pipeline. It uses Mistral for language-model tasks and Tavily for web search.

## What it does

1. **Search agent** — searches the web for sources related to the topic using Tavily.
2. **Reader agent** — selects a URL from the search results and retrieves page text.
3. **Writer chain** — drafts a report with an introduction, body, conclusion, and references.
4. **Critic chain** — reviews the draft and returns a score, strengths, weaknesses, and a verdict.

The Streamlit interface displays the intermediate results, final report, and critique. It also provides a Markdown download and session-only run history.

## Architecture

```text
Research topic
     |
     v
Search agent (Tavily)
     |
     v
Reader agent (scrape selected URL)
     |
     v
Writer chain (Mistral)
     |
     v
Critic chain (Mistral)
     |
     v
Report + critique
```

The search and reader stages are tool-using agents. The writer and critic are prompt-and-model chains. All four stages use the configured Mistral chat model.

## Tech stack

- Python
- Streamlit
- LangChain and LangGraph
- Mistral via `langchain-mistralai`
- Tavily search
- Requests and BeautifulSoup for page retrieval
- python-dotenv for local environment configuration

## Project structure

```text
.
├── agents.py        # Search/reader agents and writer/critic chains
├── tools.py         # Tavily search and URL scraping tools
├── app.py           # Streamlit interface
├── pipeline.py      # Command-line entry point
├── requirements.txt
└── README.md
```

## Setup

Python 3.14 and `uv` are the versions/tools documented in the project requirements. Other compatible Python versions may work, but are not verified here.

### 1. Clone the repository

```bash
git clone https://github.com/sujeetv-125/deep_research_agent.git
cd deep_research_agent
```

### 2. Create an environment and install dependencies

With `uv`:

```bash
uv venv --python 3.14
source .venv/bin/activate
uv pip install -r requirements.txt
```

Or with pip:

```bash
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

### 3. Configure API keys

Create a `.env` file in the project root:

```env
MISTRAL_API_KEY=your_mistral_api_key
TAVILY_API_KEY=your_tavily_api_key
```

Keep this file private and do not commit real credentials.

### 4. Run the app

```bash
streamlit run app.py
```

To run the command-line version instead:

```bash
python pipeline.py
```

## Tests

Install the test dependencies and run the URL-safety tests:

```bash
pip install -r requirements-dev.txt
TAVILY_API_KEY=ci-placeholder-key pytest -q
```

GitHub Actions runs Python compilation and these tests on pushes and pull requests. The tests cover URL validation rules; they do not replace end-to-end testing against live websites.

## Using the Streamlit app

1. Enter a research topic.
2. Select **Run Research**.
3. Follow the four pipeline stages as they execute.
4. Review the report and critic feedback in the results tabs.
5. Download the report as a Markdown file if needed.

Run history is stored in Streamlit session state; it is not persisted to a database or across sessions.

## Configuration

The Mistral model and temperature are currently configured in `agents.py`:

- Model: `mistral-small-2506`
- Temperature: `0.7`

Change these values in the source if you want to experiment with a different supported model or generation setting.

## Current limitations

- The reader agent selects and scrapes one URL rather than synthesizing multiple full-text sources.
- The scraper returns at most 3,000 characters of extracted page text.
- Some websites may block automated requests or return content that is difficult to parse.
- The application does not persist research runs to a database.
- Generated reports and critic scores are model outputs, not guarantees of factual accuracy. Check important claims against the linked source material.
- The scraper accepts only HTTP and HTTPS URLs on standard ports, rejects private/reserved DNS results, disables ambient HTTP proxy settings, verifies the connected peer IP against the validated DNS results, and does not follow redirects. These controls reduce SSRF and DNS-rebinding risk, but should still be combined with outbound network restrictions when deployed for untrusted users.

## Possible next improvements

- Read and compare several sources per research run.
- Preserve source metadata and cite references in a consistent format.
- Add retries and clearer error handling for failed page retrieval.
- Add integration tests for the complete HTTP fetch path and connected-peer validation.
- Add evaluation tests for source relevance and report faithfulness.
- Persist run history for users who need it across sessions.
