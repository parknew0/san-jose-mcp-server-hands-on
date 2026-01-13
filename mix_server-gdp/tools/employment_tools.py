# tools/employment_tools.py

import asyncio
import httpx
from typing import Any, Dict
from server import mcp


@mcp.tool()
async def get_employment_by_sector(country: str, year: int) -> Dict[str, Any]:
    """
    Return sector-wise employment data for a given country and year.

    Queries World Bank data for employment distribution across:
    - Agriculture sector (% of total employment)
    - Industry sector (% of total employment)
    - Services sector (% of total employment)

    Args:
        country: ISO 2- or 3-letter code (e.g., 'US' or 'USA', 'IN' or 'IND').
        year: Four-digit year (>=1960).

    Returns:
        JSON dict with country name/code, year, and employment percentages for each sector.
        If no value is found for any sector, returns a message indicating missing data.
    """
    if not (2 <= len(country.strip()) <= 3):
        return {"error": "country must be ISO-2 or ISO-3 code (e.g., 'US' or 'USA')."}
    if not (1960 <= int(year) <= 2100):
        return {"error": "year must be between 1960 and 2100."}

    code = country.strip().upper()

    # World Bank indicators for employment by sector
    indicators = {
        "agriculture": "SL.AGR.EMPL.ZS",  # Employment in agriculture (% of total employment)
        "industry": "SL.IND.EMPL.ZS",      # Employment in industry (% of total employment)
        "services": "SL.SRV.EMPL.ZS"       # Employment in services (% of total employment)
    }

    result = {
        "country": None,
        "countryCode": code,
        "year": int(year),
        "source": "World Bank Open Data",
        "employment": {}
    }

    async with httpx.AsyncClient(headers={"User-Agent": "mcp-worldbank-employment/1.0"}) as client:
        # Query each sector's employment data
        for sector, indicator in indicators.items():
            url = (
                f"https://api.worldbank.org/v2/country/{code}"
                f"/indicator/{indicator}?date={year}:{year}&format=json"
            )

            try:
                resp = await client.get(url, timeout=20.0)

                if resp.status_code != 200:
                    result["employment"][sector] = {
                        "error": f"HTTP {resp.status_code}",
                        "indicator": indicator
                    }
                    continue

                data = resp.json()
                records = data[1] if isinstance(data, list) and len(data) > 1 and isinstance(data[1], list) else []
                entry = records[0] if records else None

                if not entry or entry.get("value") in (None,):
                    result["employment"][sector] = {
                        "message": f"No data available for {year}",
                        "indicator": indicator,
                        "value": None
                    }
                else:
                    # Set country name from the first valid response
                    if result["country"] is None:
                        result["country"] = (entry.get("country") or {}).get("value", code)

                    result["employment"][sector] = {
                        "indicator": indicator,
                        "indicatorName": (entry.get("indicator") or {}).get(
                            "value", f"Employment in {sector} (% of total employment)"
                        ),
                        "value": entry.get("value"),
                        "unit": "% of total employment"
                    }

            except Exception as e:
                result["employment"][sector] = {
                    "error": str(e),
                    "indicator": indicator
                }

    # If country name wasn't set from any response, use the code
    if result["country"] is None:
        result["country"] = code

    return result
