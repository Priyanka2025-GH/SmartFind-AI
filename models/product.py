
from database.db import get_db_connection


def save_product(product, category_id):
    connection = get_db_connection()

    if connection is None:
        return False

    try:
        cursor = connection.cursor()

        query = """
            INSERT INTO products (
                category_id,
                product_name,
                description,
                brand,
                price,
                image_url,
                source,
                external_product_id
            )
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s)

            ON DUPLICATE KEY UPDATE
                product_name = VALUES(product_name),
                description = VALUES(description),
                brand = VALUES(brand),
                price = VALUES(price),
                image_url = VALUES(image_url)
        """

        values = (
            category_id,
            product.get("title"),
            product.get("description"),
            product.get("brand"),
            product.get("price"),
            product.get("thumbnail"),
            "dummyjson",
            str(product.get("id"))
        )

        cursor.execute(query, values)
        connection.commit()

        return True

    except Exception as error:
        print("Product Save Error:", error)
        connection.rollback()
        return False

    finally:
        if connection.is_connected():
            cursor.close()
            connection.close()
