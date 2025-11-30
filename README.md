# Agriwiz MCP Server

A Model Context Protocol (MCP) server for accessing the Agriwiz API. This server exposes Agriwiz agricultural data and recommendations as MCP tools that can be used by AI assistants.

## Features

The server provides the following tools:

1. **get_farm_field_info** - Get basic client, field, and farm information including tank mix info
2. **get_fertilizer_recommendations** - Get fertilizer and element recommendations based on irrigation schedule
3. **get_weather_forecast_by_hour** - Get weather forecast data by hour by farm
4. **get_climate_by_day** - Get weather forecast/history summarized by day for a farm
5. **get_user_detail** - Get user detail information
6. **get_tank_mix_selection** - Get fertilizer tank mix selection details
7. **get_nutrients_by_fertigation** - Get element, fertilizer, and irrigation recommendations with application details

## Quick Start (Recommended)

### For Claude Desktop Users

The easiest way to use this server is to install it directly from GitHub using npx. No cloning or Python setup required!

Add this to your Claude Desktop config file (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS, `%APPDATA%\Claude\claude_desktop_config.json` on Windows):

```json
{
  "mcpServers": {
    "agriwiz": {
      "command": "npx",
      "args": [
        "-y",
        "github:RWMostert/agriwiz-mcp"
      ],
      "env": {
        "AGRIWIZ_API_PASSWORD": "your_api_password_here",
        "AGRIWIZ_BASE_URL": "https://apiext.agriwiz.net",
        "AGRIWIZ_CLIENT_ID": "your_client_id",
        "AGRIWIZ_FARM_ID": "your_farm_id"
      }
    }
  }
}
```

That's it! Claude Desktop will automatically:
1. Download the server from GitHub
2. Install Python dependencies (httpx, python-dotenv)
3. Run the server with your credentials

### Prerequisites

- Node.js and npm (for npx)
- Python 3.10 or later

## Alternative Installation Methods

### Method 1: Direct npm installation from GitHub

```bash
npm install -g github:RWMostert/agriwiz-mcp
```

Then configure your MCP client:

```json
{
  "mcpServers": {
    "agriwiz": {
      "command": "agriwiz-mcp-server",
      "env": {
        "AGRIWIZ_API_PASSWORD": "your_api_password_here",
        "AGRIWIZ_BASE_URL": "https://apiext.agriwiz.net",
        "AGRIWIZ_CLIENT_ID": "your_client_id",
        "AGRIWIZ_FARM_ID": "your_farm_id"
      }
    }
  }
}
```

### Method 2: Manual Python installation (for development)

1. Clone the repository:
```bash
git clone https://github.com/RWMostert/agriwiz-mcp.git
cd agriwiz-mcp
```

2. Install Python dependencies:
```bash
pip install -r requirements.txt
```

3. Configure with .env file:
```bash
# Create .env file
cat > .env << EOF
AGRIWIZ_API_PASSWORD=your_api_password_here
AGRIWIZ_BASE_URL=https://apiext.agriwiz.net
AGRIWIZ_CLIENT_ID=your_client_id
AGRIWIZ_FARM_ID=your_farm_id
EOF
```

4. Run the server:
```bash
python agriwiz_mcp_server.py
```

Or configure your MCP client to point to the script:

```json
{
  "mcpServers": {
    "agriwiz": {
      "command": "python",
      "args": ["/path/to/agriwiz-mcp/agriwiz_mcp_server.py"],
      "env": {
        "AGRIWIZ_API_PASSWORD": "your_api_password_here",
        "AGRIWIZ_BASE_URL": "https://apiext.agriwiz.net",
        "AGRIWIZ_CLIENT_ID": "your_client_id",
        "AGRIWIZ_FARM_ID": "your_farm_id"
      }
    }
  }
}
```

## API Endpoints

The server connects to the following Agriwiz API endpoints:

- `FarmFieldInfo` - Basic farm and field information
- `FertRecPerFieldPerHaPerWeek` - Fertilizer recommendations
- `WeatherForcastByHrByUser` - Hourly weather forecasts
- `ClimateByDayForFarm` - Daily climate data
- `UserDetail` - User information
- `TankMixSelection` - Tank mix details
- `NutrientsByFertigationRec` - Nutrient application data

All endpoints require an API password which should be set via the `AGRIWIZ_API_PASSWORD` environment variable.

## Tool Parameters

### get_climate_by_day
- `farmId` (required): Integer - Farm ID to get climate data for

### get_nutrients_by_fertigation
- `startDate` (required): String - Start date (ISO format or YYYY-MM-DD)
- `endDate` (required): String - End date (ISO format or YYYY-MM-DD)
- `fieldId` (optional): Integer - Field ID to filter by

## Development

The server implements the MCP protocol using:
- stdio transport (stdin/stdout)
- JSON-RPC 2.0 protocol
- Async HTTP requests using httpx

## License

This project is provided as-is for use with the Agriwiz API.

