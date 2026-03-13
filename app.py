import os
import pandas as pd
import numpy as np
from flask import Flask, request, jsonify
from flask_cors import CORS
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from xgboost import XGBClassifier
from sklearn.metrics import accuracy_score, precision_score, recall_score, f1_score
from imblearn.over_sampling import SMOTE
import joblib

app = Flask(__name__)
CORS(app)

MODEL_PATH = 'model.pkl'
STATS_PATH = 'model_stats.pkl'

def load_or_train_model():
    if os.path.exists(MODEL_PATH) and os.path.exists(STATS_PATH):
        model = joblib.load(MODEL_PATH)
        stats = joblib.load(STATS_PATH)
        return model, stats

    print("Training models...")
    if not os.path.exists('insurance_claims.csv'):
        # Fallback if csv does not exist
        print("Data file not found. Generating data...")
        from generate_data import generate_insurance_data
        generate_insurance_data()
        
    df = pd.read_csv('insurance_claims.csv')
    
    # Feature Engineering / Preprocessing
    df = pd.get_dummies(df, columns=['claim_type'], drop_first=False)
    
    expected_cols = [
        'claim_amount', 'policy_age_years', 'past_claims_count', 'police_report_filed', 
        'claim_frequency', 'time_since_last_claim', 'claim_type_Auto', 'claim_type_Health', 'claim_type_Property'
    ]
    for col in expected_cols:
        if col not in df.columns:
            df[col] = 0
            
    X = df[expected_cols]
    y = df['is_fraud']
    
    # Train-test split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Handle Imbalance
    smote = SMOTE(random_state=42)
    X_train_resampled, y_train_resampled = smote.fit_resample(X_train, y_train)
    
    # Train Models
    rf_model = RandomForestClassifier(n_estimators=100, random_state=42)
    rf_model.fit(X_train_resampled, y_train_resampled)
    
    lr_model = LogisticRegression(max_iter=1000, random_state=42)
    lr_model.fit(X_train_resampled, y_train_resampled)
    
    xgb_model = XGBClassifier(use_label_encoder=False, eval_metric='logloss', random_state=42)
    xgb_model.fit(X_train_resampled, y_train_resampled)
    
    best_model = rf_model # Default to RF as specified
    stats = {}
    
    # Compute stats for Random Forest
    y_pred = rf_model.predict(X_test)
    stats['accuracy'] = float(accuracy_score(y_test, y_pred))
    stats['precision'] = float(precision_score(y_test, y_pred))
    stats['recall'] = float(recall_score(y_test, y_pred))
    stats['f1_score'] = float(f1_score(y_test, y_pred))
    
    joblib.dump(best_model, MODEL_PATH)
    joblib.dump(stats, STATS_PATH)
    
    print("Training complete!")
    return best_model, stats


@app.route('/model-stats', methods=['GET'])
def get_stats():
    _, stats = load_or_train_model()
    return jsonify(stats)

@app.route('/predict', methods=['POST'])
def predict():
    data = request.json
    
    claim_amount = float(data.get('claim_amount', 0))
    policy_age_years = float(data.get('policy_age_years', 0))
    past_claims_count = int(data.get('past_claims_count', 0))
    police_report_filed = 1 if str(data.get('police_report_filed', 'No')).lower() == 'yes' else 0
    claim_type = data.get('claim_type', 'Auto')
    claim_frequency = float(data.get('claim_frequency', 0))
    time_since_last_claim = float(data.get('time_since_last_claim', 0))
    
    expected_cols = [
        'claim_amount', 'policy_age_years', 'past_claims_count', 'police_report_filed', 
        'claim_frequency', 'time_since_last_claim', 'claim_type_Auto', 'claim_type_Health', 'claim_type_Property'
    ]
    
    input_dict = {
        'claim_amount': claim_amount,
        'policy_age_years': policy_age_years,
        'past_claims_count': past_claims_count,
        'police_report_filed': police_report_filed,
        'claim_frequency': claim_frequency,
        'time_since_last_claim': time_since_last_claim,
        'claim_type_Auto': 1 if 'Auto' in claim_type else 0,
        'claim_type_Health': 1 if 'Medical' in claim_type or 'Health' in claim_type else 0,
        'claim_type_Property': 1 if 'Property' in claim_type else 0,
    }
    
    df_input = pd.DataFrame([input_dict])[expected_cols]
    
    model, _ = load_or_train_model()
    
    prob = model.predict_proba(df_input)[0][1]
    prediction = "Fraudulent Claim" if prob >= 0.50 else "Genuine Claim"
    
    factors = []
    if prob >= 0.50:
        if claim_amount > 10000:
            factors.append({'text': 'Abnormally high claim amount', 'positive': False})
        if past_claims_count > 1:
            factors.append({'text': 'Multiple previous claims detected', 'positive': False})
        if policy_age_years < 1:
            factors.append({'text': 'New policy (under 1 year)', 'positive': False})
        if police_report_filed == 0 and 'Medical' not in claim_type:
            factors.append({'text': 'Missing official police report', 'positive': False})
        if len(factors) == 0:
            factors.append({'text': 'Machine learning model detected anomalous patterns in claim history', 'positive': False})
    else:
        if claim_amount <= 10000:
            factors.append({'text': 'Claim amount within expected range', 'positive': True})
        if past_claims_count == 0:
            factors.append({'text': 'Clean claim history', 'positive': True})
        if policy_age_years >= 2:
            factors.append({'text': 'Established policyholder', 'positive': True})
        if police_report_filed == 1:
            factors.append({'text': 'Official support documentation verified', 'positive': True})
        if len(factors) == 0:
            factors.append({'text': 'Standard claim profile matching genuine cases', 'positive': True})
    
    return jsonify({
        "prediction": prediction,
        "confidence": float(prob),
        "risk_score": int(prob * 100),
        "risk_factors": factors
    })

if __name__ == '__main__':
    load_or_train_model()
    app.run(debug=True, host='0.0.0.0', port=5000)
