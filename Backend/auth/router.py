from fastapi import APIRouter, Depends, HTTPException, status
from typing import Dict, Any
from auth.services.auth_service import AuthService
from auth.deps import get_current_user

router = APIRouter(prefix="/auth", tags=["Authentication"])

@router.get("/status")
async def get_auth_status() -> Dict[str, Any]:
    """
    Get authentication system configuration status.
    """
    return await AuthService.get_system_auth_status()

@router.get("/me")
async def get_current_user_profile(user: Dict[str, Any] = Depends(get_current_user)) -> Dict[str, Any]:
    """
    Get profile of currently authenticated user.
    Requires Bearer token in Authorization header.
    """
    return {
        "status": "success",
        "user": user
    }

@router.post("/verify")
async def verify_token_payload(token_data: Dict[str, str]) -> Dict[str, Any]:
    """
    Verify token payload endpoint.
    """
    token = token_data.get("token", "")
    user = await AuthService.verify_token(token)
    if not user:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid or expired token"
        )
    return {
        "valid": True,
        "user": user
    }
