import os
import time
import requests
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types

load_dotenv ()
client = genai.Client(api_key=os.environ.get("GEMINI_API_KEY"))


def search_tech_news(topic: str) -> list[dict]:
    """Search recent tech and AI discusions from Hacker News API."""
    print(f"[Reasearch Tool]-> Searching Live Tech News for :'{topic}'")
    
    try:
        url = "".join([
            "https://", "hn.algolia.com", "/api/v1/search?query=",
            requests.utils.quote(topic), "&tags=story&hitsPerPage=4"
        ])
        res = requests.get(url, timeout=10).json()
        hits = []
        for item in res.get ("hits",[]):
            hits.append({
                "title" : item.get("title", "no title"),
                "points" : item.get("points", 0),
                "url" : item.get("url") or f"https://ycombinator.com{item.get("objectID")}",
            })
        return hits

    except Exception as e:
        return[{"error": str(e)}]

# 2. Reusable Gemini Caller with 503 Retry Resilience
def call_gemini(prompt: str, system_instruction: str, response_schema=None, tools=None) -> str:
    config_args = {
        "system_instruction": system_instruction,
        "temperature": 0.2 if response_schema is None else 0,
    }
    if response_schema:
        config_args["response_mime_type"] = "application/json"
        config_args["response_schema"] = response_schema
    if tools:
        config_args["tools"] = tools



    for attempt in range(1, 4):
        try:
            if tools:
                chat = client.chats.create(
                model="gemini-3.5-flash-lite",

                config=types.GenerateContentConfig(**config_args),
                )
                return chat.send_message(prompt).text
            else:
                response = client.models.generate_content(
                    model="gemini-3.5-flash-lite",
                    contents=prompt,
                    config=types.GenerateContentConfig(**config_args),
                )
                return response.text
        except Exception as e:
            if "503" in str(e) and attempt < 3:
                print(f"[Server busy (503), retrying in 3s... Attempt {attempt}/3]")
                time.sleep(3)
            else:
                raise

# 3. Agent 1: Senior Tech Researcher
def researcher_agent (topic: str) -> str:
    print(f"\n[Agent 1- Research]: Gathering live source on : '{topic}'...")
    system_prompt = (
        "You are a Senior Technology Readearcher. Always Call `search_tech_news` to gather real headlines"
        "and discussion links, then summarize the key fact clearly with source titles."
    )
    return call_gemini(
        prompt= f"Research the Latest industry developments and discussions about:{topic}",
        system_instruction=system_prompt,
        tools = [search_tech_news]
    )



class MarketAnalysis(BaseModel):
    topic: str = Field(description="The Technology or Market topic Analyzed.")
    maturity_level: str = Field(description="Classify as 'Early Expiremental', 'Rapid Growing', or 'Mainstream Production'")
    key_trends: list[str] = Field(description="Three Concrete technical trends backed by live research")
    business_opportunities: list [str] = Field(description= "2 pracrrical ways companies can use this technology")
    technical_risks: list[str]= Field(description= "2 Engineering or security risks to watch out for")


# 5. Agent 2: Structured Intelligence Analyst
def analyst_agent(topic:str, research_notes:str)-> MarketAnalysis:
    print(f"\n[Agent 2 - Anaylst]: Structuring insights and risks for '{topic}'...")
    system_prompt = (
        "You are a principall AI strategy Analyst. Extract Structured trends, business opportunities,"
        "and techincal risks strictly from the provided research notes."
    )
    raw_json = call_gemini(
        prompt=f"Topic:{topic}\n\nResearch Notes:\n{research_notes}",
        system_instruction=system_prompt,
        response_schema=MarketAnalysis,
    )
    return MarketAnalysis.model_validate_json(raw_json)


# 6. Agent 3: Executive Briefing Writer
def writer_agent(analysis:MarketAnalysis)->str:
    print(f"\n[Agent 3 - Executive Writer]: Drafting Board-ready briefing...")
    system_prompt = (
        "You are an Executive tech Communication specialist. Turn the Structured analysis into crisp,"
        "scannable 150-word executive memo with bullet points and a clear bottom-line recommendation."
    )
    return call_gemini(
        prompt=f"Create an executive briefing from this validated analysis:\n\n{analysis.model_dump_json(indent=2)}",
        system_instruction=system_prompt,
    )

# 7. Full Multi-Agent Orchestrator
def run_multi_agent_pipeline(topic:str) ->dict:
    research_notes = researcher_agent(topic)
    structured_analysis = analyst_agent(topic, research_notes)
    executive_briefing = writer_agent(structured_analysis)

    return{
        "research_notes" : research_notes,
        "analysis": structured_analysis,
        "briefing": executive_briefing,
    }


# Isolated Test for Step 2
if __name__ == "__main__":
    output = run_multi_agent_pipeline("Model Context Protocol MCP")
    print("\n" + "=" * 60 + "\n[AGENT 2 - PYDANTIC ANALYSIS]: \n" + "=" *60)
    print(output["analysis"].model_dump_json(indent=2))
    print("\n" + "=" * 60 + "\n[AGENT 3 - EXECUTIVE BRIEFING]: \n" + "=" *60)
    print(output["briefing"])