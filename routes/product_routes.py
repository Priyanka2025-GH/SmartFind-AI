
from flask import Blueprint, jsonify, request

from database.db import get_db_connection
from models.product import save_product
from models.category import get_category_id

from services.external_api import search_external_products
from services.recommendation import get_similar_products
from services.related_recommendation import get_related_products
from services.personalized_recommendation import get_personalized_recommendations


product_bp = Blueprint("products", __name__)


# ======================================
# SMART SEARCH SYNONYMS
# ======================================

SYNONYMS = {
    "mobile": ["phone", "smartphone", "mobiles"],
    "phone": ["mobile", "smartphone", "cellphone"],
    "smartphone": ["mobile", "phone"],

    "laptop": ["notebook", "computer"],
    "computer": ["laptop", "notebook"],

    "clothes": ["clothing", "fashion", "apparel"],
    "clothing": ["clothes", "fashion", "apparel"],
    "dress": ["dresses", "clothing"],

    "makeup": ["beauty", "cosmetics"],
    "cosmetics": ["makeup", "beauty"],
    "skincare": ["skin-care", "beauty"],

    "shoes": ["footwear", "sneakers", "trainers"],
    "shoe": ["footwear", "sneaker"],
    "sneakers": ["shoes", "footwear"],

    "furniture": ["sofa", "chair", "bed", "table"],
    "sofa": ["couch", "furniture"],
    "couch": ["sofa", "furniture"],

    "watch": ["watches", "wristwatch"],
    "watches": ["watch", "wristwatch"],

    "bag": ["handbag", "backpack", "bags"],
    "handbag": ["bag", "purse"],
    "backpack": ["bag"],

    "headphones": ["earphones", "headset"],
    "earphones": ["headphones", "headset"],

    "television": ["tv", "smart tv"],
    "tv": ["television"],

    "fridge": ["refrigerator"],
    "refrigerator": ["fridge"],

    "perfume": ["fragrance", "fragrances"],
    "fragrance": ["perfume"],

    "kitchen": ["cooking", "cookware"],
    "cookware": ["kitchen", "cooking"],

    "sports": ["fitness", "exercise"],
    "fitness": ["sports", "exercise"],

    "books": ["book", "reading"],
    "stationery": ["notebook", "pen", "pencil"],

    "toys": ["toy", "games"],
    "accessories": ["belt", "sunglasses", "jewellery"]
}


def get_search_keywords(query):

    words = query.lower().split()

    keywords = {query.lower()}

    for word in words:

        keywords.add(word)

        synonyms = SYNONYMS.get(word, [])

        for synonym in synonyms:
            keywords.add(synonym)

    return list(keywords)


# ======================================
# 1. GET ALL PRODUCTS
# ======================================

