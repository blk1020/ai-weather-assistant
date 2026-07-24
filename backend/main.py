from fastapi import FastAPI
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import os

from dotenv import load_dotenv
from langchain.agents import create_agent
from langchain_openai import ChatOpenAI
from langchain_tavily import TavilySearch
import requests
from langchain.tools import tool

load_dotenv()
api_key = os.getenv("OPENWEATHER_API_KEY")

print("OpenWeather configured:", bool(api_key))
print("OpenWeather key length:", len(api_key) if api_key else 0)

 
app = FastAPI(
    title="AI Weather Assistant"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

class WeatherRequest(BaseModel):
    question: str

# LLM — brain of our agent
llm = ChatOpenAI(
    model="gpt-5-mini",
    temperature=0,
)

# Real-world web search tool
search_tool = TavilySearch(
    max_results=3,
)


@tool
def get_current_weather(city: str) -> str:
    """Get the current weather for a city."""

    api_key = os.getenv("OPENWEATHER_API_KEY")

    url = "https://api.openweathermap.org/data/2.5/weather"

    params = {
        "q": city,
        "appid": api_key,
        "units": "metric",
    }

    response = requests.get(
        url,
        params=params,
        timeout=10,
    )

    response.raise_for_status()

    data = response.json()

    temperature = data["main"]["temp"]
    feels_like = data["main"]["feels_like"]
    humidity = data["main"]["humidity"]
    condition = data["weather"][0]["description"]
    wind_speed = data["wind"]["speed"]

    return (
        f"City: {city}\n"
        f"Temperature: {temperature}°C\n"
        f"Feels like: {feels_like}°C\n"
        f"Condition: {condition}\n"
        f"Humidity: {humidity}%\n"
        f"Wind speed: {wind_speed} m/s"
    )

# Create the weather agent
agent = create_agent(
    model=llm,
    tools=[search_tool, get_current_weather],
    system_prompt="""
    You are a weather assistant.

    TOOL ROUTING RULES:

    1. If the user asks for CURRENT WEATHER,
       temperature, humidity, wind, or current conditions:
       use get_current_weather.

    2. If the user asks for WEATHER NEWS,
       alerts, storms, cyclones, warnings, or recent events:
       use tavily_search only.
       Do NOT call get_current_weather.

    3. Do not call multiple tools when one tool
       can answer the question.

    4. Use the minimum number of tool calls necessary.

    5. After obtaining sufficient information,
       answer immediately without additional searches.

    Keep responses concise and easy to understand.
    """
)
 


@app.get("/")
def home():
    return {
        "message": "AI Weather Assistant API is running"
    }


@app.post("/api/weather")
def weather(request: WeatherRequest):

    response = agent.invoke({
        "messages": [
            {
                "role": "user",
                "content": request.question
            }
        ]
    })

    final_answer = response["messages"][-1].content

    return {
        "answer": final_answer
    }