from __future__ import annotations

import streamlit as st

from google_search import search_google


st.set_page_config(
    page_title="Google Search Text Extractor",
    layout="centered",
)

st.title("Google Search Text Extractor")

query = st.text_input(
    "Search query",
    placeholder="who was second prime minister of india",
)

if st.button("Search", type="primary", disabled=not query.strip()):
    with st.spinner("Fetching visible Google search text..."):
        try:
            result = search_google(query)
        except Exception as exc:
            st.error(str(exc))
        else:
            st.text_area(
                "Visible search page text",
                value=result,
                height=520,
            )