@product_bp.route("/products", methods=["GET"])
def get_products():

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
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
        """)

        products = cursor.fetchall()

        return jsonify({
            "success": True,
            "total": len(products),
            "products": products
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# 2. SIMILAR PRODUCTS
# ======================================

@product_bp.route("/products/<int:product_id>/similar", methods=["GET"])
def similar_products(product_id):

    try:
        products = get_similar_products(product_id)

        return jsonify({
            "success": True,
            "total": len(products),
            "similar_products": products
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500


# ======================================
# 3. RELATED PRODUCTS
# ======================================

@product_bp.route("/products/<int:product_id>/related", methods=["GET"])
def related_products(product_id):

    try:
        products = get_related_products(product_id)

        return jsonify({
            "success": True,
            "total": len(products),
            "related_products": products
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500


# ======================================
# 4. PERSONALIZED RECOMMENDATIONS
# ======================================

@product_bp.route("/users/<int:user_id>/recommendations", methods=["GET"])
def personalized_recommendations(user_id):

    try:
        recommendations = get_personalized_recommendations(
            user_id,
            limit=8
        )

        return jsonify({
            "success": True,
            "recommendations": recommendations
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500


# ======================================
# 5. SMART SEARCH PRODUCTS
# ======================================

@product_bp.route("/products/search", methods=["GET"])
def search_products():

    search_query = request.args.get("q", "").strip()
    user_id = request.args.get("user_id", 1, type=int)

    if not search_query:
        return jsonify({
            "success": False,
            "message": "Please enter a search query."
        }), 400

    keywords = get_search_keywords(search_query)

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            INSERT INTO search_history (user_id, search_query)
            VALUES (%s, %s)
        """, (user_id, search_query))

        # Search MySQL products using all keywords
        conditions = []
        values = []

        for keyword in keywords:

            conditions.append("""
                (
                    p.product_name LIKE %s
                    OR p.description LIKE %s
                    OR p.brand LIKE %s
                    OR c.category_name LIKE %s
                )
            """)

            pattern = f"%{keyword}%"

            values.extend([
                pattern,
                pattern,
                pattern,
                pattern
            ])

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
            WHERE
        """ + " OR ".join(conditions)

        cursor.execute(query, tuple(values))

        local_products = cursor.fetchall()

        connection.commit()

        # Search DummyJSON using all keywords
        external_products = []

        for keyword in keywords:

            results = search_external_products(keyword)

            external_products.extend(results)

        # Remove duplicate external products
        unique_external_products = {}

        for product in external_products:

            external_id = product.get("id")

            if external_id is not None:
                unique_external_products[external_id] = product

        external_saved_count = 0

        # Save external products to MySQL
        for product in unique_external_products.values():

            category_id = get_category_id(
                product.get("category")
            )

            if category_id is None:
                continue

            if save_product(product, category_id):
                external_saved_count += 1

        # Fetch final results from MySQL
        cursor.execute(query, tuple(values))

        products = cursor.fetchall()

        return jsonify({
            "success": True,
            "search_query": search_query,
            "search_keywords": keywords,
            "total": len(products),
            "external_products_saved": external_saved_count,
            "products": products
        })

    except Exception as error:

        connection.rollback()

        print("Smart Search Error:", error)

        return jsonify({
            "success": False,
            "message": "Product search failed.",
            "error": str(error)
        }), 500

    finally:

        if cursor:
            cursor.close()

        connection.close()


# ======================================
# 6. USER SEARCH HISTORY
# ======================================

@product_bp.route("/users/<int:user_id>/search-history", methods=["GET"])
def get_search_history(user_id):

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                search_id,
                search_query,
                searched_at
            FROM search_history
            WHERE user_id = %s
            ORDER BY searched_at DESC
        """, (user_id,))

        history = cursor.fetchall()

        return jsonify({
            "success": True,
            "total": len(history),
            "search_history": history
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# 7. USER VIEW HISTORY
# ======================================

@product_bp.route("/users/<int:user_id>/view-history", methods=["GET"])
def get_view_history(user_id):

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT
                vh.view_id,
                vh.product_id,
                p.product_name,
                p.price,
                p.image_url,
                vh.viewed_at
            FROM view_history vh
            JOIN products p
                ON vh.product_id = p.product_id
            WHERE vh.user_id = %s
            ORDER BY vh.viewed_at DESC
        """, (user_id,))

        history = cursor.fetchall()

        return jsonify({
            "success": True,
            "total": len(history),
            "view_history": history
        })

    except Exception as error:
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()


# ======================================
# 8. RECORD PRODUCT VIEW
# ======================================

@product_bp.route("/products/<int:product_id>/view", methods=["POST"])
def record_product_view(product_id):

    user_id = request.args.get("user_id", 1, type=int)

    connection = get_db_connection()

    if connection is None:
        return jsonify({"error": "Database connection failed"}), 500

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        cursor.execute("""
            SELECT product_id, product_name
            FROM products
            WHERE product_id = %s
        """, (product_id,))

        product = cursor.fetchone()

        if product is None:
            return jsonify({
                "success": False,
                "message": "Product not found"
            }), 404

        cursor.execute("""
            INSERT INTO view_history (user_id, product_id)
            VALUES (%s, %s)
        """, (user_id, product_id))

        connection.commit()

        return jsonify({
            "success": True,
            "message": "Product view recorded successfully",
            "product": product
        })

    except Exception as error:
        connection.rollback()
        return jsonify({"error": str(error)}), 500

    finally:
        if cursor:
            cursor.close()
        connection.close()
