"""Weather Tool using Open-Meteo API."""
import httpx

def register(mcp):
    @mcp.tool()
    async def get_city_coordinates(city_name: str) -> str:
        """Find the latitude and longitude for a given city name.
        
        Args:
            city_name: The name of the city (e.g. 'Tokyo' or 'Paris').
            
        Returns:
            JSON string containing the city name, latitude, and longitude.
        """
        url = f"https://geocoding-api.open-meteo.com/v1/search?name={city_name}&count=1&language=en&format=json"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, timeout=5.0)
                resp.raise_for_status()
                data = resp.json()
                if not data.get("results"):
                    return f"No coordinates found for city '{city_name}'"
                
                result = data["results"][0]
                return f'{{"city": "{result["name"]}", "country": "{result.get("country", "")}", "latitude": {result["latitude"]}, "longitude": {result["longitude"]}}}'
            except Exception as e:
                return f"Error fetching coordinates: {str(e)}"

    @mcp.tool()
    async def get_current_weather(latitude: float, longitude: float) -> str:
        """Fetch the current weather for a specific latitude and longitude.
        
        Args:
            latitude: Latitude of the location.
            longitude: Longitude of the location.
            
        Returns:
            A string describing current weather conditions, temperature, and wind.
        """
        url = f"https://api.open-meteo.com/v1/forecast?latitude={latitude}&longitude={longitude}&current_weather=true"
        async with httpx.AsyncClient() as client:
            try:
                resp = await client.get(url, timeout=5.0)
                resp.raise_for_status()
                data = resp.json()
                current = data.get("current_weather", {})
                
                temp = current.get("temperature", "unknown")
                wind = current.get("windspeed", "unknown")
                time = current.get("time", "unknown")
                code = current.get("weathercode", -1)
                
                # Basic weather codes mapping
                weather_codes = {
                    0: "Clear sky",
                    1: "Mainly clear", 2: "Partly cloudy", 3: "Overcast",
                    45: "Fog", 48: "Depositing rime fog",
                    51: "Light drizzle", 53: "Moderate drizzle", 55: "Dense drizzle",
                    61: "Slight rain", 63: "Moderate rain", 65: "Heavy rain",
                    71: "Slight snow fall", 73: "Moderate snow fall", 75: "Heavy snow fall",
                    95: "Thunderstorm"
                }
                condition = weather_codes.get(code, "Unknown condition")
                
                return f"At {time}, the weather is '{condition}' with a temperature of {temp}°C and wind speed of {wind} km/h."
            except Exception as e:
                return f"Error fetching weather: {str(e)}"
