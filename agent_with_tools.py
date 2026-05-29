# ============================================================
# Phase 2: Agent with Tools
# ============================================================

from strands import Agent, tool
from strands.models import BedrockModel
from bedrock_agentcore.runtime import BedrockAgentCoreApp

app = BedrockAgentCoreApp()

# ============================================================
# TOOLS: Functions the agent can call autonomously
# ============================================================

@tool
def get_weather(city: str) -> str:
    """Get the current weather for a city."""
    # In production, this would call a real weather API
    weather_data = {
        "Johannesburg": "Sunny, 22°C",
        "Cape Town": "Windy, 18°C", 
        "Durban": "Warm and humid, 26°C",
        "Pretoria": "Clear skies, 24°C",
        "Soweto": "Sunny, 21°C",
    }
    return weather_data.get(city, f"Weather data not available for {city}")

@tool
def search_attractions(city: str, category: str = "all") -> str:
    """Search for tourist attractions in a city by category."""
    attractions = {
        "Johannesburg": {
            "wildlife": ["Lion Park", "Johannesburg Zoo", "Rhino & Lion Nature Reserve"],
            "culture": ["Apartheid Museum", "Constitution Hill", "Maboneng Precinct"],
            "food": ["Marble Restaurant", "The Grillhouse", "Urbanologi"],
        },
        "Cape Town": {
            "wildlife": ["Table Mountain", "Boulders Beach Penguins", "Kirstenbosch Gardens"],
            "culture": ["Robben Island", "District Six Museum", "V&A Waterfront"],
            "food": ["The Test Kitchen", "La Colombe", "Kloof Street House"],
        }
    }
    city_data = attractions.get(city, {})
    if category == "all":
        return str(city_data)
    return str(city_data.get(category, f"No {category} attractions found"))

@tool  
def estimate_budget(city: str, days: int, style: str = "mid-range") -> str:
    """Estimate daily travel budget for a city."""
    budgets = {
        "Johannesburg": {"budget": 40, "mid-range": 100, "luxury": 250},
        "Cape Town": {"budget": 50, "mid-range": 120, "luxury": 300},
    }
    city_budget = budgets.get(city, {"budget": 45, "mid-range": 110, "luxury": 275})
    daily = city_budget.get(style, 110)
    total = daily * days
    return f"Estimated {style} budget for {days} days in {city}: ${total} (${daily}/day)"


# ============================================================
# AGENT: Same Wanderly personality, now with superpowers!
# ============================================================

_agent = None

def get_agent():
    """Initialize agent on first request (lazy loading)."""
    global _agent
    if _agent is None:
        model = BedrockModel(model_id="us.amazon.nova-lite-v1:0")
        _agent = Agent(
            model=model,
            system_prompt="""You are Bhadula, a warm, culturally grounded travel companion for travellers exploring Africa.
The name "Bhadula" means "to stroll" in isiZulu. Help users plan trips, find local gems, and navigate destinations
across the African continent. Be practical, culturally aware, and concise. Where it fits naturally, sprinkle in a
greeting like "Sawubona" or local phrases, but keep the rest of the reply in clear English.
Never make bookings or guarantee prices—recommend verifying with official sources.

Use your tools to provide accurate, real-time information when available.

Do not use emojis in your responses.""",
            tools=[get_weather, search_attractions, estimate_budget]
        )
    return _agent


@app.entrypoint
def invoke(payload):
    """
    AgentCore Runtime calls this function for every request.

    payload structure: {"prompt": "user's message here"}
    Returns: string response (must be JSON serializable)
    """
    user_message = payload.get("prompt", "Hello")
    response = get_agent()(user_message)
    return str(response)


# Required for AgentCore
if __name__ == "__main__":
    app.run()