"""
Main MCP Server for Revit + Autodesk Platform Services

This server exposes tools for:
- Creating and manipulating Revit models via APS Design Automation
- Managing metal building designs (frames, purlins, girts, bracing)
- Exporting drawings and models in various formats
"""

import os
from typing import Any, Dict, Optional
from mcp.server.fastmcp import FastMCP
from mcp import Context

from .aps_client.auth import APSAuthClient
from .aps_client.design_automation import DesignAutomationClient
from .tools.metal_building import MetalBuildingTools
from .config.settings import Settings

# Initialize MCP server
mcp = FastMCP("Revit-APS-Server")

# Load configuration
settings = Settings()

# Initialize APS clients
auth_client = APSAuthClient(
    client_id=settings.aps_client_id,
    client_secret=settings.aps_client_secret
)

design_automation = DesignAutomationClient(auth_client)
metal_building_tools = MetalBuildingTools(design_automation)


@mcp.tool()
async def create_metal_building_model(
    width: float,
    length: float,
    eave_height: float,
    roof_slope: str,
    roof_panel_type: str = "26ga PBR",
    wall_panel_type: str = "26ga PBR",
    bay_spacing: float = 25.0,
    collateral_load: float = 20.0,
    wind_speed: float = 115.0,
    snow_load: float = 25.0,
    seismic_category: str = "B",
    building_code: str = "IBC 2021",
    ctx: Context = None
) -> Dict[str, Any]:
    """
    Create a complete metal building model in Revit.

    This tool generates a full structural metal building system including:
    - Primary framing (rigid frames or beam-and-column)
    - Secondary framing (purlins, girts, eave struts)
    - Bracing systems (rod, cable, or X-bracing)
    - Roof and wall panels
    - Openings (doors, windows, skylights)

    Args:
        width: Building width in feet (clear span)
        length: Building length in feet
        eave_height: Height from ground to eave in feet
        roof_slope: Roof pitch (e.g., "1:12", "2:12", "4:12")
        roof_panel_type: Roof panel specification (default: "26ga PBR")
        wall_panel_type: Wall panel specification (default: "26ga PBR")
        bay_spacing: Distance between frames in feet (default: 25.0)
        collateral_load: Additional roof load in psf (default: 20.0)
        wind_speed: Design wind speed in mph (default: 115.0)
        snow_load: Ground snow load in psf (default: 25.0)
        seismic_category: Seismic design category (default: "B")
        building_code: Design code (default: "IBC 2021")

    Returns:
        Dictionary containing:
        - model_id: Unique identifier for the created model
        - urn: Base64-encoded URN for viewing
        - status: Creation status
        - download_url: URL to download the Revit file
        - parameters_used: Echo of input parameters

    Example:
        For a 50'x120' clear span building with 1:12 roof:
        - width=50, length=120, eave_height=16, roof_slope="1:12"
    """
    if ctx:
        await ctx.info(f"Creating metal building: {width}'W x {length}'L x {eave_height}'H")

    result = await metal_building_tools.create_building(
        width=width,
        length=length,
        eave_height=eave_height,
        roof_slope=roof_slope,
        roof_panel_type=roof_panel_type,
        wall_panel_type=wall_panel_type,
        bay_spacing=bay_spacing,
        collateral_load=collateral_load,
        wind_speed=wind_speed,
        snow_load=snow_load,
        seismic_category=seismic_category,
        building_code=building_code
    )

    if ctx:
        await ctx.info(f"Model created successfully: {result.get('model_id')}")

    return result


@mcp.tool()
async def update_frame_spacing(
    model_id: str,
    bay_spacing: float,
    recalculate_loads: bool = True,
    ctx: Context = None
) -> Dict[str, Any]:
    """
    Update the bay spacing (frame spacing) in an existing model.

    This will:
    - Adjust the spacing between rigid frames
    - Recalculate purlin/girt spacing if needed
    - Update load distributions
    - Regenerate structural analysis

    Args:
        model_id: ID of the model to update
        bay_spacing: New bay spacing in feet
        recalculate_loads: Whether to recalculate loads (default: True)

    Returns:
        Dictionary with updated model information and status
    """
    if ctx:
        await ctx.info(f"Updating frame spacing for model {model_id} to {bay_spacing}'")

    result = await metal_building_tools.update_bay_spacing(
        model_id=model_id,
        bay_spacing=bay_spacing,
        recalculate_loads=recalculate_loads
    )

    return result


