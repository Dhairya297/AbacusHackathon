CREATE TABLE IF NOT EXISTS claims (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    patient_id TEXT,
    age INTEGER,
    gender TEXT,
    provider_name TEXT,
    speciality TEXT,
    disease TEXT,
    claim_id TEXT UNIQUE,
    claim_date TEXT,
    claim_amount REAL,
    claim_status TEXT,
    denial_reason TEXT
);
