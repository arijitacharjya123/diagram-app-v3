from fastapi import Header, HTTPException
from firebase_admin import auth
import logging

logger = logging.getLogger(__name__)

async def verify_firebase_token(authorization: str = Header(None)) -> dict:
    """
    Verify Firebase ID token from Authorization header.
    
    Args:
        authorization: Bearer token from Authorization header
        
    Returns:
        dict: Decoded token containing user information
        
    Raises:
        HTTPException: If token is invalid or missing
    """
    if not authorization:
        raise HTTPException(
            status_code=401,
            detail="Missing authorization header. Please sign in."
        )
    
    try:
        # Extract token from "Bearer <token>" format
        if not authorization.startswith('Bearer '):
            raise HTTPException(
                status_code=401,
                detail="Invalid authorization header format. Expected 'Bearer <token>'"
            )
        
        token = authorization.split('Bearer ')[1]
        
        # Verify the token with Firebase Admin SDK
        decoded_token = auth.verify_id_token(token)
        
        logger.info(f"✅ Token verified for user: {decoded_token.get('uid')}")
        return decoded_token
        
    except auth.InvalidIdTokenError:
        raise HTTPException(
            status_code=401,
            detail="Invalid authentication token. Please sign in again."
        )
    except auth.ExpiredIdTokenError:
        raise HTTPException(
            status_code=401,
            detail="Authentication token has expired. Please sign in again."
        )
    except Exception as e:
        logger.error(f"❌ Token verification error: {e}")
        raise HTTPException(
            status_code=401,
            detail="Authentication failed. Please sign in again."
        )

def get_user_id_from_token(decoded_token: dict) -> str:
    """Extract user ID from decoded token."""
    return decoded_token.get('uid')

def get_user_email_from_token(decoded_token: dict) -> str:
    """Extract user email from decoded token."""
    return decoded_token.get('email')
