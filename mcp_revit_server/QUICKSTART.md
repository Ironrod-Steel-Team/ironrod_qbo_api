# Quick Start Guide

Get up and running with the MCP Revit Server in 5 minutes.

## Step 1: Get APS Credentials

1. Go to https://aps.autodesk.com/myapps
2. Sign in or create an account
3. Create a new application:
   - Name: "MCP Revit Server"
   - Select "Design Automation API"
   - Select "Data Management API"
4. Copy your Client ID and Client Secret

## Step 2: Install Dependencies

```bash
cd mcp_revit_server
pip install -r requirements.txt
```

## Step 3: Configure

```bash
cp .env.example .env
```

Edit `.env` and paste your credentials:
```
APS_CLIENT_ID=your_actual_client_id
APS_CLIENT_SECRET=your_actual_client_secret
```

## Step 4: Test

Test with MCP Inspector:
```bash
mcp dev server.py
```

This opens `http://localhost:5173` in your browser.

### Try these test calls:

**Create a building:**
```json
{
  "width": 50,
  "length": 120,
  "eave_height": 16,
  "roof_slope": "1:12",
  "bay_spacing": 25,
  "wind_speed": 115,
  "snow_load": 25
}
```

**List models:**
```json
{
  "limit": 10
}
```

## Step 5: Connect to Claude

### Option A: Claude Desktop

Edit your Claude Desktop config:

**macOS**: `~/Library/Application Support/Claude/claude_desktop_config.json`
**Windows**: `%APPDATA%\Claude\claude_desktop_config.json`

Add:
```json
{
  "mcpServers": {
    "revit": {
      "command": "python",
      "args": ["/full/path/to/mcp_revit_server/server.py"]
    }
  }
}
```

Restart Claude Desktop.

### Option B: Quick Install

```bash
mcp install server.py
```

## Step 6: Try it!

Open Claude and try:

> "Create a 50x120 metal building with 16 foot eaves, 1:12 roof slope, and 25 foot bay spacing"

Claude will use the `create_metal_building_model` tool!

## What Works Now vs. What's Coming

### ✅ Works Now (Simulation Mode)
- All tool definitions and parameters
- Claude can call tools with natural language
- Server returns structured responses
- You can test the full workflow

### 🚧 Coming Next (Production Mode)
- Actual Revit script execution via APS
- Real model file generation
- Cloud storage for models
- Drawing export
- Material quantity calculation

## Next Steps

1. **Explore the tools** - Try different building configurations
2. **Read the docs** - Check README.md for full details
3. **Review the code** - See how tools are implemented
4. **Build Revit scripts** - Create the actual automation logic
5. **Deploy to production** - Set up APS Design Automation

## Common Issues

### "APS_CLIENT_ID must be set"
- Make sure `.env` file exists in `mcp_revit_server/`
- Check that environment variables are set correctly
- Try: `source .env` or restart your terminal

### "Port already in use"
- MCP Inspector runs on port 5173
- Kill other processes: `lsof -ti:5173 | xargs kill`

### "Module not found"
- Make sure you're in the right directory
- Reinstall: `pip install -r requirements.txt`
- Check Python version: `python --version` (needs 3.10+)

## Testing Individual Components

### Test authentication:
```python
from mcp_revit_server.aps_client.auth import APSAuthClient
import os
import asyncio

client = APSAuthClient(
    os.getenv("APS_CLIENT_ID"),
    os.getenv("APS_CLIENT_SECRET")
)

async def test():
    token = await client.get_token()
    print(f"Token: {token[:20]}...")

asyncio.run(test())
```

### Test metal building tools:
```python
from mcp_revit_server.tools.metal_building import MetalBuildingTools
from mcp_revit_server.aps_client.design_automation import DesignAutomationClient
from mcp_revit_server.aps_client.auth import APSAuthClient
import os
import asyncio

auth = APSAuthClient(
    os.getenv("APS_CLIENT_ID"),
    os.getenv("APS_CLIENT_SECRET")
)
da = DesignAutomationClient(auth)
tools = MetalBuildingTools(da)

async def test():
    result = await tools.create_building(
        width=50, length=120, eave_height=16,
        roof_slope="1:12", roof_panel_type="26ga PBR",
        wall_panel_type="26ga PBR", bay_spacing=25,
        collateral_load=20, wind_speed=115,
        snow_load=25, seismic_category="B",
        building_code="IBC 2021"
    )
    print(f"Created model: {result['model_id']}")

asyncio.run(test())
```

## Learning Resources

- **MCP Basics**: https://modelcontextprotocol.io/quickstart
- **APS Getting Started**: https://aps.autodesk.com/en/docs/oauth/v2/tutorials/get-3-legged-token/
- **Design Automation**: https://aps.autodesk.com/en/docs/design-automation/v3/tutorials/revit/

## Get Help

- Review server logs in the MCP Inspector
- Check `server.py` for tool definitions
- Read `tools/metal_building.py` for implementation
- Open an issue if you find bugs

## Example Prompts for Claude

Once connected, try these:

**Simple building:**
> "Create a 40x80 metal building with 14 foot walls"

**Detailed spec:**
> "I need a 60x150 clear span building, 20' eaves, 2:12 roof, 26ga PBR roof and walls, designed for 120 mph wind and 30 psf snow"

**Modifications:**
> "Add two 12x14 overhead doors to the front wall, one at each end"

**Export:**
> "Export PDF drawings for the framing plan and elevations"

**Material list:**
> "Give me a material takeoff with quantities"

Have fun building! 🏗️
