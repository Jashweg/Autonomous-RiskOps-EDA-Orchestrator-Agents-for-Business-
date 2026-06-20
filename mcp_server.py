import sqlite3
import re
from mcp.server.fastmcp import FastMCP

# Initialize FastMCP server
mcp = FastMCP("sqlite-mcp-server")

def validate_query(query: str) -> bool:
    """Parses and validates the query. Only SELECT queries are allowed."""
    # 1. Clean comments
    # Remove single line comments starting with --
    query_clean = re.sub(r'--.*$', '', query, flags=re.MULTILINE)
    # Remove multi-line comments /* ... */
    query_clean = re.sub(r'/\*.*?\*/', '', query_clean, flags=re.DOTALL)
    query_clean = query_clean.strip()
    
    # 2. Must start with SELECT or WITH (case-insensitive)
    if not re.match(r'^\s*(select|with)\b', query_clean, re.IGNORECASE):
        return False
        
    # 3. Explicitly reject destructive or modifying commands
    forbidden_keywords = r'\b(drop|update|insert|alter|delete|create|replace|truncate|merge)\b'
    if re.search(forbidden_keywords, query_clean, re.IGNORECASE):
        return False
        
    return True

@mcp.tool()
def execute_sql(query: str) -> str:
    """Executes a SELECT SQL query on the credit risk database and returns JSON results.
    Only read-only SELECT commands are permitted for security reasons.
    """
    if not validate_query(query):
        return "ERROR: Query validation failed. Only read-only SELECT or WITH statements are allowed. Modifying keywords like INSERT, UPDATE, DELETE, DROP, ALTER, CREATE are strictly prohibited."
        
    try:
        conn = sqlite3.connect("financial_records.db")
        cursor = conn.cursor()
        cursor.execute(query)
        
        # Fetch results
        columns = [col[0] for col in cursor.description]
        rows = cursor.fetchall()
        conn.close()
        
        # Convert to dictionary format for structured output
        results = [dict(zip(columns, row)) for row in rows]
        
        import json
        return json.dumps(results, indent=2)
        
    except Exception as e:
        return f"ERROR: Execution failed: {str(e)}"

if __name__ == "__main__":
    mcp.run(transport="stdio")
