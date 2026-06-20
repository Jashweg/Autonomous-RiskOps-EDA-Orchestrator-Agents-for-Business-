import asyncio
import os
import sys
from dotenv import load_dotenv

# Ensure parent directory is in sys.path so skills can be imported
base_dir = os.path.dirname(os.path.abspath(__file__))
if base_dir not in sys.path:
    sys.path.insert(0, base_dir)

# Load environment variables from workspace root or agent dir
load_dotenv(os.path.join(base_dir, ".env"))
load_dotenv(os.path.join(base_dir, "credit_risk_workflow", ".env"))

from google.adk.cli.cli import run_once_cli

async def run_test_query(query: str):
    print("=" * 80)
    print(f"Executing Query: '{query}'")
    print("=" * 80)
    
    exit_code = await run_once_cli(
        agent_parent_dir=base_dir,
        agent_folder_name="credit_risk_workflow",
        query=query,
        in_memory=True  # Use in-memory storage to prevent local SQLite file pollution
    )
    
    print("\n" + "=" * 80)
    print(f"Execution finished with code: {exit_code}")
    print("=" * 80)
    return exit_code

if __name__ == "__main__":
    # Check if Google API Key is set
    api_key = os.getenv("GOOGLE_API_KEY")
    if not api_key or api_key.startswith("AIzaSyDummyKey"):
        print("WARNING: GOOGLE_API_KEY environment variable is not set or is a placeholder.")
        print("Please export a valid GOOGLE_API_KEY before running the workflow.")
        print("Example: export GOOGLE_API_KEY=AIzaSy...")
        print("Continuing execution...")
        
    query = "List all default clients with low credit score, run EDA stats, and suggest a risk mitigation strategy."
    asyncio.run(run_test_query(query))
