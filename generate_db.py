import sqlite3
import random

def generate_database():
    conn = sqlite3.connect("financial_records.db")
    cursor = conn.cursor()
    
    # Drop existing table if any and create standard table
    cursor.execute("DROP TABLE IF EXISTS credit_risk")
    cursor.execute("""
        CREATE TABLE credit_risk (
            user_id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            credit_score INTEGER NOT NULL,
            loan_amount REAL NOT NULL,
            default_status INTEGER NOT NULL, -- 0 for active/paid, 1 for defaulted
            income REAL NOT NULL
        )
    """)
    
    # Lists of known names from redact_pii.py to ensure fallback redaction works perfectly
    first_names = [
        "Alice", "Bob", "Charlie", "Diana", "Evan", "Fiona", "George", "Hannah", "Ian",
        "Julia", "Kevin", "Luna", "Michael", "Nora", "Oliver"
    ]
    last_names = [
        "Johnson", "Smith", "Davis", "Prince", "Wright", "Gallagher", "Stark", "Abbott",
        "Malcolm", "Roberts", "Bacon", "Lovegood", "Scott", "Jones", "Twist"
    ]
    
    # Seed random number generator for reproducibility
    random.seed(42)
    
    dummy_data = []
    # Generate 80 records
    for i in range(80):
        user_id = 1001 + i
        name = f"{random.choice(first_names)} {random.choice(last_names)}"
        
        # Credit Score between 450 and 850
        credit_score = random.randint(450, 850)
        
        # Income between $25,000 and $180,000
        income = round(random.uniform(25000, 180000), -2)
        
        # Loan Amount between $5,000 and $75,000 (constrained by income for realistic LTI)
        max_loan = min(75000, income * 0.6)
        loan_amount = round(random.uniform(5000, max_loan), -2)
        
        # Default status correlated with credit score
        if credit_score < 580:
            default_status = 1 if random.random() < 0.65 else 0
        elif credit_score < 670:
            default_status = 1 if random.random() < 0.30 else 0
        else:
            default_status = 1 if random.random() < 0.05 else 0
            
        dummy_data.append((user_id, name, credit_score, loan_amount, default_status, income))
        
    cursor.executemany("""
        INSERT INTO credit_risk (user_id, name, credit_score, loan_amount, default_status, income)
        VALUES (?, ?, ?, ?, ?, ?)
    """, dummy_data)
    
    conn.commit()
    
    # Verify count
    cursor.execute("SELECT COUNT(*) FROM credit_risk")
    count = cursor.fetchone()[0]
    print(f"Database created and seeded successfully. Row count in 'credit_risk': {count}")
    
    conn.close()

if __name__ == "__main__":
    generate_database()
