"""
LLM-powered file system assistant (Part B).

The model gets descriptions of the four tools in fs_tools.py. When it wants to
use one it replies with a function call; we run the function, send the result
back, and repeat until the model gives a plain-text answer.
"""

import json
import os
import sys
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

import fs_tools

load_dotenv()

MODEL = os.environ.get("GEMINI_MODEL", "gemini-3.5-flash-lite")
MAX_STEPS = 15            # safety cap on tool-call rounds per question
MAX_RESULT_CHARS = 30000  # keep huge files from flooding the context
ROOT = Path.cwd().resolve()  # tools may only touch files under this folder

SYSTEM_PROMPT = (
    "You are a file assistant for managing resume files. Use the tools to read, "
    "list, search and write files; never guess at file contents. Resumes live in "
    "the 'resumes' folder unless the user says otherwise. For 'find resumes "
    "mentioning X' requests, list the files, then search each one. Save generated "
    "summaries in the 'summaries' folder as .txt files. After using tools, give a "
    "short, clear answer that names the files involved."
)

TOOLS = [
    {
        "name": "read_file",
        "description": "Read a resume file (.pdf, .txt or .docx) and return its text content and metadata.",
        "input_schema": {
            "type": "object",
            "properties": {"filepath": {"type": "string", "description": "Path to the file, e.g. resumes/john_doe.pdf"}},
            "required": ["filepath"],
        },
    },
    {
        "name": "list_files",
        "description": "List files in a directory with name, size and modified date. Optionally filter by extension.",
        "input_schema": {
            "type": "object",
            "properties": {
                "directory": {"type": "string", "description": "Directory path, e.g. resumes"},
                "extension": {"type": "string", "description": "Optional extension filter such as .pdf or txt"},
            },
            "required": ["directory"],
        },
    },
    {
        "name": "write_file",
        "description": "Write text content to a file. Creates parent directories if they don't exist. Overwrites existing files.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Where to save, e.g. summaries/john_doe_summary.txt"},
                "content": {"type": "string", "description": "Text to write"},
            },
            "required": ["filepath", "content"],
        },
    },
    {
        "name": "search_in_file",
        "description": "Case-insensitive keyword search inside a file. Returns each match with surrounding text.",
        "input_schema": {
            "type": "object",
            "properties": {
                "filepath": {"type": "string", "description": "Path to the file to search"},
                "keyword": {"type": "string", "description": "Word or phrase to look for"},
            },
            "required": ["filepath", "keyword"],
        },
    },
]

FUNCTIONS = {
    "read_file": fs_tools.read_file,
    "list_files": fs_tools.list_files,
    "write_file": fs_tools.write_file,
    "search_in_file": fs_tools.search_in_file,
}

PATH_ARGS = ("filepath", "directory")


def _inside_root(value):
    try:
        return Path(value).resolve().is_relative_to(ROOT)
    except Exception:
        return False


def run_tool(name, args):
    """Run one tool call. Always returns something JSON-serialisable."""
    func = FUNCTIONS.get(name)
    if func is None:
        return {"success": False, "error": f"Unknown tool: {name}"}

    for key in PATH_ARGS:
        if key in args and not _inside_root(args[key]):
            return {"success": False, "error": f"Access denied: {args[key]} is outside {ROOT}"}

    try:
        return func(**args)
    except TypeError as e:  # model sent wrong/missing arguments
        return {"success": False, "error": f"Bad arguments for {name}: {e}"}


def describe_result(result):
    """One-line summary of a tool result for the terminal log."""
    if isinstance(result, list):
        if result and "error" in result[0]:
            return f"error: {result[0]['error']}"
        return f"{len(result)} file(s)"
    if not result.get("success"):
        return f"error: {result.get('error')}"
    if "matches" in result:
        return f"{result['total_matches']} match(es)"
    if "content" in result:
        return f"read {result['metadata']['word_count']} words"
    if "bytes_written" in result:
        return f"wrote {result['bytes_written']} bytes"
    return "ok"


def make_config():
    declarations = [
        types.FunctionDeclaration(
            name=t["name"],
            description=t["description"],
            parameters_json_schema=t["input_schema"],
        )
        for t in TOOLS
    ]
    return types.GenerateContentConfig(
        system_instruction=SYSTEM_PROMPT,
        tools=[types.Tool(function_declarations=declarations)],
        # we run the tools ourselves so every call can be printed
        automatic_function_calling=types.AutomaticFunctionCallingConfig(disable=True),
    )


def ask(client, contents, config):
    """Send the conversation to the model, running tool calls until it answers."""
    for _ in range(MAX_STEPS):
        response = client.models.generate_content(model=MODEL, contents=contents, config=config)
        # keep the model's reply as-is (Gemini 3 needs its hidden thought data sent back)
        contents.append(response.candidates[0].content)

        calls = response.function_calls
        if not calls:
            return response.text or ""

        result_parts = []
        for call in calls:
            args = dict(call.args or {})
            print(f"  [Tool called: {call.name}] {json.dumps(args)}")
            result = run_tool(call.name, args)
            print(f"  [Result: {describe_result(result)}]")
            payload = json.dumps(result)[:MAX_RESULT_CHARS]
            result_parts.append(
                types.Part.from_function_response(name=call.name, response={"result": payload})
            )
        contents.append(types.Content(role="user", parts=result_parts))

    return "Stopped: too many tool calls for one question. Try a narrower request."


def main():
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        sys.exit("GEMINI_API_KEY is not set. Put it in a .env file or export it first.")

    client = genai.Client(api_key=api_key)
    config = make_config()
    contents = []  # kept between questions so follow-ups work
    print(f"File assistant ready (model: {MODEL}). Type 'quit' to exit.\n")

    while True:
        try:
            query = input("You: ").strip()
        except (EOFError, KeyboardInterrupt):
            break
        if query.lower() in {"quit", "exit"}:
            break
        if not query:
            continue

        history_size = len(contents)
        contents.append(types.Content(role="user", parts=[types.Part(text=query)]))
        try:
            answer = ask(client, contents, config)
        except errors.APIError as e:
            print(f"API error: {e}\n")
            del contents[history_size:]  # drop the failed turn so history stays valid
            continue
        print(f"\nAssistant: {answer}\n")


if __name__ == "__main__":
    main()