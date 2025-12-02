import firebase_admin
from firebase_admin import credentials, firestore
import os
import json

# Initialize Firebase Admin SDK
def initialize_firebase():
    """Initialize Firebase Admin SDK with service account credentials."""
    try:
        # Check if already initialized
        if len(firebase_admin._apps) > 0:
            return firestore.client()
        
        # Try to load from environment variable (JSON string)
        firebase_creds_json = os.getenv('FIREBASE_SERVICE_ACCOUNT')
        
        if firebase_creds_json:
            # Parse JSON from environment variable
            cred_dict = json.loads(firebase_creds_json)
            cred = credentials.Certificate(cred_dict)
        else:
            # Fallback: Try to load from file
            cred_path = os.getenv('FIREBASE_SERVICE_ACCOUNT_PATH', 'firebase-service-account.json')
            if os.path.exists(cred_path):
                cred = credentials.Certificate(cred_path)
            else:
                raise ValueError(
                    "Firebase credentials not found. Please set FIREBASE_SERVICE_ACCOUNT "
                    "environment variable or provide firebase-service-account.json file."
                )
        
        firebase_admin.initialize_app(cred)
        print("[SUCCESS] Firebase Admin SDK initialized successfully")
        return firestore.client()
        
    except Exception as e:
        print(f"[ERROR] Error initializing Firebase Admin SDK: {e}")
        raise

# Initialize Firestore client
db = initialize_firebase()
