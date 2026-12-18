
import requests

API_URL = "https://dummyjson.com/products"


def get_products(limit=100, skip=0):
    try:
        response = requests.get(
            API_URL,
            params={
                "limit": limit,
                "skip": skip
            },
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return data.get("products", [])

    except requests.exceptions.RequestException as error:
        print("External API Error:", error)
        return []


def search_external_products(query):
    try:
        response = requests.get(
            f"{API_URL}/search",
            params={"q": query},
            timeout=15
        )

        response.raise_for_status()

        data = response.json()

        return data.get("products", [])

    except requests.exceptions.RequestException as error:
        print("External Product Search Error:", error)
        return []
