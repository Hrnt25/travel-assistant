from mcp.server.fastmcp import FastMCP
from typing import Dict, Any, List
import requests
from dotenv import load_dotenv
import os

# API reference: https://developers.amadeus.com/self-service/category/flights/api-doc/flight-offers-search/api-reference
# Full guide: https://developers.amadeus.com/self-service/apis-docs/guides/developer-guides/resources/flights/

load_dotenv()

AMADEUS_API_KEY = os.getenv("AMADEUS_API_KEY")
AMADEUS_API_SECRET = os.getenv("AMADEUS_API_SECRET")

mcp = FastMCP("FlightTools")

def get_access_token() -> str:
    """Get Amadeus OAuth2 access token."""
    r = requests.post("https://test.api.amadeus.com/v1/security/oauth2/token", data={
        "grant_type": "client_credentials",
        "client_id": AMADEUS_API_KEY,
        "client_secret": AMADEUS_API_SECRET,
    }, timeout=20)
    r.raise_for_status()
    return r.json()["access_token"]

@mcp.tool()
def search_flights(origin: str, destination: str, departure_date: str, adults: int = 1, max_results: int = 5) -> Dict[str, Any]:
    """Search for flights between two airports. Use IATA codes (e.g. WAW, BCN, LHR). Date format: YYYY-MM-DD"""
    token = get_access_token()
    r = requests.get("https://test.api.amadeus.com/v2/shopping/flight-offers",
        headers={"Authorization": f"Bearer {token}"},
        params={
            "originLocationCode": origin,
            "destinationLocationCode": destination,
            "departureDate": departure_date,
            "adults": adults,
            "max": max_results,
        },
        timeout=20
    )
    r.raise_for_status()
    offers = r.json().get("data", [])

    results: List[Dict[str, Any]] = []
    for offer in offers:
        itinerary = offer["itineraries"][0]
        segments = []
        for segment in itinerary["segments"]:
            segments.append({
                "from": segment["departure"]["iataCode"],
                "to": segment["arrival"]["iataCode"],
                "departure": segment["departure"]["at"],
                "arrival": segment["arrival"]["at"],
                "carrier": segment["carrierCode"],
                "flight_number": segment["carrierCode"] + segment["number"],
            })
        results.append({
            "price": offer["price"]["total"],
            "currency": offer["price"]["currency"],
            "duration": itinerary["duration"],
            "stops": len(segments) - 1,
            "segments": segments,
        })

    return {"origin": origin, "destination": destination, "date": departure_date, "flights": results}

if __name__ == "__main__":
    mcp.run()