from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import json
from llm.custom_adapter import send_chat_request
from tools import *
from tools.tool_registry import TOOLS
from tools.tools_prompt import (build_tool_system_prompt)
from tools.tool_executor import execute_tool
app = FastAPI()

# Allow frontend requests
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Request model
class ChatRequest(BaseModel):
    base_url: str
    api_key: str
    model_name: str
    payload_template: dict
    messages: list

@app.get("/tools")
def get_tools():

    tool_data = {}

    for tool_name, tool_info in TOOLS.items():

        tool_data[tool_name] = {

            "description":
                tool_info["description"],

            "parameters":
                tool_info["parameters"]
        }

    return tool_data
@app.get("/providers")
def get_providers():

    with open("configs/provider.json") as f:
        providers = json.load(f)

    return providers

@app.post("/chat")
def chat(req: ChatRequest):
    system_prompt = build_tool_system_prompt()
    messages = [

        {
            "role": "system",
            "content": system_prompt
        }

    ] + req.messages

    response = send_chat_request(
        base_url=req.base_url,
        api_key=req.api_key,
        model_name=req.model_name,
        payload_template=req.payload_template,
        messages=messages
    )
    print("RAW LLM RESPONSE:", response)
    try:

        tool_request = json.loads(response)

        if "tool" in tool_request:

            tool_result = execute_tool(

                tool_request["tool"],

                tool_request["arguments"]
            )
            print(f"tool_result -- {tool_result}")

            return {

                "type": "tool",

                "tool_call": tool_request,

                "tool_result": tool_result
            }

    except:
        pass


    # Normal chat response
    return {

        "type": "chat",

        "content": response
    }


