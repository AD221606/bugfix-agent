import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
import json
from tools import TOOLS, read_file

load_dotenv(find_dotenv())

MODEL = os.getenv("MODEL")

client = OpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.environ["API_KEY"]
)

messages=[
    {"role":"system", "content":"You are a small coding agent, every file lives inside the src directory"},
    {"role":"user", "content": "what is inside xyz.txt?"}
]

tools = [{
    "type": "function",
    "function": {
        "name": "read_file",
        "description": "Read and return the contents of a text file.",
        "parameters": {
            "type": "object",
            "properties": {
                "path": {"type": "string", "description": "Path to the file"}
            },
            "required": ["path"],
        },
    },
}]

max_steps = 5

for step in range(max_steps):
    response = client.chat.completions.create(
        model=MODEL,
        messages=messages,
        tools=tools,
    )

    msg = response.choices[0].message
    messages.append(msg)

    if not msg.tool_calls:          
        print(msg.content)
        break

    for call in msg.tool_calls:
        name = call.function.name
        try:
            args = json.loads(call.function.arguments)
            result = TOOLS[name](**args)
        except Exception as e:
            result = f"Error: {e}"

        messages.append({
            "role": "tool",
            "tool_call_id": call.id,
            "content": str(result),
        })
else:
    print("Stopped: hit the step limit.")