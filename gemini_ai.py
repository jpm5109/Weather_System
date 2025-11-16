"""
AI Integration Module
Supports OpenAI (preferred) and Google Gemini as a fallback.
"""

from typing import Dict, List, Optional
import json
import re
import time
import logging
from config import Config

try:
    import openai
except Exception:
    openai = None

try:
    import google.generativeai as genai
except Exception:
    genai = None


class GeminiWeatherAnalyst:
    """AI-powered weather analyst.

    Prefers OpenAI when `OPENAI_API_KEY` is set, otherwise falls back to Gemini if available.
    The class name is kept for compatibility with the rest of the codebase.
    """

    def __init__(self):
        self.use_openai = bool(Config.OPENAI_API_KEY and openai is not None)
        if self.use_openai:
            openai.api_key = Config.OPENAI_API_KEY
            self.openai_model = getattr(Config, 'OPENAI_MODEL', 'gpt-3.5-turbo')

        self.use_gemini = False
        if genai is not None and Config.GEMINI_API_KEY:
            try:
                genai.configure(api_key=Config.GEMINI_API_KEY)
                self.gemini_model = genai.GenerativeModel(
                    model_name=Config.GEMINI_MODEL,
                    generation_config={
                        'temperature': Config.GEMINI_TEMPERATURE,
                        'max_output_tokens': Config.GEMINI_MAX_TOKENS,
                    }
                )
                self.use_gemini = True
            except Exception:
                self.gemini_model = None
        else:
            self.gemini_model = None

        self.ai_enabled = self.use_openai or self.use_gemini

    def analyze_current_weather(self, weather_data: Dict) -> str:
        if not self.ai_enabled or not weather_data:
            return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable AI insights."

        try:
            current = weather_data.get('current', {})
            location = weather_data.get('location', {})

            prompt = f"""You are a professional meteorologist analyzing current weather conditions.

Location: {location.get('name')}, {location.get('country')}
Local Time: {location.get('localtime')}

Current Conditions:
- Temperature: {current.get('temp_c')}°C (Feels like: {current.get('feelslike_c')}°C)
- Condition: {current.get('condition', {}).get('text')}
- Humidity: {current.get('humidity')}%
- Wind: {current.get('wind_kph')} km/h {current.get('wind_dir')}
- Pressure: {current.get('pressure_mb')} mb
- Visibility: {current.get('vis_km')} km
- UV Index: {current.get('uv')}
- Cloud Cover: {current.get('cloud')}%

Provide a professional weather analysis covering:
1. Current conditions summary
2. Comfort level and what to expect
3. Outdoor activity recommendations
4. Any weather concerns or advisories

Keep the analysis concise, practical, and professional (3-4 paragraphs maximum)."""

            response_or_msg = self._generate_with_retry(prompt)
            if isinstance(response_or_msg, str):
                return response_or_msg
            return getattr(response_or_msg, 'text', str(response_or_msg))

        except Exception as e:
            logging.exception("Unexpected error in analyze_current_weather")
            return f"Error generating AI analysis: {str(e)}"

    def analyze_forecast(self, forecast_data: Dict) -> str:
        if not self.ai_enabled or not forecast_data:
            return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable AI insights."

        try:
            forecast_days = forecast_data.get('forecast', {}).get('forecastday', [])
            location = forecast_data.get('location', {})

            forecast_summary = []
            for day in forecast_days[:7]:
                day_data = day.get('day', {})
                forecast_summary.append({
                    'date': day.get('date'),
                    'condition': day_data.get('condition', {}).get('text'),
                    'max_temp': day_data.get('maxtemp_c'),
                    'min_temp': day_data.get('mintemp_c'),
                    'precipitation': day_data.get('totalprecip_mm'),
                    'max_wind': day_data.get('maxwind_kph'),
                    'uv': day_data.get('uv')
                })

            prompt = f"""You are a professional meteorologist providing a comprehensive 7-day weather forecast analysis.

Location: {location.get('name')}, {location.get('country')}

7-Day Forecast:
{json.dumps(forecast_summary, indent=2)}

Provide a detailed forecast analysis covering:
1. Week overview and general weather trends
2. Key weather patterns and changes expected
3. Best days for outdoor activities
4. Days requiring weather precautions
5. Temperature trends and what they mean
6. Precipitation and wind patterns

Keep the analysis informative, actionable, and professional (4-5 paragraphs maximum)."""

            response_or_msg = self._generate_with_retry(prompt)
            if isinstance(response_or_msg, str):
                return response_or_msg
            return getattr(response_or_msg, 'text', str(response_or_msg))

        except Exception as e:
            logging.exception("Unexpected error in analyze_forecast")
            return f"Error generating forecast analysis: {str(e)}"

    def generate_weather_insights(self, weather_data: Dict, anomalies: List[Dict]) -> str:
        if not self.ai_enabled:
            return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable AI insights."

        try:
            current = weather_data.get('current', {})
            location = weather_data.get('location', {})

            anomaly_summary = "\n".join([
                f"- {a['type']}: {a['description']} (Severity: {a['severity']})"
                for a in anomalies
            ]) if anomalies else "No significant anomalies detected"

            prompt = f"""You are a weather intelligence analyst providing expert insights.

Location: {location.get('name')}, {location.get('country')}
Current Temperature: {current.get('temp_c')}°C
Current Condition: {current.get('condition', {}).get('text')}

Detected Weather Anomalies:
{anomaly_summary}

Provide expert weather insights covering:
1. Significance of current conditions
2. Analysis of detected anomalies
3. Potential impacts on daily activities
4. Recommendations and precautions
5. What to expect in the coming hours

Be concise, actionable, and focus on practical guidance (3-4 paragraphs)."""

            response_or_msg = self._generate_with_retry(prompt)
            if isinstance(response_or_msg, str):
                return response_or_msg
            return getattr(response_or_msg, 'text', str(response_or_msg))

        except Exception as e:
            logging.exception("Unexpected error in generate_weather_insights")
            return f"Error generating insights: {str(e)}"

    def get_activity_recommendations(self, weather_data: Dict) -> str:
        if not self.ai_enabled or not weather_data:
            return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable recommendations."

        try:
            current = weather_data.get('current', {})

            prompt = f"""Based on these current weather conditions, suggest 5 suitable activities:

Temperature: {current.get('temp_c')}°C
Condition: {current.get('condition', {}).get('text')}
Wind: {current.get('wind_kph')} km/h
UV Index: {current.get('uv')}
Humidity: {current.get('humidity')}%

Provide 5 specific, practical activity recommendations that are well-suited for these conditions.
Format: Brief activity name followed by 1-sentence explanation.
Mix indoor and outdoor suggestions based on conditions."""

            response_or_msg = self._generate_with_retry(prompt)
            if isinstance(response_or_msg, str):
                return response_or_msg
            return getattr(response_or_msg, 'text', str(response_or_msg))

        except Exception as e:
            logging.exception("Unexpected error in get_activity_recommendations")
            return f"Error generating recommendations: {str(e)}"

    def _parse_retry_seconds_from_error(self, err_str: str) -> Optional[float]:
        try:
            m = re.search(r"retry[_-]?after\s*[:=]?\s*([0-9]+)", err_str, re.IGNORECASE)
            if m:
                return float(m.group(1))
            m2 = re.search(r"Please retry in\s*([0-9]+\.?[0-9]*)s", err_str)
            if m2:
                return float(m2.group(1))
        except Exception:
            return None
        return None

    def _call_openai(self, prompt: str):
        messages = [{"role": "user", "content": prompt}]
        resp = openai.ChatCompletion.create(
            model=getattr(Config, 'OPENAI_MODEL', 'gpt-3.5-turbo'),
            messages=messages,
            max_tokens=getattr(Config, 'OPENAI_MAX_TOKENS', 1000),
            temperature=getattr(Config, 'GEMINI_TEMPERATURE', 0.2),
        )
        text = None
        if resp and hasattr(resp, 'choices') and len(resp.choices) > 0:
            choice = resp.choices[0]
            if hasattr(choice, 'message') and isinstance(choice.message, dict):
                text = choice.message.get('content')
            else:
                text = getattr(choice, 'text', None)

        if text is None:
            text = str(resp)

        class SimpleResp:
            def __init__(self, text):
                self.text = text

        return SimpleResp(text)

    def _generate_with_retry(self, prompt: str):
        if not self.ai_enabled:
            return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable AI insights."

        max_retries = getattr(Config, 'AI_MAX_RETRIES', 2)
        base_backoff = getattr(Config, 'AI_BACKOFF_BASE', 1.0)

        attempt = 0
        last_err_msg = None
        while attempt <= max_retries:
            try:
                if self.use_openai and openai is not None:
                    resp = self._call_openai(prompt)
                elif self.use_gemini and self.gemini_model is not None:
                    resp = self.gemini_model.generate_content(prompt)
                else:
                    return "AI not configured. Set OPENAI_API_KEY (preferred) or GEMINI_API_KEY to enable AI insights."
                return resp
            except Exception as e:
                attempt += 1
                err_str = str(e)
                logging.warning("AI generate failed (attempt %s/%s): %s", attempt, max_retries + 1, err_str)
                last_err_msg = err_str

                retry_secs = self._parse_retry_seconds_from_error(err_str)
                if retry_secs is not None:
                    wait = min(retry_secs, 60)
                else:
                    wait = base_backoff * (2 ** (attempt - 1))
                    wait = wait + (0.1 * wait)

                if attempt > max_retries:
                    if 'Quota exceeded' in err_str or 'generate_content_free_tier_requests' in err_str:
                        docs = 'https://ai.google.dev/gemini-api/docs/rate-limits'
                        billing = 'https://console.cloud.google.com/billing'
                        return (f"AI API quota/rate limit reached. The request failed with: {err_str}\n"
                                f"Please check your project quotas and billing. Gemini docs: {docs} . "
                                f"If you need uninterrupted access, enable billing for your Google Cloud project: {billing}")
                    return (f"AI service temporarily unavailable after {attempt} attempts. "
                            f"Last error: {err_str}")

                try:
                    time.sleep(wait)
                except Exception:
                    return f"AI request interrupted while waiting to retry. Last error: {err_str}"

        return f"Error generating AI content: {last_err_msg}"
