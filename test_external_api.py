
from services.external_api import get_products

products = get_products()

if products:
    print("Products Fetched Successfully!")
    print("Total Products Fetched:", len(products))

    print("\nFirst Product Details:")
    print("Product Name:", products[0]["title"])
    print("Price:", products[0]["price"])
    print("Category:", products[0]["category"])
else:
    print("No Products Found!")
