# MCP Revit Server

A Model Context Protocol (MCP) server that connects Claude to Revit through Autodesk Platform Services (APS, formerly Forge). This enables natural language control of Revit for metal building design automation.

## Overview

This MCP server provides Claude with tools to:
- Create complete metal building models in Revit
- Modify existing models (frame spacing, openings, etc.)
- Export drawings in multiple formats (PDF, DWG, DXF)
- Generate material takeoffs
- Manage model lifecycle

## Architecture

```
Claude (via MCP) → MCP Server → APS Design Automation → Revit (Cloud)
```

The server exposes tools that Claude can call with structured parameters. Each tool translates natural language requirements into API calls to Autodesk Platform Services, which runs Revit scripts in the cloud.

## Prerequisites

1. **Autodesk Platform Services Account**
   - Sign up at https://aps.autodesk.com/
   - Create an application to get Client ID and Secret
   - Enable Design Automation API for Revit

2. **Python 3.10+**
   - Required for the MCP SDK

3. **Revit Add-in/Scripts** (for production use)
   - Custom Revit scripts that implement the metal building logic
   - These run via APS Design Automation

## Installation

### 1. Set up Python environment

Using `uv` (recommended):
```bash
cd mcp_revit_server
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv pip install -r requirements.txt
```

Using `pip`:
```bash
cd mcp_revit_server
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure environment

Copy the example environment file:
```bash
cp .env.example .env
```

Edit `.env` and add your APS credentials:
```
APS_CLIENT_ID=your_client_id_here
APS_CLIENT_SECRET=your_client_secret_here
```

### 3. Test the server

Run the MCP Inspector to test your server:
```bash
mcp dev server.py
```

This opens a web interface where you can test individual tools.

### 4. Install in Claude Desktop

To use with Claude Desktop:
```bash
mcp install server.py
```

Or manually add to Claude Desktop config:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

```json
{
  "mcpServers": {
    "revit-aps": {
      "command": "python",
      "args": ["/path/to/mcp_revit_server/server.py"]
    }
  }
}
```

## Available Tools

### create_metal_building_model

Create a complete metal building model in Revit.

**Example prompt to Claude:**
> "Create a 50x120 clear span metal building with 16' eave height, 1:12 roof slope, 26ga PBR panels, and 25' bay spacing. Use 115 mph wind and 25 psf snow load."

**Parameters:**
- `width`: Building width in feet (clear span)
- `length`: Building length in feet
- `eave_height`: Height to eave in feet
- `roof_slope`: Roof pitch (e.g., "1:12", "2:12")
- `roof_panel_type`: Roof panel spec (default: "26ga PBR")
- `wall_panel_type`: Wall panel spec (default: "26ga PBR")
- `bay_spacing`: Frame spacing in feet (default: 25.0)
- `collateral_load`: Additional roof load in psf (default: 20.0)
- `wind_speed`: Design wind speed in mph (default: 115.0)
- `snow_load`: Ground snow load in psf (default: 25.0)
- `seismic_category`: Seismic category (default: "B")
- `building_code`: Design code (default: "IBC 2021")

### update_frame_spacing

Update bay spacing in an existing model.

**Example:**
> "Change the frame spacing to 20 feet on model abc-123"

**Parameters:**
- `model_id`: Model identifier
- `bay_spacing`: New spacing in feet
- `recalculate_loads`: Recalculate structural loads (default: true)

### export_drawings

Export construction drawings from a model.

**Example:**
> "Export PDF drawings for model abc-123, including foundation plan, framing plan, and elevations"

**Parameters:**
- `model_id`: Model identifier
- `format`: Export format - PDF, DWG, or DXF (default: PDF)
- `drawing_types`: List of drawing types (default: all)

Available drawing types:
- `foundation_plan`
- `framing_plan`
- `elevations`
- `sections`
- `details`
- `anchor_bolt_plan`
- `3d_views`

### add_door_opening

Add a door opening to a wall.

**Example:**
> "Add a 12x14 overhead door to the front wall, 10 feet from the left corner"

**Parameters:**
- `model_id`: Model identifier
- `wall`: Wall identifier (front, back, left, right)
- `width`: Door width in feet
- `height`: Door height in feet
- `offset_from_corner`: Distance from corner in feet
- `door_type`: Type of door - overhead, man, sliding (default: overhead)

### calculate_material_takeoff

Generate material quantities from a model.

**Example:**
> "Give me a material takeoff for model abc-123"

**Parameters:**
- `model_id`: Model identifier
- `include_fasteners`: Include fastener counts (default: true)

### list_models

List recent models.

**Example:**
> "Show me my recent models"

**Parameters:**
- `limit`: Max number to return (default: 10)

## Resources

The server exposes model details as resources:

```
revit://model/{model_id}
```

This allows Claude to retrieve model information on demand.

## Prompts

The server includes prompt templates for common workflows:

### metal_building_design_prompt

A structured prompt for gathering building requirements.

**Usage:**
> "Help me design a warehouse metal building"

## Project Structure

```
mcp_revit_server/
├── server.py                 # Main MCP server with tool definitions
├── aps_client/              # APS API client library
│   ├── auth.py              # OAuth2 authentication
│   └── design_automation.py # Design Automation API client
├── tools/                   # Tool implementations
│   └── metal_building.py    # Metal building design tools
├── config/                  # Configuration
│   └── settings.py          # Settings loader
├── .env.example            # Example environment config
├── requirements.txt        # Python dependencies
└── README.md              # This file
```

## Development

### Current Status

This is a **proof-of-concept implementation**. The server structure is complete, but it currently returns simulated responses instead of calling actual APS Design Automation APIs.

### To make this production-ready:

1. **Create Revit Add-in**
   - Develop Revit scripts/add-ins that implement the metal building logic
   - Package for APS Design Automation

2. **Upload to APS**
   - Create Activities and AppBundles in Design Automation
   - Configure input/output parameters

3. **Complete API Integration**
   - In `tools/metal_building.py`, replace simulation code with actual work item submissions
   - Implement polling for work item completion
   - Handle file uploads/downloads via signed URLs

4. **Add Storage**
   - Replace `_model_registry` dict with proper database (PostgreSQL, MongoDB, etc.)
   - Store model metadata, parameters, and file references

5. **Error Handling**
   - Add retry logic for API failures
   - Implement proper error messages for Claude
   - Add validation for input parameters

6. **Testing**
   - Unit tests for tool logic
   - Integration tests with APS APIs
   - End-to-end tests with MCP Inspector

## Example Conversation with Claude

```
User: I need to design a 60x150 metal building for a warehouse

