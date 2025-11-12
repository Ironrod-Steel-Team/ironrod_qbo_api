"""
APS Authentication Client

Handles OAuth2 authentication with Autodesk Platform Services.
"""

import httpx
from typing import Optional
from datetime import datetime, timedelta
import logging

logger = logging.getLogger(__name__)


class APSAuthClient:
    """
    Client for APS OAuth2 authentication.

    Manages access tokens with automatic refresh.
    """

    AUTH_URL = "https://developer.api.autodesk.com/authentication/v2/token"

    def __init__(self, client_id: str, client_secret: str):
        """
        Initialize the auth client.

        Args:
            client_id: APS application client ID
            client_secret: APS application client secret
        """
        self.client_id = client_id
        self.client_secret = client_secret
        self._token: Optional[str] = None
        self._token_expiry: Optional[datetime] = None

    async def get_token(self, scope: str = "data:read data:write data:create") -> str:
        """
        Get a valid access token, refreshing if necessary.

        Args:
            scope: OAuth2 scopes to request

        Returns:
            Valid access token
        """
        if self._token and self._token_expiry:
            # Check if token is still valid (with 5 minute buffer)
            if datetime.now() + timedelta(minutes=5) < self._token_expiry:
                return self._token

        # Request new token
        await self._refresh_token(scope)
        return self._token

    async def _refresh_token(self, scope: str):
        """
        Request a new access token from APS.

        Args:
            scope: OAuth2 scopes to request
        """
        logger.info("Requesting new APS access token")

        async with httpx.AsyncClient() as client:
            response = await client.post(
                self.AUTH_URL,
                data={
                    "client_id": self.client_id,
                    "client_secret": self.client_secret,
                    "grant_type": "client_credentials",
                    "scope": scope
                },
                headers={"Content-Type": "application/x-www-form-urlencoded"}
            )

            if response.status_code != 200:
                logger.error(f"Failed to get APS token: {response.text}")
                raise Exception(f"APS authentication failed: {response.status_code}")

            data = response.json()
            self._token = data["access_token"]
            expires_in = data["expires_in"]  # seconds

            self._token_expiry = datetime.now() + timedelta(seconds=expires_in)
            logger.info(f"APS token obtained, expires at {self._token_expiry}")

    async def get_auth_headers(self) -> dict:
        """
        Get HTTP headers with authentication.

        Returns:
            Dictionary with Authorization header
        """
        token = await self.get_token()
        return {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
