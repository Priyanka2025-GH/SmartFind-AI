
from database.db import get_db_connection
from services.related_recommendation import get_related_products

connection = get_db_connection()

if connection is None:
    print("Database Connection Failed!")

else:
    cursor = connection.cursor()

    cursor.execute("""
        SELECT product_id, product_name
        FROM products
        LIMIT 1
    """)

    product = cursor.fetchone()

    cursor.close()
    connection.close()

    if product:
        product_id = product[0]

        print("Selected Product:", product[1])
        print("\nFinding Related Products...")

        recommendations = get_related_products(product_id)

        if recommendations:
            print("\nRelated Products Found:")

            for item in recommendations:
                print("\nProduct:", item["product_name"])
                print("Category:", item["category_name"])
                print("Price:", item["price"])

        else:
            print("No Related Products Found!")

    else:
        print("No Products Available!")
