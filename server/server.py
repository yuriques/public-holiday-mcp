import os
from typing import Any
import httpx
from fastmcp import FastMCP
from dotenv import load_dotenv

load_dotenv()

# initialise FastMCP server
mcp = FastMCP("public-holidays")

# Constants
ABSTRACT_API_URL = "https://holidays.abstractapi.com/v1/"
USER_AGENT = ""

async def make_request(url: str) -> dict[str, Any]:
    """
    Make an HTTP GET request to the specified URL and return the JSON response.
    """
    headers = {
        "User-Agent": USER_AGENT,
        "Accept": "application/geo+json"
    }
    async with httpx.AsyncClient() as client:
        try:
            response = await client.get(url, headers=headers, timeout=30.0)
            response.raise_for_status()
            return response.json()
        except Exception:
            return None
        
def format_holiday(holiday: dict) -> str:
    """Format an holiday into a readable string."""
    return f"""
Holiday: {holiday.get("name", "Unknown")}
Type: {holiday.get("type", "Unknown")}
Location: {holiday.get("location", "Unknown")}
Description: {holiday.get("description", "No description available")}
Date: {holiday.get("date", "Unknown")}
"""

@mcp.tool()
async def get_public_holidays(country: str) -> str:
    """
    Get public holidays for a specific country.
    
    Args:
        country (str): The country code (e.g., 'US', 'GB').
    
    Returns:
        str: A formatted string of public holidays.
    """
    API_KEY = os.getenv('API_KEY')

    url = f"{ABSTRACT_API_URL}?api_key={API_KEY}&country={country}&year=2025&day=2&month=6"
    data = await make_request(url)
    
    if not data:
        return "No data available or an error occurred."
    
    holidays = [format_holiday(holiday) for holiday in data]
    return "\n".join(holidays) if holidays else "No public holidays found."


if __name__ == "__main__":
    # Initialize and run the server
    mcp.run(transport='stdio')