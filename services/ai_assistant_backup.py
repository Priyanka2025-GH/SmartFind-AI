
import os
from dotenv import load_dotenv
from google import genai

# Load environment variables
load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")

# Initialize Gemini Client
client = genai.Client(api_key=API_KEY) if API_KEY else None


def ask_ai_assistant(user_message):

    if not user_message or not user_message.strip():
        return "Please enter your question."

    if client is None:
        return "Gemini API Key not found. Please check your .env file."

    try:
        prompt = f"""
        You are SmartFind AI Shopping Assistant.

        Help users with:
        1. Product recommendations
        2. Budget-based shopping advice
        3. Product comparisons
        4. Shopping-related questions

        Give simple, helpful and clear answers.

        User Question: {user_message}
        """

        response = client.models.generate_content(
            model="gemini-3.5-flash-lite",
            contents=prompt
        )

        return response.text or "No response received from AI."

    except Exception as error:
        print("Gemini API Error:", error)
        return "Sorry, AI Assistant is temporarily unavailable."
