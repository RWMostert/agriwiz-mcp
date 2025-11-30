#!/usr/bin/env python3
"""
Agriwiz MCP Server
A Model Context Protocol server for accessing the Agriwiz API.
"""

import asyncio
import json
import os
import sys
from typing import Any, Dict, Optional, List
from datetime import datetime, timedelta

try:
    import httpx
except ImportError:
    print("Error: httpx is required. Install it with: pip install httpx", file=sys.stderr)
    sys.exit(1)

try:
    from dotenv import load_dotenv
    load_dotenv()  # Load environment variables from .env file
except ImportError:
    # python-dotenv is optional, continue without it
    pass


# Base URL for Agriwiz API (can be overridden via AGRIWIZ_BASE_URL env var)
DEFAULT_BASE_URL = "https://apiext.agriwiz.net"

# Maximum size of response before summarization (in characters)
MAX_RESPONSE_SIZE = 50000  # ~50KB of text

# Maximum number of items to show in arrays before truncating
MAX_ARRAY_ITEMS = 10


def filter_by_date_range(data: Any, start_date: Optional[str] = None, end_date: Optional[str] = None, date_field: str = "Date") -> Any:
    """
    Filter data by date range. Works with both lists and dicts.
    Dates can be in various formats (ISO, YYYY-MM-DD, etc.)
    """
    if not start_date and not end_date:
        return data

    # Parse dates
    start_dt = None
    end_dt = None

    if start_date:
        try:
            start_dt = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
        except:
            try:
                start_dt = datetime.strptime(start_date, "%Y-%m-%d")
            except:
                pass  # Invalid date format, skip filtering

    if end_date:
        try:
            end_dt = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
        except:
            try:
                end_dt = datetime.strptime(end_date, "%Y-%m-%d")
                # Set to end of day
                end_dt = end_dt.replace(hour=23, minute=59, second=59)
            except:
                pass  # Invalid date format, skip filtering

    if not start_dt and not end_dt:
        return data  # No valid dates to filter by

    # Filter based on data type
    if isinstance(data, list):
        filtered = []
        for item in data:
            if not isinstance(item, dict):
                filtered.append(item)  # Can't filter non-dict items
                continue

            # Try to find date field (case insensitive)
            item_date = None
            for key in item.keys():
                if key.lower() in [date_field.lower(), 'date', 'datetime', 'timestamp', 'time']:
                    try:
                        date_str = item[key]
                        if isinstance(date_str, str):
                            try:
                                item_date = datetime.fromisoformat(date_str.replace('Z', '+00:00'))
                            except:
                                try:
                                    item_date = datetime.strptime(date_str, "%Y-%m-%d")
                                except:
                                    pass
                        break
                    except:
                        pass

            if item_date:
                # Check if item is within date range
                if start_dt and item_date < start_dt:
                    continue
                if end_dt and item_date > end_dt:
                    continue

            filtered.append(item)

        return filtered

    return data  # Can't filter non-list data


def summarize_large_response(data: Any, max_size: int = MAX_RESPONSE_SIZE) -> Dict[str, Any]:
    """
    Summarize large API responses to prevent context overflow.
    Returns a dict with summary statistics and truncated data.
    """
    # Convert to JSON to measure size
    json_str = json.dumps(data, indent=2)

    if len(json_str) <= max_size:
        # Response is small enough, return as-is
        return {
            "full_data": data,
            "truncated": False,
        }

    # Response is too large, create a summary
    summary = {
        "truncated": True,
        "original_size_bytes": len(json_str),
        "original_size_kb": round(len(json_str) / 1024, 2),
    }

    if isinstance(data, dict):
        summary["type"] = "object"
        summary["keys"] = list(data.keys())
        summary["key_count"] = len(data)

        # Provide sample of data structure
        sample_data = {}
        for key in list(data.keys())[:5]:  # Show first 5 keys
            value = data[key]
            if isinstance(value, list):
                sample_data[key] = {
                    "_type": "array",
                    "_length": len(value),
                    "_sample": value[:3] if len(value) > 0 else []
                }
            elif isinstance(value, dict):
                sample_data[key] = {
                    "_type": "object",
                    "_keys": list(value.keys())[:10]
                }
            else:
                sample_data[key] = value

        summary["sample_data"] = sample_data

    elif isinstance(data, list):
        summary["type"] = "array"
        summary["total_items"] = len(data)

        # Show first few items
        summary["first_items"] = data[:MAX_ARRAY_ITEMS]
        summary["last_items"] = data[-3:] if len(data) > MAX_ARRAY_ITEMS else []

        # Analyze structure of first item
        if len(data) > 0 and isinstance(data[0], dict):
            summary["item_structure"] = {
                "keys": list(data[0].keys()),
                "sample_values": {k: type(v).__name__ for k, v in list(data[0].items())[:10]}
            }

    else:
        summary["type"] = type(data).__name__
        summary["preview"] = str(data)[:1000]

    return summary


