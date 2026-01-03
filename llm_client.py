from openai import OpenAI
import os
from dotenv import load_dotenv

load_dotenv()

class LLMClient:
    def __init__(self, api_key=None, base_url=None, model=None):
        load_dotenv()
        self.api_key = api_key or os.getenv("OPENAI_API_KEY")
        self.base_url = base_url or os.getenv("OPENAI_BASE_URL", "https://api.openai.com/v1")
        self.model = model or os.getenv("OPENAI_MODEL", "gpt-4-turbo")
        
        if not self.api_key:
            raise Exception("API Key not found. Please configure it in Settings.")
            
        self.client = OpenAI(api_key=self.api_key, base_url=self.base_url)

    def get_tools(self):
        return [
            {
                "type": "function",
                "function": {
                    "name": "read_file",
                    "description": "Read the content of a local file",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "The path to the file"}
                        },
                        "required": ["path"]
                    }
                }
            },
            {
                "type": "function",
                "function": {
                    "name": "apply_fix",
                    "description": "Apply a fix to a local file. This will automatically create a backup.",
                    "parameters": {
                        "type": "object",
                        "properties": {
                            "path": {"type": "string", "description": "The path to the file"},
                            "content": {"type": "string", "description": "The new content of the file"}
                        },
                        "required": ["path", "content"]
                    }
                }
            }
        ]
        prompt = f"""
You are an expert Windows Debugging Engineer. 
Below is the output from `cdb.exe` (Windows Debugger) after running `!analyze -v` on a memory dump of a hung application.

Please:
1. Identify the root cause of the hang (e.g., Deadlock, Resource Exhaustion, Infinite Loop, Waiting on I/O).
2. Explain the call stack and which thread is blocking.
3. Provide a specific repair strategy.
4. If you have access to tools, you can use them to read local files or apply fixes.

CDB OUTPUT:
---
{cdb_output}
---
"""
        messages = [
            {"role": "system", "content": "You are a helpful assistant specializing in software debugging."},
            {"role": "user", "content": prompt}
        ]

        response = self.client.chat.completions.create(
            model=self.model,
            messages=messages,
            tools=tools
        )
        
        # For simplicity in this glue script, we return the message. 
        # In a full implementation, we would handle tool_calls here.
        return response.choices[0].message
