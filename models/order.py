
from database.db import get_db_connection


def create_order(user_id, shipping_address, phone, items):

    connection = get_db_connection()

    if connection is None:
        return False, "Database connection failed."

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        total_amount = 0
        order_products = []

        for item in items:

            product_id = item.get("product_id")
            quantity = item.get("quantity", 1)

            if not isinstance(product_id, int) or not isinstance(quantity, int):
                return False, "Invalid product or quantity."

            if quantity < 1:
                return False, "Quantity must be at least 1."

            cursor.execute(
                "SELECT product_id, price FROM products WHERE product_id = %s",
                (product_id,)
            )

            product = cursor.fetchone()

            if not product:
                return False, f"Product {product_id} not found."

            price = float(product["price"])
            total_amount += price * quantity

            order_products.append({
                "product_id": product_id,
                "quantity": quantity,
                "price": price
            })

        cursor.execute("""
            INSERT INTO orders (
                user_id,
                total_amount,
                shipping_address,
                phone
            )
            VALUES (%s, %s, %s, %s)
        """, (
            user_id,
            total_amount,
            shipping_address,
            phone
        ))

        order_id = cursor.lastrowid

        for item in order_products:

            cursor.execute("""
                INSERT INTO order_items (
                    order_id,
                    product_id,
                    quantity,
                    price
                )
                VALUES (%s, %s, %s, %s)
            """, (
                order_id,
                item["product_id"],
                item["quantity"],
                item["price"]
            ))

        connection.commit()

        return True, {
            "order_id": order_id,
            "total_amount": round(total_amount, 2)
        }

    except Exception as error:

        connection.rollback()
        print("Create Order Error:", error)

        return False, "Unable to place order."

    finally:

        if cursor:
            cursor.close()

        connection.close()
