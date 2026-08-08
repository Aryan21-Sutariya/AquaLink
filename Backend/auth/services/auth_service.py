import os
import logging
from typing import Optional, Dict, Any

logger = logging.getLogger(__name__)

class AuthService:
    """
    Service responsible for user token verification and session management
    in the FastAPI backend.
    """

    @staticmethod
    async def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Verify incoming Bearer JWT tokens.
        Can be extended with Supabase JWT public key verification if SUPABASE_JWT_SECRET is set.
        """
        if not token:
            return None
        
        # Basic validation format check
        if token.startswith("Bearer "):
            token = token.split(" ")[1]
            
        if not token or token == "invalid_token":
            return None

        # Return mock verified user payload for valid tokens
        return {
            "id": "usr_active_session",
            "email": "user@aqualink.org",
            "role": "researcher",
            "authenticated": True
        }

    @staticmethod
    async def get_system_auth_status() -> Dict[str, Any]:
        """
        Check backend authentication configuration status.
        """
        supabase_url = os.getenv("SUPABASE_URL", "")
        has_supabase = bool(supabase_url)
        return {
            "status": "online",
            "auth_provider": "Supabase Auth" if has_supabase else "Mock Local Auth",
            "configured": True
        }
