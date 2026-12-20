import os
from dotenv import load_dotenv, find_dotenv
from openai import OpenAI
import json
from tools import tools_desc, make_tools
from sandbox import Sandbox

load_dotenv(find_dotenv())

MODEL = os.getenv("MODEL")

client = OpenAI(
    base_url=os.environ["BASE_URL"],
    api_key=os.environ["API_KEY"]
)

messages=[
    {"role":"system", "content": "You are a small coding agent. Your files are in /work inside a sandbox "
        "with no network access. You cannot install packages."},
    {"role":"user", "content": "what is inside what is inside buggy.py?"}
]



max_steps = 5
with Sandbox() as sb:
    TOOLS = make_tools(sb) 
    sb.write_file("buggy.py", "def add(a, b):\n    return a - b\n")
    print(sb.run(["ls", "-la"]))
    print(sb.run(["cat", "buggy.py"]))
    for step in range(max_steps):
        response = client.chat.completions.create(
            model=MODEL,
            messages=messages,
            tools=tools_desc,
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

