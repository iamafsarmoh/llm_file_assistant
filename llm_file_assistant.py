"""
llm_file_assistant.py - Interactive file assistant using OpenAI function calling.
Allows natural language queries to read, list, search, and write files.
"""

import os
import json
from typing import Dict, Any, List
import openai
from dotenv import load_dotenv

# Import the file system tools
from fs_tools import read_file, list_files, write_file, search_in_file

# Load environment variables (OPENAI_API_KEY)
load_dotenv()
openai.api_key = os.getenv("OPENAI_API_KEY")

# -------------------------------------------------------------------
# Tool definitions for OpenAI function calling
# -------------------------------------------------------------------

TOOLS = [
    {
        "type": "function",
        "function": {
            "name": "read_file",
            "description": "Read the full content of a file. Supports TXT, PDF, DOCX.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Path to the file"}
                },
                "required": ["filepath"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "list_files",
            "description": "List all files in a directory, optionally filtered by extension.",
            "parameters": {
                "type": "object",
                "properties": {
                    "directory": {"type": "string", "description": "Directory path"},
                    "extension": {"type": "string", "description": "Optional file extension filter (e.g., '.pdf', '.txt')"}
                },
                "required": ["directory"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "write_file",
            "description": "Write text content to a file. Creates directories if needed.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "Destination file path"},
                    "content": {"type": "string", "description": "Text content to write"}
                },
                "required": ["filepath", "content"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "search_in_file",
            "description": "Search for a keyword in a file (case-insensitive). Returns matching lines with context.",
            "parameters": {
                "type": "object",
                "properties": {
                    "filepath": {"type": "string", "description": "File to search"},
                    "keyword": {"type": "string", "description": "Keyword to search for"}
                },
                "required": ["filepath", "keyword"]
            }
        }
    }
]

# Map tool names to actual functions
FUNCTION_MAP = {
    "read_file": read_file,
    "list_files": list_files,
    "write_file": write_file,
    "search_in_file": search_in_file
}


def execute_tool_call(tool_call) -> Dict[str, Any]:
    """Execute a tool call and return the result."""
    func_name = tool_call.function.name
    func_args = json.loads(tool_call.function.arguments)
    
    if func_name in FUNCTION_MAP:
        result = FUNCTION_MAP[func_name](**func_args)
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": json.dumps(result, indent=2)
        }
    else:
        return {
            "role": "tool",
            "tool_call_id": tool_call.id,
            "content": f"Error: Unknown function {func_name}"
        }


def chat_with_assistant():
    """Interactive loop for the file assistant."""
    print("=" * 60)
    print("📁 LLM File Assistant - Type your queries (or 'quit' to exit)")
    print("Examples:")
    print("  - List all PDF files in the resumes folder")
    print("  - Read resume_john_doe.pdf")
    print("  - Search for 'Python' in all resume files")
    print("  - Create a summary file for resume_jane_doe.txt")
    print("=" * 60)
    
    messages = [
        {"role": "system", "content": "You are a helpful file assistant. Use the provided tools to read, list, search, and write files. When asked to create summaries, read the file first, then write the summary to a new file. Always provide clear responses about what you did."}
    ]
    
    while True:
        user_input = input("\n🧑 You: ").strip()
        if user_input.lower() in ["quit", "exit", "q"]:
            print("Goodbye!")
            break
        
        if not user_input:
            continue
        
        messages.append({"role": "user", "content": user_input})
        
        # Call OpenAI with tools
        try:
            response = openai.chat.completions.create(
                model="gpt-4o-mini",  # or "gpt-4-turbo"
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )
        except Exception as e:
            print(f"❌ API Error: {e}")
            continue
        
        assistant_message = response.choices[0].message
        messages.append(assistant_message.model_dump())
        
        # Handle tool calls if any
        while assistant_message.tool_calls:
            # Execute each tool call
            tool_results = []
            for tool_call in assistant_message.tool_calls:
                result_msg = execute_tool_call(tool_call)
                tool_results.append(result_msg)
                messages.append(result_msg)
            
            # Get follow-up response from LLM after tool results
            response = openai.chat.completions.create(
                model="gpt-4o-mini",
                messages=messages,
                tools=TOOLS,
                tool_choice="auto"
            )
            assistant_message = response.choices[0].message
            messages.append(assistant_message.model_dump())
        
        # Print final assistant response
        if assistant_message.content:
            print(f"\n🤖 Assistant: {assistant_message.content}")


if __name__ == "__main__":
    chat_with_assistant()