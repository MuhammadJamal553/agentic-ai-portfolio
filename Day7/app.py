import streamlit as st
from multi_agent_pipeline import researcher_agent, analyst_agent, writer_agent

st.set_page_config(page_title="Multi-Agent AI Research Team", page_icon="🤖", layout="wide")

st.title("🤖 Multi-Agent Tech Intelligence & Briefing System")
st.caption("Powered by Google Gemini, Live Hacker News API & Pydantic Structured Outputs")

topic = st.text_input(
    "Enter any technology or AI topic to research:",
    value="Model Context Protocol MCP",
)

if st.button("Run 3-Agent Pipeline", type="primary"):
    if not topic.strip():
        st.warning("Please enter a topic first.")
    else:
        with st.status("Running Multi-Agent Workflow...", expanded=True) as status:
            st.write("🔍 **Agent 1 (Researcher):** Searching live tech news & gathering sources...")
            research_notes = researcher_agent(topic)

            st.write("📊 **Agent 2 (Analyst):** Structuring trends, opportunities & risks via Pydantic...")
            analysis = analyst_agent(topic, research_notes)

            st.write("✍️ **Agent 3 (Executive Writer):** Drafting board-ready executive briefing...")
            briefing = writer_agent(analysis)

            status.update(label="Multi-Agent Briefing Complete!", state="complete", expanded=False)

        # Display Results in Clean Tabs
        tab1, tab2, tab3 = st.tabs(["📄 Executive Briefing", "📊 Structured Analysis (Pydantic)", "🔍 Raw Live Research"])

        with tab1:
            st.markdown(briefing)

        with tab2:
            st.metric("Technology Maturity Level", analysis.maturity_level)
            col1, col2 = st.columns(2)
            with col1:
                st.subheader("🚀 Business Opportunities")
                for opp in analysis.business_opportunities:
                    st.success(opp)
            with col2:
                st.subheader("⚠️ Technical Risks")
                for risk in analysis.technical_risks:
                    st.error(risk)
            with st.expander("View Raw Validated Pydantic JSON"):
                st.json(analysis.model_dump())

        with tab3:
            st.markdown(research_notes)
