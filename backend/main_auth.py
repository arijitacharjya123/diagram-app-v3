"""
Authentication-enabled wrapper for main.py

This file adds authentication and quota management to the existing diagram generation API.
Import this instead of main.py to enable authentication.
"""

from main import *
from fastapi import Depends, Request
from fastapi.responses import JSONResponse
from auth_middleware import verify_firebase_token, get_user_id_from_token, get_user_email_from_token
from user_quota import check_and_update_quota, get_user_quota

# Update app version
app.version = "12.0.0 (Authenticated)"

# Add check-quota endpoint
@app.get("/check-quota", summary="Check user's diagram quota")
async def check_quota_endpoint(token_data: dict = Depends(verify_firebase_token)):
    """Check the current user's diagram generation quota."""
    try:
        user_id = get_user_id_from_token(token_data)
        quota_info = await get_user_quota(user_id)
        logger.info(f"Returning quota for user {user_id}: {quota_info}")
        return JSONResponse(content=quota_info)
    except Exception as e:
        logger.error(f"Error checking quota: {e}")
        raise HTTPException(status_code=500, detail="Failed to check quota")

# Override the existing generate diagram endpoint with authenticated version
@app.post("/generate-ultimate-diagram-auth", summary="Generate diagram with authentication")
async def generate_diagram_authenticated(
    diagram_request: DiagramRequest,
    request: Request,
    token_data: dict = Depends(verify_firebase_token)
):
    """Generate diagram with user authentication and quota enforcement."""
    # Extract user information
    user_id = get_user_id_from_token(token_data)
    user_email = get_user_email_from_token(token_data)
    
    logger.info(f"Authenticated request from user: {user_id}")
    
    # Check and update quota
    try:
        quota_info = await check_and_update_quota(user_id, user_email)
        logger.info(f"User {user_id} quota: {quota_info['diagramCount']}/{quota_info['limit']}")
    except Exception as quota_error:
        logger.warning(f"Quota exceeded for user {user_id}: {quota_error}")
        raise HTTPException(
            status_code=429,
            detail=str(quota_error)
        )
    
    # Call the original diagram generation endpoint logic (bypassing rate limiter)
    return await generate_ultimate_diagram(diagram_request, request)

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
