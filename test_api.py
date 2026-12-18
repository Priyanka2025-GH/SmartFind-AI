
import requests

url = "https://dummyjson.com/products"

response = requests.get(url)

if response.status_code == 200:
    data = response.json()

    print("External API Connected Successfully!")
    print("Total Products:", data["total"])

    print("\nFirst Product:")
    print("Title:", data["products"][0]["title"])
    print("Price:", data["products"][0]["price"])

else:
    print("API Connection Failed!")
    print("Status Code:", response.status_code)
