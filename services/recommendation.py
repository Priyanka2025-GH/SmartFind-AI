
from database.db import get_db_connection
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def get_similar_products(product_id, limit=5):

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
        """

        cursor.execute(query)
        products = cursor.fetchall()

        if len(products) < 2:
            return []

        selected_product = next(
            (
                product for product in products
                if product["product_id"] == product_id
            ),
            None
        )

        if selected_product is None:
            return []

        product_texts = []

        for product in products:
            text = " ".join([
                str(product["product_name"] or ""),
                str(product["description"] or ""),
                str(product["brand"] or ""),
                str(product["category_name"] or "")
            ])

            product_texts.append(text)

        vectorizer = TfidfVectorizer(stop_words="english")

        tfidf_matrix = vectorizer.fit_transform(product_texts)

        similarity_matrix = cosine_similarity(tfidf_matrix)

        selected_index = next(
            i for i, product in enumerate(products)
            if product["product_id"] == product_id
        )

        scores = similarity_matrix[selected_index]

        recommendations = []

        for index, score in enumerate(scores):

            if index == selected_index:
                continue

            recommended_product = products[index].copy()

            recommended_product["similarity_score"] = round(
                float(score) * 100, 2
            )

            recommendations.append(recommended_product)

        recommendations.sort(
            key=lambda item: item["similarity_score"],
            reverse=True
        )

        return recommendations[:limit]

    except Exception as error:
        print("Recommendation Error:", error)
        return []

    finally:
        if cursor:
            cursor.close()

        connection.close()
