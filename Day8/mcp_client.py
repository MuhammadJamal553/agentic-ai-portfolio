import os
import sys
import time
import asyncio
from pathlib import Path
from dotenv import load_dotenv
from google import genai
from google.genai import types
from mcp.client import Client
from mcp.client.stdio import StdioServerParameters, stdio_client

load_dotenv()
gemini_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


SERVER_SCRIPT = str(Path(__file__).parent / "mcp_server.py")

async def run_mcp_gemini_agent(user_query:str):
    print(f"\nUser Query: '{user_query}'\n" + "=" * 60)


    server_params = StdioServerParameters(
        command = sys.executable,
        args = [SERVER_SCRIPT],
    )


    async with Client(stdio_client(server_params)) as mcp_client:

        tool_result = await mcp_client.list_tools()
        print("[MCP Discovery] Found Tools:", [t.name for t in tool_result.tools])

        gemini_declarations = []
        for t in tool_result.tools:
            gemini_declarations.append(
                types.FunctionDeclaration(
                    name = t.name,
                    description = t.description,
                    parameters_json_schema = t.input_schema,
                )
            )
        gemini_tools = [types.Tool(function_declarations = gemini_declarations)]

        contents = [types.Content(role="user", parts=[types.Part.from_text(text=user_query)])]

        for step in range (1, 6):
            for attempt in range (1, 4):
                try:
                    response =  gemini_client.models.generate_content(
                        model = "gemini-3.5-flash-lite",
                        contents = contents,
                        config = types.GenerateContentConfig(
                            system_instruction = "You are an enterprise operations assistant. Always use you discovered MCP tools for SLA Credit and currency calculations.",
                            tools = gemini_tools,
                            temperature = 0,
                        ),
                    )
                    break
                except Exception as e:
                    if "503" in str(e) and attempt < 3 :
                        print(f"[Server Busy (503), retrying in 3s... Attempt{attempt}/3]")
                        time.sleep(3)
                    else:
                        raise

            candidate = response.candidates[0].content
            contents.append(candidate)


            function_calls = [p.function_call for p in candidate.parts if p.function_call]
            if not function_calls:
                print(f"\n[Final Answer]:\n{response.text}")
                return


            tool_response_parts = []
            for fc in function_calls:
                print(f"[Step{step} - MCP Call]: Calling '{fc.name}'with {fc.args}")
                mcp_res = await mcp_client.call_tool(fc.name,dict(fc.args))
                result_text = mcp_res.content[0].text
                print(f"[Step {step} MCP Observation]: {result_text}")
                tool_response_parts.append(
                    types.Part.from_function_response(
                        name = fc.name,
                        response = {"result": result_text},
                    )
                )
            contents.append(types.Content(role= "user", parts=tool_response_parts))
if __name__ == "__main__":
    asyncio.run(
        run_mcp_gemini_agent(
            "Our Monthly Cloud Uptime Dropped to 98.8% on a $4000 bill. Calculate our SLA Credit in USD and Convert that credit amount into AED."
        )
    )