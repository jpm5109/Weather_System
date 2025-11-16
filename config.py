"""
Configuration module for Weather AI System
Handles environment variables and application settings
"""

import os
from dotenv import load_dotenv
from pathlib import Path

# Load environment variables from .env file
load_dotenv()

class Config:
    """Application configuration"""
    
    # API Keys
    WEATHERAPI_KEY = os.getenv('WEATHERAPI_KEY', '')
    GEMINI_API_KEY = os.getenv('GEMINI_API_KEY', '')
    # OpenAI (preferred) settings
    OPENAI_API_KEY = os.getenv('OPENAI_API_KEY', '')
    OPENAI_MODEL = os.getenv('OPENAI_MODEL', 'gpt-3.5-turbo')
    OPENAI_MAX_TOKENS = int(os.getenv('OPENAI_MAX_TOKENS', '1000'))
    
    # API Endpoints
    WEATHER_API_BASE_URL = "http://api.weatherapi.com/v1"
    
    # Application Settings
    DEFAULT_LOCATION = "Kolkata"
    FORECAST_DAYS = 7
    CACHE_TTL = 600  # Cache time-to-live in seconds (10 minutes)
    
    # Gemini AI Settings
    GEMINI_MODEL = "gemini-2.0-flash-exp"
    GEMINI_TEMPERATURE = 0.2
    GEMINI_MAX_TOKENS = 1000
    # General AI settings
    AI_MAX_RETRIES = int(os.getenv('AI_MAX_RETRIES', '2'))
    AI_BACKOFF_BASE = float(os.getenv('AI_BACKOFF_BASE', '1.0'))
    
    # Weather Alert Thresholds
    TEMP_ANOMALY_THRESHOLD = 5  # degrees Celsius
    WIND_SPEED_ALERT = 50  # km/h
    PRECIPITATION_ALERT = 50  # mm
    
    @staticmethod
    def validate():
        """Validate configuration"""
        errors = []
        
        if not Config.WEATHERAPI_KEY or Config.WEATHERAPI_KEY == 'your_weatherapi_key_here':
            errors.append("WEATHERAPI_KEY is not configured")
        # Warn if no AI key is configured (OpenAI preferred)
        if not (Config.OPENAI_API_KEY or Config.GEMINI_API_KEY):
            errors.append("No AI API key configured (OPENAI_API_KEY or GEMINI_API_KEY)")
        
        return errors
    
    @staticmethod
    def get_status():
        """Get configuration status"""
        return {
            "Weather API": "Configured" if Config.WEATHERAPI_KEY and Config.WEATHERAPI_KEY != 'your_weatherapi_key_here' else "Not Configured",
            "OpenAI": "Configured" if Config.OPENAI_API_KEY else "Not Configured",
            "Gemini AI": "Configured" if Config.GEMINI_API_KEY and Config.GEMINI_API_KEY != 'your_gemini_api_key_here' else "Not Configured"
        }
