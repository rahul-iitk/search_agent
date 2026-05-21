# Google Search Visible Text Extractor

Minimal Python 3.12+ app that opens Google Search with Playwright Chromium in headless mode and prints only the visible text from the results page.

## Setup

```bash
python3.12 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m playwright install chromium
```

## Usage

```bash
python google_search.py "who was second prime minister of india"
```

You can also pipe a query:

```bash
echo "who was second prime minister of india" | python google_search.py
```

## Python API

```python
from google_search import search_google

text = search_google("who was second prime minister of india")
print(text)
```

The function returns the first 50 non-empty visible lines from the Google search page. It does not answer the question, call an LLM, use agents, or perform RAG.

## Streamlit App

Run locally:

```bash
streamlit run streamlit_app.py
```

Deploy on Streamlit Community Cloud:

1. Push these files to a GitHub repository.
2. Create a new Streamlit app.
3. Set the app entry point to:

```text
streamlit_app.py
```

Streamlit Cloud reads `packages.txt` and installs system Chromium for deployment. Locally, install Playwright's Chromium browser with `python -m playwright install chromium`.

The Streamlit app still only returns extracted visible search result page text. It does not answer the query.
