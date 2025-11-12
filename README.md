# Ironrod API & MCP Server Suite

This repository contains multiple services for metal building automation and financial integration.

## Projects

### 1. QuickBooks Online API (`/`)

FastAPI backend for pulling financial reports from QuickBooks Online.

**Features:**
- OAuth2 authentication with QuickBooks
- Real-time revenue tracking
- Balance sheet and P&L report parsing
- React dashboard frontend

**Quick Start:**
```bash
pip install -r requirements.txt
cp .env.example .env
# Add your QuickBooks credentials to .env
python main.py
```

**Frontend:**
```bash
cd ironrod-frontend
npm install
npm start
```

### 2. MCP Revit Server (`/mcp_revit_server`)

Model Context Protocol (MCP) server that connects Claude AI to Revit through Autodesk Platform Services.

**Features:**
- Natural language control of Revit
- Metal building design automation
- Material takeoff generation
- Drawing export (PDF, DWG, DXF)
- Integration with APS Design Automation API

**Quick Start:**
```bash
cd mcp_revit_server
pip install -r requirements.txt
cp .env.example .env
# Add your APS credentials to .env
mcp dev server.py
```

See [mcp_revit_server/README.md](mcp_revit_server/README.md) for complete documentation.

## Repository Structure

```
ironrod_qbo_api/
├── main.py                    # QuickBooks API server
├── pull_reports.py            # QBO report utilities
├── get_qbo_tokens.py          # OAuth token management
├── requirements.txt           # QBO API dependencies
├── ironrod-frontend/          # React dashboard
│   ├── src/
│   └── package.json
└── mcp_revit_server/          # MCP Revit integration
    ├── server.py              # MCP server entry point
    ├── aps_client/            # Autodesk Platform Services client
    ├── tools/                 # Metal building tools
    ├── config/                # Configuration
    ├── README.md              # Full MCP documentation
    ├── QUICKSTART.md          # Quick setup guide
    └── requirements.txt       # MCP dependencies
```

## What is MCP?

Model Context Protocol (MCP) is Anthropic's standard for connecting AI assistants like Claude to external tools and data sources. Our MCP Revit Server allows Claude to:

- Understand natural language building requirements
- Create complete Revit models programmatically
- Modify existing designs based on conversation
- Export construction documents
- Calculate material quantities

**Example conversation:**
```
User: "Create a 50x120 metal building with 16' eaves and 1:12 roof"

Claude: [Uses create_metal_building_model tool]
        "I've created your building model..."

User: "Add two 12x14 overhead doors to the front"

Claude: [Uses add_door_opening tool]
        "Doors added. Would you like me to export drawings?"
```

## Prerequisites

### For QuickBooks API:
- Python 3.8+
- QuickBooks Online Developer account
- Node.js 16+ (for frontend)

### For MCP Revit Server:
- Python 3.10+
- Autodesk Platform Services account
- APS application with Design Automation API enabled

## Installation

See individual project READMEs:
- QuickBooks API: This file (above)
- MCP Revit Server: [mcp_revit_server/README.md](mcp_revit_server/README.md)

## Development Status

### QuickBooks API
✅ Production ready
- OAuth flow implemented
- Report parsing functional
- React dashboard working

### MCP Revit Server
🚧 Proof of concept
- MCP server structure complete
- Tool definitions ready
- Simulated responses working
- **Needs**: Actual Revit scripts and APS integration for production use

## Architecture

### QuickBooks Flow
```
React UI → FastAPI → QuickBooks Online API → Financial Reports
```

### MCP Revit Flow
```
User → Claude (with MCP) → MCP Server → APS Design Automation → Revit (Cloud)
```

## Key Technologies

- **Backend**: Python, FastAPI
- **Frontend**: React, Recharts
- **AI Integration**: Model Context Protocol (MCP)
- **BIM**: Autodesk Platform Services, Revit
- **Financial**: QuickBooks Online API

## Use Cases

1. **Financial Tracking** (QBO API)
   - Real-time revenue monitoring
   - Automated financial reporting
   - Dashboard visualization

2. **Design Automation** (MCP Revit)
   - Natural language building design
   - Automated model generation
   - Material quantity takeoff
   - Construction document production

## Environment Variables

### QuickBooks API (.env)
```
QBO_CLIENT_ID=your_qbo_client_id
QBO_CLIENT_SECRET=your_qbo_secret
QBO_REDIRECT_URI=http://localhost:8000/callback
QBO_REALM_ID=your_realm_id
```

### MCP Revit Server (mcp_revit_server/.env)
```
APS_CLIENT_ID=your_aps_client_id
APS_CLIENT_SECRET=your_aps_secret
LOG_LEVEL=INFO
MAX_CONCURRENT_JOBS=5
```

## Contributing

We welcome contributions! Areas of focus:

### MCP Revit Server
- [ ] Production APS Design Automation integration
- [ ] Revit add-in/script development
- [ ] Database backend for model storage
- [ ] Error handling and retry logic
- [ ] Unit and integration tests
- [ ] Additional building types beyond metal buildings

### QuickBooks API
- [ ] Additional report types
- [ ] Enhanced data visualization
- [ ] Export capabilities
- [ ] Multi-company support

## Resources

- [Model Context Protocol Documentation](https://modelcontextprotocol.io/)
- [Autodesk Platform Services](https://aps.autodesk.com/)
- [QuickBooks Online API](https://developer.intuit.com/app/developer/qbo/docs/get-started)
- [FastAPI Documentation](https://fastapi.tiangolo.com/)

## License

MIT

## Support

For questions or issues:
1. Check the relevant README file
2. Review example code and tests
3. Open an issue in this repository

## Roadmap

### Q1 2025
- [ ] Complete MCP Revit Server production integration
- [ ] Deploy Revit scripts to APS Design Automation
- [ ] Add database backend for model management
- [ ] Enhanced QuickBooks reporting

### Q2 2025
- [ ] Support for additional building types
- [ ] Mobile-responsive dashboard
- [ ] Real-time collaboration features
- [ ] Integration testing suite

## Team

Built by the Ironrod Steel team for modern metal building design and financial management.

---

**Quick Links:**
- [MCP Revit Server Documentation](mcp_revit_server/README.md)
- [MCP Quick Start Guide](mcp_revit_server/QUICKSTART.md)
- [Test MCP Server](mcp_revit_server/test_server.py)
