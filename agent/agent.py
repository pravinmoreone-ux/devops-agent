from groq import Groq
from dotenv import load_dotenv
from agent.tools import TOOLS
import json

load_dotenv()

TOOL_DEFINITIONS = [
    {
        "type": "function",
        "function": {
            "name": "run_code_check",
            "description": "Checks the Python app code for syntax errors.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "run_tests",
            "description": "Runs automated tests using pytest.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "build_docker",
            "description": "Builds a container image of the app using Podman.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "deploy_app",
            "description": "Deploys and runs the app as a Podman container.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "check_health",
            "description": "Checks if the deployed container ran successfully.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "generate_report",
            "description": "Generates a full pipeline status report.",
            "parameters": {
                "type": "object",
                "properties": {}
            }
        }
    },
]

def run_agent(user_request: str):
    client = Groq()
    messages = [
        {
            "role": "system",
            "content": (
                "You are an expert DevOps AI assistant. "
                "When given a task, use the available tools "
                "to complete it step by step. Always run tools "
                "in logical order: check code first, then test, "
                "then build, then deploy, then verify health. "
                "After all tools are done, give a clear summary."
            )
        },
        {
            "role": "user",
            "content": user_request
        }
    ]

    print(f"\n🤖 Agent received: {user_request}\n")
    print("=" * 50)

    while True:
        response = client.chat.completions.create(
            model="llama-3.3-70b-versatile",
            messages=messages,
            tools=TOOL_DEFINITIONS,
            tool_choice="auto",
            max_tokens=1024,
        )

        message = response.choices[0].message

        # Print anything the agent says as text
        if message.content:
            print(f"\n🧠 Agent: {message.content}")

        # Check if agent wants to use tools
        if message.tool_calls:
            # Add agent message to history
            messages.append({
                "role": "assistant",
                "content": message.content,
                "tool_calls": message.tool_calls
            })

            # Run each tool the agent requested
            for tool_call in message.tool_calls:
                tool_name = tool_call.function.name
                print(f"\n🔧 Running: [{tool_name}]")
                print("   ⏳ Please wait...")

                # Call the actual tool function
                result = TOOLS[tool_name]()
                print(f"   ✅ Done: {result[:80]}...")

                # Send result back to agent
                messages.append({
                    "role": "tool",
                    "tool_call_id": tool_call.id,
                    "content": result,
                })

        else:
            # No more tool calls — agent is done
            break

    print("\n" + "=" * 50)
    print("✅ Agent finished.\n")