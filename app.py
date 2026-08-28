from flask import Flask, render_template, request, jsonify
import numpy as np
import pandas as pd
import joblib
import os
from datetime import datetime

app = Flask(__name__)

# Simulated ML model (replace with your actual model)
class WaterQualityModel:
    def __init__(self):
        # This would be your trained model
        self.is_trained = True
    
    def predict_quality(self, features):
        # Simulated prediction based on optical features
        wavelength_shift = features['wavelength_shift']
        intensity_drop = features['intensity_drop']
        bandwidth = features['bandwidth']
        
        # Simple rule-based simulation (replace with actual ML model)
        contamination_score = (
            abs(wavelength_shift) * 0.4 + 
            intensity_drop * 0.4 + 
            bandwidth * 0.2
        )
        
        if contamination_score < 0.3:
            quality = "Safe"
            confidence = max(0.85, 1 - contamination_score)
        elif contamination_score < 0.6:
            quality = "Moderate Risk"
            confidence = 0.7
        else:
            quality = "Unsafe"
            confidence = min(0.9, contamination_score)
        
        return {
            'quality': quality,
            'confidence': round(confidence, 2),
            'contamination_score': round(contamination_score, 2),
            'recommendation': self.get_recommendation(quality)
        }
    
    def get_recommendation(self, quality):
        recommendations = {
            "Safe": "Water is safe for consumption. Regular monitoring recommended.",
            "Moderate Risk": "Further testing advised. Limit consumption until verified.",
            "Unsafe": "Do not consume. Immediate treatment required."
        }
        return recommendations.get(quality, "No recommendation available.")

# Initialize model
model = WaterQualityModel()

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/predict', methods=['POST'])
def predict():
    try:
        # Get data from frontend
        data = request.get_json()
        
        # Extract optical features
        features = {
            'wavelength_shift': float(data.get('wavelength_shift', 0)),
            'intensity_drop': float(data.get('intensity_drop', 0)),
            'bandwidth': float(data.get('bandwidth', 0))
        }
        
        # Make prediction
        prediction = model.predict_quality(features)
        
        # Log the prediction
        log_prediction(features, prediction)
        
        return jsonify({
            'success': True,
            'prediction': prediction
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

@app.route('/simulate', methods=['POST'])
def simulate_data():
    """Generate simulated optical sensor data"""
    try:
        # Simulate different water quality scenarios
        scenarios = [
            {
                'name': 'Pure Water',
                'wavelength_shift': np.random.normal(0, 0.1),
                'intensity_drop': np.random.normal(0.05, 0.02),
                'bandwidth': np.random.normal(0.1, 0.05)
            },
            {
                'name': 'Low Contamination',
                'wavelength_shift': np.random.normal(0.3, 0.1),
                'intensity_drop': np.random.normal(0.2, 0.05),
                'bandwidth': np.random.normal(0.3, 0.1)
            },
            {
                'name': 'High Contamination',
                'wavelength_shift': np.random.normal(0.8, 0.2),
                'intensity_drop': np.random.normal(0.6, 0.1),
                'bandwidth': np.random.normal(0.7, 0.15)
            }
        ]
        
        return jsonify({
            'success': True,
            'scenarios': scenarios
        })
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 400

def log_prediction(features, prediction):
    """Log predictions to a CSV file"""
    log_entry = {
        'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        'wavelength_shift': features['wavelength_shift'],
        'intensity_drop': features['intensity_drop'],
        'bandwidth': features['bandwidth'],
        'quality': prediction['quality'],
        'confidence': prediction['confidence'],
        'contamination_score': prediction['contamination_score']
    }
    
    log_df = pd.DataFrame([log_entry])
    file_path = 'prediction_log.csv'
    
    if os.path.exists(file_path):
        log_df.to_csv(file_path, mode='a', header=False, index=False)
    else:
        log_df.to_csv(file_path, index=False)

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)