
import os
import json
from dotenv import load_dotenv
from google import genai
from tools import AVAILABLE_TOOLS

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
MODEL_NAME = os.getenv("GEMINI_MODEL", "gemini-3.5-flash-lite")

if not API_KEY:
    raise ValueError("GEMINI_API_KEY not found in .env file.")

client = genai.Client(api_key=API_KEY)


TOOL_DESCRIPTIONS = """
You are an intelligent multi-tool AI agent.

You have access to three tools:

1. calculator(expression)
   Performs mathematical calculations.
   Example: "250 * 4 + 100"

2. web_search(query)
   Searches the internet.
   Example: "Latest developments in Generative AI"

3. read_file(filename)
   Reads text files from the project's data folder.
   Available file: project_notes.txt

YOUR TASK:
- Understand the user's question.
- Select all tools needed to answer it.
- You may select multiple tools for one question.
- Do not select unnecessary tools.
- Never invent tool results.
- If no tool is needed, answer directly.

RESPONSE FORMAT:

If tools are required, return valid JSON:

{
    "tool_calls": [
        {
            "tool": "calculator",
            "input": "250 * 4 + 100"
        },
        {
            "tool": "read_file",
            "input": "project_notes.txt"
        }
    ],
    "direct_answer": ""
}

If no tool is required, return:

{
    "tool_calls": [],
    "direct_answer": "Your answer here"
}

Return ONLY valid JSON.
"""


def ask_gemini(prompt):
    response = client.models.generate_content(
        model=MODEL_NAME,
        contents=prompt
    )
    return response.text.strip()


def run_agent(user_question):
    """Selects and executes multiple tools and generates a final answer."""

    try:
        decision_prompt = f"""
{TOOL_DESCRIPTIONS}

User question:
{user_question}
"""

        decision = ask_gemini(decision_prompt)

        decision = decision.replace("```json", "")
        decision = decision.replace("```", "").strip()

        action = json.loads(decision)

        tool_calls = action.get("tool_calls", [])
        direct_answer = action.get("direct_answer", "")

        # Handle direct answers without tools
        if not tool_calls:
            return direct_answer or "I could not determine an answer."

        if not isinstance(tool_calls, list):
            return "Error: Invalid tool call format."

        if len(tool_calls) > 3:
            return "Error: Maximum of three tool calls allowed per question."

        tool_results = []

        # Execute selected tools
        for call in tool_calls:

            tool_name = call.get("tool")
            tool_input = call.get("input", "")

            if tool_name not in AVAILABLE_TOOLS:
                tool_results.append(
                    f"Tool error: Unknown tool '{tool_name}'."
                )
                continue

            print(f"\n[Agent selected tool: {tool_name}]")
            print("[Executing tool...]")

            result = AVAILABLE_TOOLS[tool_name](tool_input)

            tool_results.append({
                "tool": tool_name,
                "input": tool_input,
                "result": result
            })

        # Generate final answer using actual tool results
        final_prompt = f"""
You are a helpful AI assistant.

User question:
{user_question}

Results from the tools:

{json.dumps(tool_results, indent=2)}

Instructions:
1. Combine relevant information from all tool results.
2. Answer every part of the user's question.
3. Do not invent information.
4. If a tool failed, clearly mention the failure.
5. Keep the answer clear and organized.
"""

        return ask_gemini(final_prompt)

    except json.JSONDecodeError:
        return "Error: Gemini returned an invalid JSON response."

    except Exception as error:
        return f"Agent error: {error}"
