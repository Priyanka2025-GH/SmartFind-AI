
import os
import time
from dotenv import load_dotenv
from google import genai
from database.db import get_db_connection

load_dotenv()

API_KEY = os.getenv("GEMINI_API_KEY")
client = genai.Client(api_key=API_KEY) if API_KEY else None
# client = None


def get_database_fallback(user_message):
    connection = get_db_connection()

    if connection is None:
        return "AI is temporarily unavailable and database connection failed."

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT p.product_name, p.description, p.brand,
                   p.price, c.category_name
            FROM products p
            JOIN categories c ON p.category_id = c.category_id
            ORDER BY p.product_id
            LIMIT 8
        """)

        products = cursor.fetchall()

        if not products:
            return "AI is unavailable and no products were found."

        result = "Our SmartFind AI backup shopping suggestions:\n\n"

        for product in products:
            result += (
                f"Product: {product['product_name']}\n"
                f"Category: {product['category_name']}\n"
                f"Brand: {product['brand']}\n"
                f"Price: ₹{product['price']}\n\n"
            )

        result += (
            "Note: AI service is temporarily unavailable. "
            "These suggestions are from our product database."
        )

        return result

    except Exception as error:
        print("Database Fallback Error:", error)
        return "AI is temporarily unavailable. Please try again later."

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()


def ask_ai_assistant(user_message):

    if not user_message or not user_message.strip():
        return "Please enter your question."

    if client is None:
        return get_database_fallback(user_message)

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

    for attempt in range(3):
        try:
            response = client.models.generate_content(
                model="gemini-3.5-flash-lite",
                contents=prompt
            )

            if response.text:
                return response.text

        except Exception as error:
            print(f"Gemini API Attempt {attempt + 1} Failed:", error)

            if attempt < 2:
                time.sleep(2)

    print("Gemini unavailable. Switching to database fallback.")

    return get_database_fallback(user_message)
