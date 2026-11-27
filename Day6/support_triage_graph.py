import os
import time
from typing import TypedDict, Literal
from dotenv import load_dotenv
from pydantic import BaseModel, Field
from google import genai
from google.genai import types
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import MemorySaver


load_dotenv()
client = genai.Client(api_key=load_dotenv("GEMINI_API_KEY"))

class TicketState(TypedDict):
    ticket_text: str
    category: str          # "general_question" or "refund_request"
    refund_amount: float
    draft_reply: str
    human_approved: bool
    final_status: str


# 2. Build Two Simple Nodes to Verify LangGraph Plumbing
def receive_ticket_node(state: TicketState) -> dict:
    print(f"[Node 1 - Receive Ticket]: '{state['ticket_text']}'")
    return {"final_status": "RECEIVED"}


def close_ticket_node(state: TicketState) -> dict:
    print(f"[Node 2 - Close Ticket]: Status is '{state['final_status']}'")
    return {"final_status": "COMPLETED"}


# 3. Wire Nodes Together into a Compiled Graph
workflow = StateGraph(TicketState)
workflow.add_node("receive_ticket", receive_ticket_node)
workflow.add_node("close_ticket", close_ticket_node)

workflow.add_edge(START, "receive_ticket")
workflow.add_edge("receive_ticket", "close_ticket")
workflow.add_edge("close_ticket", END)

app = workflow.compile()

# 2. Pydantic Schema for AI Ticket Classification
class TicketClassification(BaseModel):
    category: Literal["general_question", "refund_request"] = Field(
        description="Classify as 'refund_request' if the user asks for money back or a refund, else 'general_question'."
    )
    refund_amount: float = Field(
        description="Extracted refund amount in USD if requested, otherwise 0.0."
    )


# 3. Helper with 503 Retry Resilience
def call_gemini(prompt: str, system_instruction: str, response_schema=None) -> str:
    config_args = {
        "system_instruction": system_instruction,
        "temperature": 0,
    }
    if response_schema:
        config_args["response_mime_type"] = "application/json"
        config_args["response_schema"] = response_schema

    for attempt in range(1, 4):
        try:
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


# 4. Graph Nodes
def triage_node(state: TicketState) -> dict:
    print(f"\n[Node 1 - Triage]: Analyzing ticket -> '{state['ticket_text']}'")
    raw_json = call_gemini(
        prompt=f"Classify this customer support ticket:\n\n{state['ticket_text']}",
        system_instruction="You are a SaaS support triage classifier.",
        response_schema=TicketClassification,
    )
    parsed = TicketClassification.model_validate_json(raw_json)
    print(f"   -> Category: {parsed.category} | Refund Amount: ${parsed.refund_amount}")
    return {"category": parsed.category, "refund_amount": parsed.refund_amount}


def auto_reply_node(state: TicketState) -> dict:
    print("[Node 2A - Auto-Reply]: Drafting helpful response...")
    reply = call_gemini(
        prompt=state["ticket_text"],
        system_instruction="You are a helpful SaaS support engineer. Give a concise 2-sentence answer.",
    )
    return {"draft_reply": reply, "final_status": "AUTO_RESOLVED"}


def process_refund_node(state: TicketState) -> dict:
    if not state.get("human_approved"):
        print("[Node 2B - Process Refund]: Refund REJECTED by human manager.")
        return {
            "draft_reply": "Your refund request was reviewed by our billing team and could not be approved at this time.",
            "final_status": "REFUND_REJECTED",
        }

    print(f"[Node 2B - Process Refund]: APPROVED! Issuing ${state['refund_amount']} refund...")
    return {
        "draft_reply": f"Your refund of ${state['refund_amount']} has been approved and processed.",
        "final_status": "REFUND_ISSUED",
    }


def route_ticket(state: TicketState) -> str:
    if state["category"] == "refund_request":
        return "process_refund"
    return "auto_reply"


# 6. Wire Graph with Checkpointer & Human-in-the-Loop Interrupt
workflow = StateGraph(TicketState)
workflow.add_node("triage", triage_node)
workflow.add_node("auto_reply", auto_reply_node)
workflow.add_node("process_refund", process_refund_node)

workflow.add_edge(START, "triage")
workflow.add_conditional_edges(
    "triage",
    route_ticket,
    {
        "auto_reply": "auto_reply",
        "process_refund": "process_refund",
    },
)
workflow.add_edge("auto_reply", END)
workflow.add_edge("process_refund", END)

memory = MemorySaver()
# Graph will automatically PAUSE right before entering 'process_refund'!
app = workflow.compile(checkpointer=memory, interrupt_before=["process_refund"])


# 7. Interactive Human-in-the-Loop Runner
def handle_ticket_with_hitl(ticket_text: str, thread_id: str):
    config = {"configurable": {"thread_id": thread_id}}
    initial_state = {
        "ticket_text": ticket_text,
        "category": "",
        "refund_amount": 0.0,
        "draft_reply": "",
        "human_approved": False,
        "final_status": "",
    }

    # Run until completion OR until an interrupt checkpoint pauses the graph
    app.invoke(initial_state, config=config)

    # Check if the graph paused waiting for human approval
    snapshot = app.get_state(config)
    if snapshot.next and "process_refund" in snapshot.next:
        amount = snapshot.values["refund_amount"]
        print(f"\n[HITL PAUSE] Agent paused before issuing ${amount} refund!")
        decision = input("Manager Approval Required -> Approve refund? (y/n): ").strip().lower()

        # Update the saved graph state with the human manager's decision
        app.update_state(config, {"human_approved": (decision == "y")})

        # Resume the graph from the exact paused checkpoint!
        final_state = app.invoke(None, config=config)
    else:
        final_state = snapshot.values

    print(f"[Final Status]: {final_state['final_status']} | Reply: {final_state['draft_reply']}\n" + "-" * 60)


if __name__ == "__main__":
    handle_ticket_with_hitl("How do I rotate my production API key?", thread_id="ticket-101")
    handle_ticket_with_hitl("I was double-charged $250 on my invoice today. Please refund it immediately.", thread_id="ticket-102")
