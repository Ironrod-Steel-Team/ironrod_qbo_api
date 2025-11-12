"""
Settings and configuration for the MCP server.

Loads configuration from environment variables.
"""

import os
from typing import Optional
from dataclasses import dataclass


@dataclass
class Settings:
    """
    Application settings loaded from environment variables.
    """

    # Autodesk Platform Services credentials
    aps_client_id: str
    aps_client_secret: str

    # Optional settings
    log_level: str = "INFO"
    max_concurrent_jobs: int = 5

    def __init__(self):
        """
        Load settings from environment variables.
        """
        self.aps_client_id = os.getenv("APS_CLIENT_ID", "")
        self.aps_client_secret = os.getenv("APS_CLIENT_SECRET", "")

        if not self.aps_client_id or not self.aps_client_secret:
            raise ValueError(
                "APS_CLIENT_ID and APS_CLIENT_SECRET must be set in environment"
            )

        self.log_level = os.getenv("LOG_LEVEL", "INFO")
        self.max_concurrent_jobs = int(os.getenv("MAX_CONCURRENT_JOBS", "5"))

    def validate(self):
        """
        Validate configuration.

        Raises:
            ValueError: If configuration is invalid
        """
        if not self.aps_client_id:
            raise ValueError("APS_CLIENT_ID is required")

        if not self.aps_client_secret:
            raise ValueError("APS_CLIENT_SECRET is required")

        if self.max_concurrent_jobs < 1:
            raise ValueError("MAX_CONCURRENT_JOBS must be at least 1")