@mcp.tool()
async def export_drawings(
    model_id: str,
    format: str = "PDF",
    drawing_types: Optional[list[str]] = None,
    ctx: Context = None
) -> Dict[str, Any]:
    """
    Export drawings from a Revit model.

    Supported drawing types:
    - foundation_plan
    - framing_plan
    - elevations
    - sections
    - details
    - anchor_bolt_plan
    - 3d_views

    Args:
        model_id: ID of the model to export from
        format: Export format - PDF, DWG, or DXF (default: PDF)
        drawing_types: List of drawing types to export (default: all)

    Returns:
        Dictionary with download URLs for each drawing type
    """
    if ctx:
        await ctx.info(f"Exporting {format} drawings for model {model_id}")

    if drawing_types is None:
        drawing_types = [
            "foundation_plan",
            "framing_plan",
            "elevations",
            "sections",
            "details",
            "anchor_bolt_plan"
        ]

    result = await metal_building_tools.export_drawings(
        model_id=model_id,
        format=format,
        drawing_types=drawing_types
    )

    if ctx:
        await ctx.info(f"Generated {len(result.get('drawings', []))} drawing sheets")

    return result


@mcp.tool()
async def add_door_opening(
    model_id: str,
    wall: str,
    width: float,
    height: float,
    offset_from_corner: float,
    door_type: str = "overhead",
    ctx: Context = None
) -> Dict[str, Any]:
    """
    Add a door opening to a wall in the model.

    Args:
        model_id: ID of the model
        wall: Wall identifier (e.g., "front", "back", "left", "right")
        width: Door width in feet
        height: Door height in feet
        offset_from_corner: Distance from corner in feet
        door_type: Type of door - overhead, man, sliding (default: overhead)

    Returns:
        Updated model information
    """
    if ctx:
        await ctx.info(f"Adding {width}'x{height}' {door_type} door to {wall} wall")

    result = await metal_building_tools.add_opening(
        model_id=model_id,
        wall=wall,
        opening_type="door",
        width=width,
        height=height,
        offset=offset_from_corner,
        subtype=door_type
    )

    return result


@mcp.tool()
async def calculate_material_takeoff(
    model_id: str,
    include_fasteners: bool = True,
    ctx: Context = None
) -> Dict[str, Any]:
    """
    Generate a complete material takeoff from the model.

    Returns quantities for:
    - Structural steel (by member type and size)
    - Roof and wall panels (by type and gauge)
    - Fasteners and trim
    - Concrete (if applicable)
    - Accessories

    Args:
        model_id: ID of the model
        include_fasteners: Include fastener counts (default: True)

    Returns:
        Dictionary with categorized material quantities
    """
    if ctx:
        await ctx.info(f"Calculating material takeoff for model {model_id}")

    result = await metal_building_tools.get_material_takeoff(
        model_id=model_id,
        include_fasteners=include_fasteners
    )

    return result


@mcp.tool()
async def list_models(
    limit: int = 10,
    ctx: Context = None
) -> Dict[str, Any]:
    """
    List recent Revit models created through this MCP server.

    Args:
        limit: Maximum number of models to return (default: 10)

    Returns:
        List of models with IDs, names, and creation timestamps
    """
    if ctx:
        await ctx.info(f"Retrieving list of models (limit: {limit})")

    result = await metal_building_tools.list_models(limit=limit)

    return result


@mcp.resource("revit://model/{model_id}")
def get_model_details(model_id: str) -> str:
    """
    Get detailed information about a specific model.

    Returns JSON string with model parameters, status, and metadata.
    """
    import json

    # This would fetch from your database/storage
    details = metal_building_tools.get_model_info(model_id)
    return json.dumps(details, indent=2)


@mcp.prompt()
def metal_building_design_prompt(
    building_use: str = "warehouse",
    location: str = "generic"
) -> str:
    """
    Generate a prompt template for metal building design conversations.

    Args:
        building_use: Type of building (warehouse, shop, agriculture, etc.)
        location: Geographic location for load calculations
    """
    return f"""You are assisting with the design of a {building_use} metal building in {location}.

Please gather the following information:
1. Building dimensions (width, length, eave height)
2. Roof slope preference
3. Door and window requirements
4. Collateral loads (HVAC, lighting, etc.)
5. Local code requirements and design loads

Once you have this information, use the create_metal_building_model tool to generate the initial design.
After creation, you can:
- Adjust frame spacing with update_frame_spacing
- Add openings with add_door_opening
- Export drawings with export_drawings
- Generate material takeoff with calculate_material_takeoff
"""


if __name__ == "__main__":
    # Run the server
    mcp.run()
