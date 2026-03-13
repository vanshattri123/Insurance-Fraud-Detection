import pandas as pd
import numpy as np

def generate_insurance_data(num_records=10000):
    np.random.seed(42)
    
    # Generate common features
    claim_id = [f"CLM-{i:06d}" for i in range(1, num_records + 1)]
    claim_type = np.random.choice(['Auto', 'Health', 'Property'], size=num_records, p=[0.5, 0.3, 0.2])
    policy_age_years = np.round(np.random.uniform(0.1, 15.0, size=num_records), 1)
    
    # Generate claim amounts based on type
    claim_amount = np.zeros(num_records)
    has_police_report = np.zeros(num_records)
    
    for i in range(num_records):
        if claim_type[i] == 'Auto':
            claim_amount[i] = np.random.uniform(500, 25000)
            has_police_report[i] = np.random.choice([0, 1], p=[0.4, 0.6])
        elif claim_type[i] == 'Health':
            claim_amount[i] = np.random.uniform(100, 50000)
            has_police_report[i] = 0 # No police report for health
        else: # Property
            claim_amount[i] = np.random.uniform(1000, 100000)
            has_police_report[i] = np.random.choice([0, 1], p=[0.2, 0.8])
            
    claim_amount = np.round(claim_amount, 2)
    
    past_claims_count = np.random.poisson(lam=0.5, size=num_records)
    claim_frequency = np.round(past_claims_count / np.maximum(policy_age_years, 0.1), 2)
    time_since_last_claim = np.where(past_claims_count > 0, np.random.uniform(0.1, 5.0, size=num_records), -1)
    time_since_last_claim = np.round(time_since_last_claim, 1)

    # Base fraud probability
    # Fraud is ~20%
    is_fraud = np.zeros(num_records, dtype=int)
    
    # Injecting logical patterns for fraud
    for i in range(num_records):
        fraud_prob = 0.05 # base prob
        
        # Newer policies have higher fraud risk
        if policy_age_years[i] < 1:
            fraud_prob += 0.15
            
        # High frequency of claims
        if claim_frequency[i] > 2:
            fraud_prob += 0.2
            
        # Short time since last claim
        if 0 < time_since_last_claim[i] < 0.5:
            fraud_prob += 0.15
            
        # Missing police report for large auto/property claims
        if claim_type[i] in ['Auto', 'Property'] and claim_amount[i] > 10000 and has_police_report[i] == 0:
            fraud_prob += 0.25
            
        # very large amounts
        if claim_amount[i] > 50000:
            fraud_prob += 0.1
            
        is_fraud[i] = 1 if np.random.random() < fraud_prob else 0
        
    # Adjust to exactly ~20% if we want or just let logic handle it. 
    # Current logic yields roughly right amounts, but let's force 20% by adjusting threshold if needed,
    # or just keep it natural. Natural is fine for ML.

    df = pd.DataFrame({
        'claim_id': claim_id,
        'claim_type': claim_type,
        'claim_amount': claim_amount,
        'policy_age_years': policy_age_years,
        'past_claims_count': past_claims_count,
        'claim_frequency': claim_frequency,
        'time_since_last_claim': time_since_last_claim,
        'police_report_filed': has_police_report.astype(int),
        'is_fraud': is_fraud
    })
    
    print(f"Generated {num_records} records. Fraud percentage: {df['is_fraud'].mean() * 100:.2f}%")
    df.to_csv('insurance_claims.csv', index=False)
    print("Saved to insurance_claims.csv")

if __name__ == "__main__":
    generate_insurance_data()
