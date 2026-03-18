import os
import logging
from supabase import create_client, Client
from dotenv import load_dotenv

load_dotenv()

# Supabase setup
SUPABASE_URL = os.getenv('SUPABASE_URL')
SUPABASE_KEY = os.getenv('SUPABASE_KEY')
supabase: Client = create_client(SUPABASE_URL, SUPABASE_KEY)

# Resend API key (optional)
RESEND_API_KEY = os.getenv('RESEND_API_KEY')

def send_alert(sensor_id, risk_level, message):
    """Send alert via email (simulated) and print siren."""
    try:
        # Fetch emergency contacts from Supabase
        response = supabase.table('emergency_contacts').select('*').execute()
        contacts = response.data if response.data else []
        
        # Simulate email for each contact
        for contact in contacts:
            email = contact.get('email')
            if email:
                logging.info(f"📧 Email to {email}: {message}")
                # If Resend API key is set, actually send email (optional)
                if RESEND_API_KEY:
                    # You can integrate Resend here if desired
                    pass
        
        # Simulate siren
        logging.info("🔔 SIREN TRIGGERED!")
        
        # Optionally, also create an alert record (already done in main, but could be done here)
        # Already inserted in risk_evaluator, so this is just notification.
        
    except Exception as e:
        logging.error(f"Error sending alert: {e}")
