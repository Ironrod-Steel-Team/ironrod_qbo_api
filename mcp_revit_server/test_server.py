"""
Test script for MCP Revit Server

Run this to test the server components without running the full MCP server.
"""

import asyncio
import os
from dotenv import load_dotenv

# Load environment
load_dotenv()

from mcp_revit_server.aps_client.auth import APSAuthClient
from mcp_revit_server.aps_client.design_automation import DesignAutomationClient
from mcp_revit_server.tools.metal_building import MetalBuildingTools


async def test_authentication():
    """Test APS authentication."""
    print("\n=== Testing APS Authentication ===")

    try:
        client = APSAuthClient(
            os.getenv("APS_CLIENT_ID", ""),
            os.getenv("APS_CLIENT_SECRET", "")
        )

        # This will fail without real credentials, but tests the flow
        # token = await client.get_token()
        # print(f"✓ Got token: {token[:20]}...")

        print("✓ Auth client initialized")
        print("  (Actual token request requires valid APS credentials)")

    except Exception as e:
        print(f"✗ Authentication test failed: {e}")


async def test_metal_building_tools():
    """Test metal building tool operations."""
    print("\n=== Testing Metal Building Tools ===")

    # Create mock clients (won't make actual API calls in simulation mode)
    auth = APSAuthClient("mock_id", "mock_secret")
    da = DesignAutomationClient(auth)
    tools = MetalBuildingTools(da)

    # Test 1: Create a building
    print("\n1. Creating a metal building...")
    result = await tools.create_building(
        width=50,
        length=120,
        eave_height=16,
        roof_slope="1:12",
        roof_panel_type="26ga PBR",
        wall_panel_type="26ga PBR",
        bay_spacing=25,
        collateral_load=20,
        wind_speed=115,
        snow_load=25,
        seismic_category="B",
        building_code="IBC 2021"
    )
    print(f"✓ Building created: {result['model_id']}")
    print(f"  Status: {result['status']}")
    print(f"  Message: {result['message']}")

    model_id = result['model_id']

    # Test 2: Update bay spacing
    print("\n2. Updating bay spacing...")
    result = await tools.update_bay_spacing(
        model_id=model_id,
        bay_spacing=20,
        recalculate_loads=True
    )
    print(f"✓ Bay spacing updated to {result['bay_spacing']}'")

    # Test 3: Add an opening
    print("\n3. Adding door opening...")
    result = await tools.add_opening(
        model_id=model_id,
        wall="front",
        opening_type="door",
        width=12,
        height=14,
        offset=10,
        subtype="overhead"
    )
    print(f"✓ Opening added: {result['message']}")

    # Test 4: Export drawings
    print("\n4. Exporting drawings...")
    result = await tools.export_drawings(
        model_id=model_id,
        format="PDF",
        drawing_types=["foundation_plan", "framing_plan", "elevations"]
    )
    print(f"✓ Exported {len(result['drawings'])} drawings")
    for drawing in result['drawings']:
        print(f"  - {drawing['sheet_name']} ({drawing['format']})")

    # Test 5: Material takeoff
    print("\n5. Generating material takeoff...")
    result = await tools.get_material_takeoff(
        model_id=model_id,
        include_fasteners=True
    )
    print("✓ Material takeoff generated:")
    print(f"  - Structural steel categories: {len(result['materials']['structural_steel'])}")
    print(f"  - Roof area: {result['materials']['panels']['roof']['area_sf']} SF")
    print(f"  - Wall area: {result['materials']['panels']['walls']['area_sf']} SF")

    # Test 6: List models
    print("\n6. Listing models...")
    result = await tools.list_models(limit=10)
    print(f"✓ Found {result['count']} model(s)")

    # Test 7: Get model info
    print("\n7. Getting model details...")
    info = tools.get_model_info(model_id)
    print(f"✓ Model info retrieved")
    print(f"  - Model ID: {info['model_id']}")
    print(f"  - Created: {info['created_at']}")


async def main():
    """Run all tests."""
    print("=" * 60)
    print("MCP Revit Server - Component Tests")
    print("=" * 60)

    await test_authentication()
    await test_metal_building_tools()

    print("\n" + "=" * 60)
    print("All tests completed!")
    print("=" * 60)
    print("\nNote: This is running in SIMULATION mode.")
    print("To connect to actual APS services:")
    print("1. Set APS_CLIENT_ID and APS_CLIENT_SECRET in .env")
    print("2. Implement production API calls in tools/metal_building.py")
    print("3. Create and deploy Revit scripts to APS Design Automation")


if __name__ == "__main__":
    asyncio.run(main())
