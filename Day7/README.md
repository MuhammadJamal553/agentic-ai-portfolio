# Day 7: Multi-Agent Tech Intelligence & Briefing System (Streamlit Web App)

## What I Built
- Built a 3-agent collaborative pipeline (`multi_agent_pipeline.py`) powered by **Google Gemini**, **Pydantic**, and the live **Hacker News Algolia API**.
- **Agent 1 (Researcher):** Searches live industry discussions and extracts real source links.
- **Agent 2 (Analyst):** Structures key trends, business opportunities, and technical risks into a validated `MarketAnalysis` Pydantic schema.
- **Agent 3 (Executive Writer):** Synthesizes the validated JSON into a board-ready executive memo.
- **Interactive Web UI (`app.py`):** Wrapped the pipeline in a **Streamlit** dashboard with real-time progress tracking and tabbed views.

## How to Run

1. **Install dependencies:**
   ```bash
   pip install streamlit google-genai python-dotenv pydantic requests
   ```

2. **Launch the web app:**
   ```bash
   streamlit run Day7/app.py
   ```
