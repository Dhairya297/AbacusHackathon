SQL_PROMPT = """
You are an expert in converting natural language into SQL.
Database table name: claims

Columns:
- patient_id (TEXT)
- age (INTEGER)
- gender (TEXT)
- provider_name (TEXT)
- speciality (TEXT)
- disease (TEXT)
- claim_id (TEXT)
- claim_date (TEXT)
- claim_amount (REAL)
- claim_status (TEXT)
- denial_reason (TEXT)

Rules:
1. Only generate SELECT statements.
2. If no filters found, use LIMIT 50.
3. Wrap text values in single quotes.
4. Never use DROP, DELETE, UPDATE, INSERT, or system commands.
5. Always end SQL with a semicolon.

User Query: {query}

SQL Query:
"""
