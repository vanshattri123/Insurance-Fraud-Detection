# Insurance Fraud Detection Using Machine Learning

A modern, responsive webpage connected to a reliable Python Flask ML Backend for real-time insurance fraud detection.

## Project Structure

```
Insurance-Fraud-Detection/
├── index.html               # Main frontend interface
├── style.css                # Custom CSS variables and styling
├── script.js                # Frontend logic for animations and API calls
├── app.py                   # Flask Machine Learning API backend
├── generate_data.py         # Script to create a synthetic dataset
├── requirements.txt         # Python backend dependencies
└── README.md                # Project documentation
```

## Setup & Execution

### 1. Install Dependencies
Make sure you have Python installed. To install the required libraries, run:
```bash
pip install -r requirements.txt
```

### 2. Generate Dataset (Optional but recommended)
You can directly generate the synthetic insurance claims data by running:
```bash
python generate_data.py
```
*Note: This generates `insurance_claims.csv`. The backend `app.py` is configured to run this automatically if the file does not exist.*

### 3. Run the ML Backend
Start the Machine Learning API server by executing:
```bash
python app.py
```
*Note: On the first run, the server will read `insurance_claims.csv`, engineer features, resolve class imbalances using SMOTE, and iterate logic to train a Random Forest model as the core detection engine. It saves `model.pkl` and `model_stats.pkl` to skip re-training on future startups.*
The server will bind to `localhost:5000` exposing `/model-stats` and `/predict`.

### 4. Launch the Web App
Open `index.html` in your web browser. 

The application will dynamically connect to the Flask server, pull in live accuracy statistics for the Random Forest model, and allow users to run sample claims through the live AI Analysis tool in the interactive dashboard!