class AgriwizMCPServer:
    """MCP Server for Agriwiz API using stdio transport."""
    
    def __init__(self):
        self.api_password: Optional[str] = os.getenv("AGRIWIZ_API_PASSWORD")
        self.client_id: Optional[str] = os.getenv("AGRIWIZ_CLIENT_ID")
        self.farm_id: Optional[str] = os.getenv("AGRIWIZ_FARM_ID")
        self.base_url: str = os.getenv("AGRIWIZ_BASE_URL", DEFAULT_BASE_URL)
        # Ensure base URL doesn't have trailing slash
        if self.base_url.endswith("/"):
            self.base_url = self.base_url.rstrip("/")
        # Add /api if not present (for backward compatibility)
        if not self.base_url.endswith("/api"):
            self.base_url = f"{self.base_url}/api"
    
    async def _make_request(self, endpoint: str, params: Optional[Dict[str, Any]] = None, password_param: str = "apiPassword") -> Dict[str, Any]:
        """Make HTTP request to Agriwiz API."""
        if not self.api_password:
            raise ValueError("AGRIWIZ_API_PASSWORD environment variable is not set")
        
        url = f"{self.base_url}/{endpoint}"
        query_params = {password_param: self.api_password}
        if params:
            query_params.update(params)
        
        async with httpx.AsyncClient(timeout=30.0) as client:
            response = await client.get(url, params=query_params)
            response.raise_for_status()
            
            # Try to parse as JSON, fallback to text
            try:
                return response.json()
            except json.JSONDecodeError:
                # If it's CSV or other format, return as text
                return {"content": response.text, "content_type": response.headers.get("content-type", "text/plain")}
    
    def _send_response(self, id: Optional[int], result: Any = None, error: Optional[Dict] = None):
        """Send JSON-RPC response."""
        response = {
            "jsonrpc": "2.0",
        }
        if id is not None:
            response["id"] = id
        if error:
            response["error"] = error
        else:
            response["result"] = result
        
        print(json.dumps(response), flush=True)
    
    def _send_notification(self, method: str, params: Optional[Dict] = None):
        """Send JSON-RPC notification."""
        notification = {
            "jsonrpc": "2.0",
            "method": method,
        }
        if params:
            notification["params"] = params
        
        print(json.dumps(notification), flush=True)
    
    async def handle_initialize(self, params: Dict) -> Dict:
        """Handle initialize request."""
        return {
            "protocolVersion": "2024-11-05",
            "capabilities": {
                "tools": {},
                "resources": {},
            },
            "serverInfo": {
                "name": "agriwiz-mcp-server",
                "version": "1.0.0",
            },
        }
    
    async def handle_tools_list(self) -> Dict:
        """Handle tools/list request."""
        return {
            "tools": [
                {
                    "name": "get_farm_field_info",
                    "description": "Get basic client, field and farm information including tank mix info. Returns data down to field level with client/account info, farm info (name, lat/long, altitude, timezone), field info (lat/long, area, borders in GeoJSON), and fertilizer tank mixes by field.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
                {
                    "name": "get_fertilizer_recommendations",
                    "description": "Get fertilizer and element recommendations based on irrigation schedule using historic climate data at weekly resolution. Returns CSV data with farm, field, season data, fertilizer recommendations, elemental recommendations, and expected irrigation EC.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
                {
                    "name": "get_weather_forecast_by_hour",
                    "description": "Get weather forecast data by hour by farm in local and UTC time. Note: The API returns all historical data, but you can filter by date range to reduce response size.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "startDate": {
                                "type": "string",
                                "description": "Optional: Filter results to show only data from this date onwards (YYYY-MM-DD or ISO format)",
                            },
                            "endDate": {
                                "type": "string",
                                "description": "Optional: Filter results to show only data up to this date (YYYY-MM-DD or ISO format)",
                            },
                        },
                        "required": [],
                    },
                },
                {
                    "name": "get_climate_by_day",
                    "description": "Get weather forecast/history summarized by day for a farm. Note: The API returns all historical data, but you can filter by date range to reduce response size.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "farmId": {
                                "type": "integer",
                                "description": "Farm ID to get climate data for",
                            },
                            "startDate": {
                                "type": "string",
                                "description": "Optional: Filter results to show only data from this date onwards (YYYY-MM-DD or ISO format)",
                            },
                            "endDate": {
                                "type": "string",
                                "description": "Optional: Filter results to show only data up to this date (YYYY-MM-DD or ISO format)",
                            },
                        },
                        "required": [],
                    },
                },
                {
                    "name": "get_user_detail",
                    "description": "Get user detail information from Agriwiz.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
                {
                    "name": "get_tank_mix_selection",
                    "description": "Get fertilizer tank mix selection details.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {},
                        "required": [],
                    },
                },
                {
                    "name": "get_nutrients_by_fertigation",
                    "description": "Get element, fertilizer, and irrigation recommendations with quantity of element and fertilizer applied per cubic meter of irrigation water per irrigation period. Combines logged irrigation recommendations with logged fertilizer tank compositions. Use relatively small timeframes to prevent API timeouts.",
                    "inputSchema": {
                        "type": "object",
                        "properties": {
                            "startDate": {
                                "type": "string",
                                "description": "Start date for the period (ISO format or YYYY-MM-DD)",
                            },
                            "endDate": {
                                "type": "string",
                                "description": "End date for the period (ISO format or YYYY-MM-DD)",
                            },
                            "fieldId": {
                                "type": "integer",
                                "description": "Optional field ID to filter by",
                            },
                        },
                        "required": ["startDate", "endDate"],
                    },
                },
            ],
        }
    
    def _format_response(self, result: Any, tool_name: str) -> Dict:
        """Format API response with automatic summarization for large payloads."""
        # Summarize the response if it's too large
        summarized = summarize_large_response(result)

        if summarized["truncated"]:
            # Response was too large, return summary
            response_text = f"""**Response truncated due to size ({summarized['original_size_kb']} KB)**

Data type: {summarized.get('type', 'unknown')}
"""
            if summarized.get('type') == 'array':
                response_text += f"Total items: {summarized['total_items']}\n\n"
                response_text += f"**First {len(summarized['first_items'])} items:**\n"
                response_text += json.dumps(summarized['first_items'], indent=2)

                if summarized.get('item_structure'):
                    response_text += f"\n\n**Item structure (keys):** {', '.join(summarized['item_structure']['keys'])}"

                response_text += f"\n\n**Note:** Showing {len(summarized['first_items'])} of {summarized['total_items']} items. "
                response_text += "If you need specific data, consider:\n"
                response_text += "- Filtering by date range (use smaller timeframes)\n"
                response_text += "- Filtering by specific field ID\n"
                response_text += "- Asking for specific fields/properties from the data"

            elif summarized.get('type') == 'object':
                response_text += f"Keys: {', '.join(summarized['keys'])}\n\n"
                response_text += "**Sample data (first 5 keys):**\n"
                response_text += json.dumps(summarized['sample_data'], indent=2)

                response_text += f"\n\n**Available keys:** {', '.join(summarized['keys'])}"
                response_text += "\n\nTo see full data for specific keys, please ask for them individually."

            else:
                response_text += json.dumps(summarized, indent=2)

            return {
                "content": [{
                    "type": "text",
                    "text": response_text,
                }],
            }
        else:
            # Response is small enough to return in full
            return {
                "content": [{
                    "type": "text",
                    "text": json.dumps(summarized["full_data"], indent=2) if isinstance(summarized["full_data"], (dict, list)) else str(summarized["full_data"]),
                }],
            }

    async def handle_tools_call(self, name: str, arguments: Dict) -> Dict:
        """Handle tools/call request."""
        try:
            if name == "get_farm_field_info":
                # FarmFieldInfo requires clientId parameter
                params = {}
                if self.client_id:
                    params["clientId"] = self.client_id
                elif arguments.get("clientId"):
                    params["clientId"] = arguments.get("clientId")
                else:
                    raise ValueError("clientId is required. Set AGRIWIZ_CLIENT_ID in .env or pass as argument.")

                result = await self._make_request("FarmFieldInfo", params)
                return self._format_response(result, name)
            
            elif name == "get_fertilizer_recommendations":
                # FertRecPerFieldPerHaPerWeek may need clientId
                params = {}
                if self.client_id:
                    params["clientId"] = self.client_id
                if self.farm_id:
                    params["farmId"] = self.farm_id

                # Use longer timeout for this endpoint as it may take time
                url = f"{self.base_url}/FertRecPerFieldPerHaPerWeek"
                query_params = {"apiPassword": self.api_password}
                query_params.update(params)

                async with httpx.AsyncClient(timeout=60.0) as client:
                    response = await client.get(url, params=query_params)
                    response.raise_for_status()

                    try:
                        result = response.json()
                    except json.JSONDecodeError:
                        result = {"content": response.text, "content_type": response.headers.get("content-type", "text/plain")}

                return self._format_response(result, name)

            elif name == "get_weather_forecast_by_hour":
                # WeatherForcastByHrByUser requires clientId
                params = {}
                if self.client_id:
                    params["clientId"] = self.client_id
                elif arguments.get("clientId"):
                    params["clientId"] = arguments.get("clientId")
                else:
                    raise ValueError("clientId is required. Set AGRIWIZ_CLIENT_ID in .env or pass as argument.")

                result = await self._make_request("WeatherForcastByHrByUser", params)

                # Apply client-side date filtering if requested
                start_date = arguments.get("startDate")
                end_date = arguments.get("endDate")
                if start_date or end_date:
                    result = filter_by_date_range(result, start_date, end_date)

                return self._format_response(result, name)

            elif name == "get_climate_by_day":
                # ClimateByDayForFarm may need clientId instead of farmId
                params = {}
                if self.client_id:
                    params["clientId"] = self.client_id
                farm_id = arguments.get("farmId") or self.farm_id
                if farm_id:
                    params["farmId"] = farm_id

                if not params:
                    raise ValueError("Either clientId or farmId is required. Set AGRIWIZ_CLIENT_ID or AGRIWIZ_FARM_ID in .env or pass as argument.")

                # Note: This endpoint uses "ApiPassword" with capital A
                result = await self._make_request("ClimateByDayForFarm", params, password_param="ApiPassword")

                # Apply client-side date filtering if requested
                start_date = arguments.get("startDate")
                end_date = arguments.get("endDate")
                if start_date or end_date:
                    result = filter_by_date_range(result, start_date, end_date)

                return self._format_response(result, name)

            elif name == "get_user_detail":
                result = await self._make_request("UserDetail")
                return self._format_response(result, name)

            elif name == "get_tank_mix_selection":
                # TankMixSelection requires clientId
                params = {}
                if self.client_id:
                    params["clientId"] = self.client_id
                elif arguments.get("clientId"):
                    params["clientId"] = arguments.get("clientId")
                else:
                    raise ValueError("clientId is required. Set AGRIWIZ_CLIENT_ID in .env or pass as argument.")

                result = await self._make_request("TankMixSelection", params)
                return self._format_response(result, name)

            elif name == "get_nutrients_by_fertigation":
                start_date = arguments.get("startDate")
                end_date = arguments.get("endDate")
                field_id = arguments.get("fieldId")

                if not start_date or not end_date:
                    raise ValueError("startDate and endDate are required")

                params = {
                    "startDate": start_date,
                    "endDate": end_date,
                }
                if field_id:
                    params["fieldId"] = field_id

                result = await self._make_request("NutrientsByFertigationRec", params)
                return self._format_response(result, name)
            
            else:
                raise ValueError(f"Unknown tool: {name}")
        
        except httpx.HTTPStatusError as e:
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"HTTP Error: {e.response.status_code} - {e.response.text}",
                    }
                ],
                "isError": True,
            }
        except Exception as e:
            return {
                "content": [
                    {
                        "type": "text",
                        "text": f"Error: {str(e)}",
                    }
                ],
                "isError": True,
            }
    
    async def run(self):
        """Run the MCP server, reading from stdin and writing to stdout."""
        initialized = False
        
        while True:
            try:
                line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
                if not line:
                    break
                
                line = line.strip()
                if not line:
                    continue
                
                try:
                    request = json.loads(line)
                except json.JSONDecodeError:
                    self._send_response(None, error={
                        "code": -32700,
                        "message": "Parse error",
                    })
                    continue
                
                method = request.get("method")
                params = request.get("params", {})
                request_id = request.get("id")
                
                if method == "initialize":
                    if initialized:
                        self._send_response(request_id, error={
                            "code": -32000,
                            "message": "Server already initialized",
                        })
                    else:
                        result = await self.handle_initialize(params)
                        self._send_response(request_id, result)
                        initialized = True
                
                elif method == "tools/list":
                    if not initialized:
                        self._send_response(request_id, error={
                            "code": -32002,
                            "message": "Server not initialized",
                        })
                    else:
                        result = await self.handle_tools_list()
                        self._send_response(request_id, result)
                
                elif method == "tools/call":
                    if not initialized:
                        self._send_response(request_id, error={
                            "code": -32002,
                            "message": "Server not initialized",
                        })
                    else:
                        tool_name = params.get("name")
                        arguments = params.get("arguments", {})
                        result = await self.handle_tools_call(tool_name, arguments)
                        self._send_response(request_id, result)
                
                elif method == "notifications/initialized":
                    # No response needed for notifications
                    pass
                
                else:
                    self._send_response(request_id, error={
                        "code": -32601,
                        "message": f"Method not found: {method}",
                    })
            
            except Exception as e:
                self._send_response(None, error={
                    "code": -32603,
                    "message": f"Internal error: {str(e)}",
                })


async def main():
    """Main entry point."""
    server = AgriwizMCPServer()
    await server.run()


if __name__ == "__main__":
    asyncio.run(main())