Claude: I'll help you design that metal building. Let me gather some
information first:

1. What's your desired eave height?
2. What roof slope do you prefer?
3. What are the local design loads (wind, snow)?
4. Do you have any specific door or window requirements?

User: 20 foot eaves, 1:12 roof, 120 mph wind, 30 psf snow, need two
14x16 overhead doors on the front

Claude: [Calls create_metal_building_model tool with parameters]

Great! I've created your metal building model:
- 60' x 150' x 20' eave height
- 1:12 roof slope
- 25' bay spacing (6 frames)
- Designed for 120 mph wind and 30 psf snow

Model ID: abc-123-def

Now I'll add the two overhead doors to the front wall.

[Calls add_door_opening tool twice]

Doors added successfully. Would you like me to:
1. Export the construction drawings?
2. Generate a material takeoff?
3. Make any adjustments to the design?
```

## Resources

- [MCP Documentation](https://modelcontextprotocol.io/)
- [MCP Python SDK](https://github.com/modelcontextprotocol/python-sdk)
- [Autodesk Platform Services](https://aps.autodesk.com/)
- [APS Design Automation for Revit](https://aps.autodesk.com/en/docs/design-automation/v3/developers_guide/overview/)

## License

MIT

## Contributing

Contributions welcome! This is a proof-of-concept that needs:
- Production APS integration
- Actual Revit scripts
- Database backend
- Error handling
- Testing
- Documentation improvements

## Support

For issues or questions:
1. Check the APS documentation
2. Review MCP SDK examples
3. Open an issue in this repository
