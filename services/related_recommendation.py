
from database.db import get_db_connection


RELATED_CATEGORIES = {
    "Electronics": ["Accessories", "Home & Kitchen"],
    "Fashion": ["Accessories", "Beauty"],
    "Beauty": ["Fashion", "Accessories"],
    "Home & Kitchen": ["Accessories", "Electronics"],
    "Sports & Fitness": ["Electronics", "Accessories"],
    "Books & Stationery": ["Accessories", "Toys & Baby Products"],
    "Toys & Baby Products": ["Books & Stationery", "Fashion"],
    "Accessories": ["Fashion", "Electronics"]
}


def get_related_products(product_id, limit=5):
    connection = get_db_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        query = """
            SELECT
                p.product_id,
                p.product_name,
                p.description,
                p.brand,
                p.price,
                p.image_url,
                c.category_name
            FROM products p
            JOIN categories c
                ON p.category_id = c.category_id
            WHERE p.product_id = %s
        """

        cursor.execute(query, (product_id,))
        selected_product = cursor.fetchone()

        if selected_product is None:
            return []

        category_name = selected_product["category_name"]
        related_categories = RELATED_CATEGORIES.get(category_name, [])

        if not related_categories:
            return []

        placeholders = ", ".join(["%s"] * len(related_categories))

        related_query = f"""
            SELECT
                p.product_id,
                p.product_name,
                p.description,
                p.brand,
                p.price,
                p.image_url,
                c.category_name
            FROM products p
            JOIN categories c
                ON p.category_id = c.category_id
            WHERE c.category_name IN ({placeholders})
            AND p.product_id != %s
            ORDER BY RAND()
            LIMIT %s
        """

        values = tuple(related_categories) + (product_id, limit)

        cursor.execute(related_query, values)

        return cursor.fetchall()

    except Exception as error:
        print("Related Recommendation Error:", error)
        return []

    finally:
        if cursor:
            cursor.close()

        connection.close()
