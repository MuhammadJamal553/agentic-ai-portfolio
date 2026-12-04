# 🤖 Agentic AI Engineering Portfolio

A hands-on, daily engineering portfolio building production-grade **AI Agents, Agentic RAG, Stateful Workflows, and Multi-Agent Systems** from scratch using Python, Google Gemini, Pydantic, ChromaDB, LangGraph, and Streamlit.

## 📅 Week 1: Core Agentic Architectures & Production Patterns

| Day | Project | Key Concepts & Stack |
| :--- | :--- | :--- |
| **Day 1** | [Custom Tool Wrapper](./Day1) | Tool serialization (`to_string`), callable wrappers (`__call__`), Python OOP |
| **Day 2** | [Multi-Step Tool-Chaining Agent](./Day2) | Autonomous function calling, sequential tool execution (`google-genai`) |
| **Day 3** | [Live API & Structured Output Agent](./Day3) | Real-time REST APIs (`Open-Meteo`, `ExchangeRate-API`), **Pydantic** schema validation, `503` retry resilience |
| **Day 4** | [Self-Reflection Generator–Critic Agent](./Day4) | Iterative quality loops, automated critique scoring (`CriticResult`), self-correction |
| **Day 5** | [Self-Grading Enterprise Agentic RAG](./Day5) | Vector search (**ChromaDB**), LLM relevance grading, query rewriting, citation grounding |
| **Day 6** | [LangGraph Support Triage & HITL](./Day6) | State machines (`StateGraph`), conditional routing, `MemorySaver` checkpoints, **Human-in-the-Loop** (`interrupt_before`) |
| **Day 7** | [Multi-Agent Intelligence Web App](./Day7) | 3-agent collaboration (`Researcher → Analyst → Writer`), live Hacker News API, **Streamlit** UI |

## 🛠️ Tech Stack
- **LLMs & SDKs:** Google Gemini (`google-genai`), OpenAI SDK
- **Orchestration & Memory:** LangGraph, ChromaDB
- **Validation & UI:** Pydantic, Streamlit, Python `requests` & `dotenv`


## 🚀 Week 2: Protocols, Frameworks & Production Deployment

| Day | Project | Key Concepts & Stack |
| :--- | :--- | :--- |
| **Day 8** | [Custom MCP Server & Client](./Day8) | **Model Context Protocol (MCP v2)**, `stdio` transport, dynamic tool discovery (`list_tools`), Google Gemini |
