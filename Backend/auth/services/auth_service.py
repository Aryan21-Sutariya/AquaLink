import os
import logging
from typing import Optional, Dict, Any
import httpx

logger = logging.getLogger(__name__)

class AuthService:
    """
    Service responsible for user token verification and session management
    in the FastAPI backend.
    """

    @staticmethod
    def _get_supabase_config() -> tuple[str, str]:
        supabase_url = os.getenv("SUPABASE_URL", "").strip().rstrip("/")
        supabase_key = (
            os.getenv("SUPABASE_PUBLISHABLE_KEY", "").strip()
            or os.getenv("SUPABASE_ANON_KEY", "").strip()
        )
        return supabase_url, supabase_key

    @staticmethod
    async def verify_token(token: str) -> Optional[Dict[str, Any]]:
        """
        Verify incoming Bearer JWT access tokens against Supabase Auth /auth/v1/user.
        """
        if not token:
            return None

        if token.startswith("Bearer "):
            token = token.split(" ", 1)[1].strip()

        if not token:
            return None

        supabase_url, supabase_key = AuthService._get_supabase_config()
        if not supabase_url or not supabase_key:
            logger.error("Supabase auth verification failed: SUPABASE_URL or public key is not configured.")
            return None

        try:
            async with httpx.AsyncClient(timeout=10.0) as client:
                response = await client.get(
                    f"{supabase_url}/auth/v1/user",
                    headers={
                        "apikey": supabase_key,
                        "Authorization": f"Bearer {token}",
                    },
                )
        except httpx.HTTPError as exc:
            logger.warning(f"Supabase auth request error: {exc.__class__.__name__}")
            return None

        if response.status_code != 200:
            return None

        data = response.json()
        return {
            "id": data.get("id"),
            "email": data.get("email"),
            "role": data.get("role", "authenticated"),
            "authenticated": True,
            "user_metadata": data.get("user_metadata", {}),
        }

    @staticmethod
    async def get_system_auth_status() -> Dict[str, Any]:
        """
        Check backend authentication configuration status.
        """
        supabase_url, supabase_key = AuthService._get_supabase_config()
        configured = bool(supabase_url and supabase_key)
        return {
            "status": "online",
            "auth_provider": "Supabase Auth",
            "configured": configured,
        }
