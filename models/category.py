
from database.db import get_db_connection


def get_category_id(category_name):

    if not category_name:
        return None

    category_mapping = {
        "beauty": "Beauty",
        "skin-care": "Beauty",
        "fragrances": "Beauty",

        "laptops": "Electronics",
        "smartphones": "Electronics",
        "tablets": "Electronics",
        "mobile-accessories": "Electronics",

        "mens-shirts": "Fashion",
        "mens-shoes": "Fashion",
        "womens-dresses": "Fashion",
        "womens-shoes": "Fashion",

        "womens-bags": "Accessories",
        "womens-jewellery": "Accessories",
        "mens-watches": "Accessories",
        "womens-watches": "Accessories",
        "sunglasses": "Accessories",

        "sports-accessories": "Sports & Fitness",

        "furniture": "Home & Kitchen",
        "home-decoration": "Home & Kitchen",
        "kitchen-accessories": "Home & Kitchen",
        "groceries": "Home & Kitchen"
    }

    mapped_category = category_mapping.get(
        category_name.lower()
    )

    if mapped_category is None:
        print("Unsupported Category:", category_name)
        return None

    connection = get_db_connection()

    if connection is None:
        return None

    cursor = None

    try:
        cursor = connection.cursor()

        query = """
            SELECT category_id
            FROM categories
            WHERE category_name = %s
        """

        cursor.execute(query, (mapped_category,))

        result = cursor.fetchone()

        if result:
            return result[0]

        print("Category Not Found:", mapped_category)
        return None

    except Exception as error:
        print("Category Error:", error)
        return None

    finally:
        if cursor:
            cursor.close()

        connection.close()
