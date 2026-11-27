# Day 6: Stateful Customer Support Triage & Human-in-the-Loop Graph (LangGraph)

## What I Built
- Built a stateful multi-branch AI workflow (`support_triage_graph.py`) using **LangGraph**, **Google Gemini**, and **Pydantic** structured outputs.
- **AI Triage & Conditional Routing:** Classifies incoming support tickets (`general_question` vs. `refund_request`) and dynamically routes them down separate graph edges.
- **Human-in-the-Loop (HITL) Safety Gate:** Configured `MemorySaver` checkpointing and `interrupt_before=["process_refund"]` so the agent pauses before issuing financial refunds, waits for manager approval (`y/n`), updates graph state (`update_state`), and resumes seamlessly.

## How to Run

1. **Install dependencies:**
   ```bash
   pip install langgraph google-genai python-dotenv pydantic
   ```

2. **Run the LangGraph HITL workflow:**
   ```bash
   python Day6/support_triage_graph.py
   ```
