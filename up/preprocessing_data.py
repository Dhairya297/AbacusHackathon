import pandas as pd

INPUT_FILE = "insurance_claims_dataset.csv"
OUTPUT_FILE = "insurance_claims_dataset_cleaned.csv"

df = pd.read_csv(INPUT_FILE)

# Handle missing values
df['denial_reason'] = df['denial_reason'].fillna("Approved")
df['age'] = df['age'].fillna(df['age'].median())
df['gender'] = df['gender'].fillna("Unknown")

# Remove duplicates
df = df.drop_duplicates()
key_cols = ['patient_id','claim_date','claim_amount','provider_name']
df = df.drop_duplicates(subset=key_cols, keep='first')

# Clean string columns
string_cols = ['patient_id','gender','provider_name','speciality','disease','claim_status','denial_reason']
for col in string_cols:
    df[col] = df[col].astype(str).str.strip()

# Convert date
df['claim_date'] = pd.to_datetime(df['claim_date'])

# Ensure claim_status has proper strings
df['claim_status'] = df['claim_status'].apply(lambda x: "Approved" if x.lower() == "approved" else "Denied")

# Create payload in claim_text
def create_payload(row):
    payload = []
    for col in df.columns:
        payload.append(f"{col}:{row[col]}")
    return " | ".join(payload)

df['claim_text'] = df.apply(create_payload, axis=1)

df.to_csv(OUTPUT_FILE, index=False)
print(f"Cleaned dataset with payload saved → {OUTPUT_FILE}")
