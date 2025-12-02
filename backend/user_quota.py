from datetime import datetime, timedelta, timezone
from firebase_admin_config import db
import logging

logger = logging.getLogger(__name__)

DAILY_DIAGRAM_LIMIT = 20

async def check_and_update_quota(user_id: str, user_email: str = None) -> dict:
    """
    Check if user has quota remaining and update count if they do.
    
    Args:
        user_id: Firebase user ID
        user_email: User email (optional, for first-time users)
        
    Returns:
        dict: User quota information
        
    Raises:
        Exception: If user has exceeded quota
    """
    try:
        user_ref = db.collection('users').document(user_id)
        user_doc = user_ref.get()
        
        now = datetime.now(timezone.utc)
        
        if user_doc.exists:
            user_data = user_doc.to_dict()
            last_reset = user_data.get('lastResetDate')
            diagram_count = user_data.get('diagramCount', 0)
            
            # Check if 24 hours have passed since last reset
            if last_reset and isinstance(last_reset, datetime):
                time_since_reset = now - last_reset
                
                if time_since_reset >= timedelta(hours=24):
                    # Reset quota
                    logger.info(f"🔄 Resetting quota for user {user_id}")
                    user_ref.update({
                        'diagramCount': 1,
                        'lastResetDate': now,
                        'totalDiagrams': user_data.get('totalDiagrams', 0) + 1
                    })
                    return {
                        'diagramCount': 1,
                        'limit': DAILY_DIAGRAM_LIMIT,
                        'remaining': DAILY_DIAGRAM_LIMIT - 1,
                        'resetAt': (now + timedelta(hours=24)).isoformat()
                    }
            
            # Check if user has quota remaining
            if diagram_count >= DAILY_DIAGRAM_LIMIT:
                reset_time = last_reset + timedelta(hours=24) if last_reset else now + timedelta(hours=24)
                hours_until_reset = (reset_time - now).total_seconds() / 3600
                
                raise Exception(
                    f"Daily limit of {DAILY_DIAGRAM_LIMIT} diagrams reached. "
                    f"Quota resets in {hours_until_reset:.1f} hours."
                )
            
            # Increment diagram count
            new_count = diagram_count + 1
            user_ref.update({
                'diagramCount': new_count,
                'totalDiagrams': user_data.get('totalDiagrams', 0) + 1
            })
            
            logger.info(f"✅ User {user_id} generated diagram {new_count}/{DAILY_DIAGRAM_LIMIT}")
            
            return {
                'diagramCount': new_count,
                'limit': DAILY_DIAGRAM_LIMIT,
                'remaining': DAILY_DIAGRAM_LIMIT - new_count,
                'resetAt': (last_reset + timedelta(hours=24) if last_reset else now + timedelta(hours=24)).isoformat()
            }
        else:
            # First time user - create document
            logger.info(f"🆕 Creating new user document for {user_id}")
            user_ref.set({
                'email': user_email,
                'createdAt': now,
                'lastResetDate': now,
                'diagramCount': 1,
                'totalDiagrams': 1
            })
            
            return {
                'diagramCount': 1,
                'limit': DAILY_DIAGRAM_LIMIT,
                'remaining': DAILY_DIAGRAM_LIMIT - 1,
                'resetAt': (now + timedelta(hours=24)).isoformat()
            }
            
    except Exception as e:
        logger.error(f"❌ Error checking quota for user {user_id}: {e}")
        raise

async def get_user_quota(user_id: str) -> dict:
    """
    Get current quota information for a user without updating it.
    
    Args:
        user_id: Firebase user ID
        
    Returns:
        dict: User quota information
    """
    try:
        user_ref = db.collection('users').document(user_id)
        user_doc = user_ref.get()
        
        now = datetime.now(timezone.utc)
        
        if user_doc.exists:
            user_data = user_doc.to_dict()
            last_reset = user_data.get('lastResetDate')
            diagram_count = user_data.get('diagramCount', 0)
            
            # Check if quota should be reset
            if last_reset and isinstance(last_reset, datetime):
                time_since_reset = now - last_reset
                
                if time_since_reset >= timedelta(hours=24):
                    # Quota should be reset but don't update here
                    return {
                        'diagramCount': 0,
                        'limit': DAILY_DIAGRAM_LIMIT,
                        'remaining': DAILY_DIAGRAM_LIMIT,
                        'resetAt': now.isoformat()
                    }
            
            reset_time = last_reset + timedelta(hours=24) if last_reset else now + timedelta(hours=24)
            
            return {
                'diagramCount': diagram_count,
                'limit': DAILY_DIAGRAM_LIMIT,
                'remaining': max(0, DAILY_DIAGRAM_LIMIT - diagram_count),
                'resetAt': reset_time.isoformat()
            }
        else:
            # New user
            return {
                'diagramCount': 0,
                'limit': DAILY_DIAGRAM_LIMIT,
                'remaining': DAILY_DIAGRAM_LIMIT,
                'resetAt': (now + timedelta(hours=24)).isoformat()
            }
            
    except Exception as e:
        logger.error(f"❌ Error getting quota for user {user_id}: {e}")
        raise
