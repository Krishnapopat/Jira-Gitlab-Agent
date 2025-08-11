# human_server.py
import asyncio
from fastmcp import FastMCP
from typing import Dict, Any

mcp = FastMCP("human-mcp")

@mcp.tool()
async def ask_for_manual_approval(
    mr_iid: int, 
    title: str, 
    author: str, 
    url: str, 
    diff: str
) -> Dict[str, Any]:
    """Asks a human user for manual approval to merge a request."""
    try:
        print(f"\n{'='*60}")
        print(f"MERGE REQUEST APPROVAL REQUIRED")
        print(f"{'='*60}")
        print(f"MR #{mr_iid}: {title}")
        print(f"Author: {author}")
        print(f"URL: {url}")
        print(f"\n--- DIFF START ---")
        print(diff[:2000] + "..." if len(diff) > 2000 else diff)  # Limit diff length
        print(f"--- DIFF END ---\n")
        
        # Use asyncio to handle input in async context
        loop = asyncio.get_event_loop()
        
        while True:
            response = await loop.run_in_executor(
                None, 
                input, 
                "Do you approve this merge request? (y/n): "
            )
            response = response.strip().lower()
            
            if response in ['y', 'yes']:
                return {
                    "status": "success", 
                    "approved": True, 
                    "message": f"MR #{mr_iid} approved by human"
                }
            elif response in ['n', 'no']:
                return {
                    "status": "success", 
                    "approved": False, 
                    "message": f"MR #{mr_iid} rejected by human"
                }
            else:
                print("Invalid input. Please enter 'y' for yes or 'n' for no.")
                
    except Exception as e:
        return {
            "status": "error", 
            "approved": False, 
            "message": f"Error during human approval: {str(e)}"
        }

@mcp.tool()
async def ask_simple_question(question: str) -> Dict[str, Any]:
    """Asks a simple question to the human user and returns their response."""
    try:
        print(f"\n{'='*60}")
        print(f"HUMAN INPUT REQUIRED")
        print(f"{'='*60}")
        print(f"Question: {question}")
        
        loop = asyncio.get_event_loop()
        response = await loop.run_in_executor(
            None, 
            input, 
            "Your response: "
        )
        
        return {
            "status": "success", 
            "response": response.strip(),
            "message": "Human response received"
        }
        
    except Exception as e:
        return {
            "status": "error", 
            "response": "", 
            "message": f"Error getting human input: {str(e)}"
        }

@mcp.tool()
async def confirm_action(action_description: str) -> Dict[str, Any]:
    """Asks the human to confirm an action before proceeding."""
    try:
        print(f"\n{'='*60}")
        print(f"ACTION CONFIRMATION REQUIRED")
        print(f"{'='*60}")
        print(f"About to perform: {action_description}")
        
        loop = asyncio.get_event_loop()
        
        while True:
            response = await loop.run_in_executor(
                None, 
                input, 
                "Do you want to proceed? (y/n): "
            )
            response = response.strip().lower()
            
            if response in ['y', 'yes']:
                return {
                    "status": "success", 
                    "confirmed": True, 
                    "message": "Action confirmed by human"
                }
            elif response in ['n', 'no']:
                return {
                    "status": "success", 
                    "confirmed": False, 
                    "message": "Action cancelled by human"
                }
            else:
                print("Invalid input. Please enter 'y' for yes or 'n' for no.")
                
    except Exception as e:
        return {
            "status": "error", 
            "confirmed": False, 
            "message": f"Error during confirmation: {str(e)}"
        }

@mcp.tool()
async def notify_human(message: str, level: str = "info") -> Dict[str, Any]:
    """Sends a notification message to the human user."""
    try:
        level_symbols = {
            "info": "ℹ️ ",
            "warning": "⚠️ ",
            "error": "❌ ",
            "success": "✅ "
        }
        
        symbol = level_symbols.get(level.lower(), "📢 ")
        
        print(f"\n{symbol} {level.upper()}: {message}")
        
        return {
            "status": "success", 
            "message": f"Notification sent to human: {message}"
        }
        
    except Exception as e:
        return {
            "status": "error", 
            "message": f"Error sending notification: {str(e)}"
        }

if __name__ == "__main__":
    print("[MCP SERVER] Starting Human Interaction MCP Server...", flush=True)
    mcp.run()