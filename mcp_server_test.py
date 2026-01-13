# mcp_server_http.py  (official SDK style)
from mcp.server.fastmcp import FastMCP
from starlette.applications import Starlette
from starlette.routing import Mount
from typing import Literal
import random, uvicorn

mcp = FastMCP("MCP_Server_temp_forecast")

@mcp.tool()
def get_rain_forecast(location: str, day: Literal["today","tomorrow"]="today")->str:
    return f"There is a {random.randint(0,100)}% chance of rain in {location} {day}."

@mcp.tool()
def get_temperature(location: str, unit: Literal["C","F"]="C")->str:
    t = random.uniform(-10,35)
    if unit.upper()=="F": t=t*9/5+32; u="°F"
    else: u="°C"
    return f"The temperature in {location} is {t:.1f}{u}."

# expose the MCP Streamable HTTP app; endpoint will be /mcp/
app = Starlette(routes=[Mount("/", app=mcp.streamable_http_app())])

if __name__ == "__main__":
    uvicorn.run(app, host="127.0.0.1", port=1229, log_level="debug")
