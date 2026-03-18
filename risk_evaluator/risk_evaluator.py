import os
import time
import logging
from datetime import datetime, timedelta
from supabase import create_client, Client
from dotenv import load_dotenv
import alert  # our alert module (to be created)

# Load environment variables
load_dotenv()

# Configure logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(levelname)s - %(message)s')

# Supabase setup
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

def compute_risk(rainfall, soil_moisture, vibration):
    """Compute risk score based on sensor readings."""
    score = 0
    if rainfall > 50:
        score += 30
    if soil_moisture > 70:
        score += 40
    if vibration > 0.05:
        score += 30
    # Cap at 100
    score = min(score, 100)
    
    # Determine risk level
    if score <= 30:
        level = 'Safe'
    elif score <= 60:
        level = 'Watch'
    elif score <= 80:
        level = 'Warning'
    else:
        level = 'Emergency'
    
    return score, level

def fetch_recent_readings():
    """Fetch sensor data from the last 5 minutes."""
    five_min_ago = (datetime.utcnow() - timedelta(minutes=5)).isoformat()
    try:
        response = supabase.table('sensor_data')\
            .select('*')\
            .gte('recorded_at', five_min_ago)\
            .execute()
        return response.data
    except Exception as e:
        logging.error(f"Error fetching sensor data: {e}")
        return []

def process_sensors():
    """Process each sensor's latest reading and store prediction."""
    readings = fetch_recent_readings()
    if not readings:
        return
    
    # Group by sensor_id and get latest
    latest_by_sensor = {}
    for r in readings:
        sensor_id = r['sensor_id']
        if sensor_id not in latest_by_sensor or r['recorded_at'] > latest_by_sensor[sensor_id]['recorded_at']:
            latest_by_sensor[sensor_id] = r
    
    for sensor_id, reading in latest_by_sensor.items():
        score, level = compute_risk(
            reading['rainfall'],
            reading['soil_moisture'],
            reading['vibration']
        )
        
        # Insert prediction
        try:
            supabase.table('predictions').insert({
                'sensor_id': sensor_id,
                'risk_score': score,
                'risk_level': level,
                'model_version': 'rule-based-v1'
            }).execute()
            logging.info(f"Prediction for {sensor_id}: {level} ({score})")
            
            # If risk is Warning or Emergency, trigger alert
            if level in ['Warning', 'Emergency']:
                message = f"{level} risk detected at sensor {sensor_id}. Risk score: {score}. Please take necessary action."
                alert.send_alert(sensor_id, level, message)
                
        except Exception as e:
            logging.error(f"Error inserting prediction for {sensor_id}: {e}")

def main():
    logging.info("Risk Evaluator started")
    while True:
        process_sensors()
        time.sleep(30)  # Run every 30 seconds

if __name__ == '__main__':
    main()
