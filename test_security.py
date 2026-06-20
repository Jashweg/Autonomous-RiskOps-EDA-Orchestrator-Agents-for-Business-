import sys
import os

# Ensure parent directory is in sys.path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from mcp_server import validate_query
from skills.redact_pii import redact_pii_text
from skills.generate_eda_stats import generate_eda_stats

def test_mcp_validation():
    # Test valid read-only queries
    assert validate_query("SELECT * FROM credit_risk") == True
    assert validate_query("  with cte as (select * from credit_risk) select * from cte") == True
    assert validate_query("SELECT user_id, credit_score FROM credit_risk WHERE income > 50000") == True
    assert validate_query("-- this is a comment\nSELECT * FROM credit_risk") == True
    assert validate_query("/* comment */ SELECT * FROM credit_risk") == True
    
    # Test invalid mutative queries
    assert validate_query("DROP TABLE credit_risk") == False
    assert validate_query("UPDATE credit_risk SET default_status = 1") == False
    assert validate_query("INSERT INTO credit_risk VALUES (1, 'Alice', 700, 100, 0, 50)") == False
    assert validate_query("ALTER TABLE credit_risk ADD COLUMN age INTEGER") == False
    assert validate_query("DELETE FROM credit_risk WHERE user_id = 1") == False
    assert validate_query("CREATE TABLE new_table (id INT)") == False
    assert validate_query("SELECT * FROM credit_risk; DROP TABLE credit_risk;") == False  # Semicolon injection
    print("MCP SQL Validation Tests: PASSED")

def test_pii_redaction():
    raw_report = "Client Alice Johnson (user_id: 1001) has a credit score of 720. Client Bob Smith (user_id: 1002) has defaulted."
    redacted = redact_pii_text(raw_report)
    
    assert "Alice Johnson" not in redacted
    assert "Bob Smith" not in redacted
    assert "1001" not in redacted
    assert "1002" not in redacted
    assert "[REDACTED]" in redacted
    print("PII Redaction Tests: PASSED")

def test_eda_stats():
    raw_data = [
        {"user_id": 1001, "name": "Alice", "credit_score": 700, "loan_amount": 10000, "default_status": 0, "income": 50000},
        {"user_id": 1002, "name": "Bob", "credit_score": 600, "loan_amount": 20000, "default_status": 1, "income": 40000}
    ]
    
    import json
    results = json.loads(generate_eda_stats(raw_data))
    
    assert results["record_count"] == 2
    assert results["average_credit_score"] == 650.0
    # Variance check: ((700-650)^2 + (600-650)^2)/(2-1) = (2500 + 2500)/1 = 5000.0
    assert results["credit_score_variance"] == 5000.0
    assert results["average_loan_amount"] == 15000.0
    assert results["average_income"] == 45000.0
    assert results["default_rate"] == 0.5
    print("EDA Stats Calculation Tests: PASSED")

if __name__ == "__main__":
    test_mcp_validation()
    test_pii_redaction()
    test_eda_stats()
    print("All unit tests passed successfully!")
