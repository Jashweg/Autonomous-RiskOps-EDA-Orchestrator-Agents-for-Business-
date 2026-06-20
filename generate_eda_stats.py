import json

def generate_eda_stats(records_json: str) -> str:
    """Calculates summary exploratory data analysis (EDA) statistics on a JSON list of credit risk records.
    Computes count, average credit score, credit score variance, average loan amount, average income, and default rate.
    """
    try:
        if isinstance(records_json, str):
            # Strip potential markdown code blocks
            cleaned = records_json.strip()
            if cleaned.startswith("```"):
                lines = cleaned.split("\n")
                if len(lines) > 2:
                    # Remove first and last lines (```json and ```)
                    cleaned = "\n".join(lines[1:-1]).strip()
            records = json.loads(cleaned)
        else:
            records = records_json
            
        if not isinstance(records, list) or len(records) == 0:
            return "ERROR: No records or invalid data format provided for EDA."
            
        scores = []
        loans = []
        incomes = []
        defaults = []
        
        for r in records:
            score = r.get("credit_score")
            loan = r.get("loan_amount")
            income = r.get("income")
            default = r.get("default_status")
            
            if score is not None:
                scores.append(float(score))
            if loan is not None:
                loans.append(float(loan))
            if income is not None:
                incomes.append(float(income))
            if default is not None:
                defaults.append(float(default))
                
        count = len(records)
        
        # Means
        avg_score = sum(scores) / len(scores) if scores else 0.0
        avg_loan = sum(loans) / len(loans) if loans else 0.0
        avg_income = sum(incomes) / len(incomes) if incomes else 0.0
        default_rate = sum(defaults) / len(defaults) if defaults else 0.0
        
        # Variance of credit score (sample variance: division by n-1)
        if len(scores) > 1:
            var_score = sum((x - avg_score) ** 2 for x in scores) / (len(scores) - 1)
        else:
            var_score = 0.0
            
        metrics = {
            "record_count": count,
            "average_credit_score": round(avg_score, 2),
            "credit_score_variance": round(var_score, 2),
            "average_loan_amount": round(avg_loan, 2),
            "average_income": round(avg_income, 2),
            "default_rate": round(default_rate, 4),
            "default_percentage": f"{round(default_rate * 100, 2)}%"
        }
        
        return json.dumps(metrics, indent=2)
        
    except Exception as e:
        return f"ERROR: Failed to generate EDA stats: {str(e)}"
