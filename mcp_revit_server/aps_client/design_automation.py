"""
APS Design Automation Client

Handles interactions with the Design Automation API v3 for Revit.
"""

import httpx
from typing import Any, Dict, Optional
import logging

from .auth import APSAuthClient

logger = logging.getLogger(__name__)


class DesignAutomationClient:
    """
    Client for APS Design Automation API.

    Used to run Revit automation scripts in the cloud.
    """

    BASE_URL = "https://developer.api.autodesk.com/da/us-east/v3"

    def __init__(self, auth_client: APSAuthClient):
        """
        Initialize the Design Automation client.

        Args:
            auth_client: Authenticated APS client
        """
        self.auth = auth_client

    async def create_work_item(
        self,
        activity_id: str,
        arguments: Dict[str, Any]
    ) -> Dict[str, Any]:
        """
        Create and submit a work item to run a Revit automation.

        Args:
            activity_id: Fully qualified activity ID
            arguments: Input/output arguments for the activity

        Returns:
            Work item response with status and ID
        """
        logger.info(f"Creating work item for activity: {activity_id}")

        headers = await self.auth.get_auth_headers()

        payload = {
            "activityId": activity_id,
            "arguments": arguments
        }

        async with httpx.AsyncClient(timeout=300.0) as client:
            response = await client.post(
                f"{self.BASE_URL}/workitems",
                json=payload,
                headers=headers
            )

            if response.status_code not in (200, 201):
                logger.error(f"Failed to create work item: {response.text}")
                raise Exception(f"Work item creation failed: {response.status_code}")

            result = response.json()
            logger.info(f"Work item created: {result.get('id')}")
            return result

    async def get_work_item_status(self, work_item_id: str) -> Dict[str, Any]:
        """
        Check the status of a work item.

        Args:
            work_item_id: ID of the work item

        Returns:
            Work item status information
        """
        headers = await self.auth.get_auth_headers()

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}/workitems/{work_item_id}",
                headers=headers
            )

            if response.status_code != 200:
                logger.error(f"Failed to get work item status: {response.text}")
                raise Exception(f"Status check failed: {response.status_code}")

            return response.json()

    async def upload_to_signed_url(
        self,
        signed_url: str,
        file_path: str
    ) -> bool:
        """
        Upload a file to a pre-signed URL.

        Args:
            signed_url: Pre-signed URL from APS
            file_path: Local path to file to upload

        Returns:
            True if successful
        """
        logger.info(f"Uploading file to signed URL")

        async with httpx.AsyncClient() as client:
            with open(file_path, "rb") as f:
                response = await client.put(
                    signed_url,
                    content=f.read(),
                    headers={"Content-Type": "application/octet-stream"}
                )

            if response.status_code not in (200, 201):
                logger.error(f"Upload failed: {response.status_code}")
                return False

            logger.info("File uploaded successfully")
            return True

    async def download_from_signed_url(
        self,
        signed_url: str,
        output_path: str
    ) -> bool:
        """
        Download a file from a pre-signed URL.

        Args:
            signed_url: Pre-signed URL from APS
            output_path: Local path to save file

        Returns:
            True if successful
        """
        logger.info(f"Downloading file from signed URL")

        async with httpx.AsyncClient() as client:
            response = await client.get(signed_url)

            if response.status_code != 200:
                logger.error(f"Download failed: {response.status_code}")
                return False

            with open(output_path, "wb") as f:
                f.write(response.content)

            logger.info(f"File downloaded to {output_path}")
            return True

    async def list_activities(self) -> Dict[str, Any]:
        """
        List available Design Automation activities.

        Returns:
            List of activities
        """
        headers = await self.auth.get_auth_headers()

        async with httpx.AsyncClient() as client:
            response = await client.get(
                f"{self.BASE_URL}/activities",
                headers=headers
            )

            if response.status_code != 200:
                logger.error(f"Failed to list activities: {response.text}")
                raise Exception(f"List activities failed: {response.status_code}")

            return response.json()
