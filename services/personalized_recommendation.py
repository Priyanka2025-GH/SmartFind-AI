
from database.db import get_db_connection

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity


def get_personalized_recommendations(user_id, limit=8):

    connection = get_db_connection()

    if connection is None:
        return []

    cursor = None

    try:
        cursor = connection.cursor(dictionary=True)

        # Get user's viewed products
        cursor.execute("""
            SELECT
                p.product_id,
                p.product_name,
                p.description,
                p.brand,
                c.category_name
            FROM view_history vh
            JOIN products p
                ON vh.product_id = p.product_id
            JOIN categories c
                ON p.category_id = c.category_id
            WHERE vh.user_id = %s
        """, (user_id,))

        viewed_products = cursor.fetchall()

        # Get user's search history
        cursor.execute("""
            SELECT search_query
            FROM search_history
            WHERE user_id = %s
        """, (user_id,))

        search_history = cursor.fetchall()

        if not viewed_products and not search_history:
            print("No User History Found!")
            return []

        profile_parts = []
        viewed_product_ids = set()
        viewed_categories = set()

        # Build user profile from viewed products
        for product in viewed_products:

            viewed_product_ids.add(product["product_id"])

            viewed_categories.add(product["category_name"])

            profile_parts.append(
                " ".join([
                    str(product["product_name"] or ""),
                    str(product["description"] or ""),
                    str(product["brand"] or ""),
                    str(product["category_name"] or "")
                ])
            )

        # Add user's search terms
        for search in search_history:

            profile_parts.append(
                str(search["search_query"] or "")
            )

        user_profile = " ".join(profile_parts)

        # Get all products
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

        all_products = cursor.fetchall()

        if not all_products:
            return []

        # Prepare product text for TF-IDF
        product_texts = []

        for product in all_products:

            text = " ".join([
                str(product["product_name"] or ""),
                str(product["description"] or ""),
                str(product["brand"] or ""),
                str(product["category_name"] or "")
            ])

            product_texts.append(text)

        # Calculate TF-IDF similarity
        documents = product_texts + [user_profile]

        vectorizer = TfidfVectorizer(
            stop_words="english"
        )

        tfidf_matrix = vectorizer.fit_transform(documents)

        profile_vector = tfidf_matrix[-1]

        product_vectors = tfidf_matrix[:-1]

        similarity_scores = cosine_similarity(
            profile_vector,
            product_vectors
        ).flatten()

        recommendations = []

        # Generate recommendations
        for index, product in enumerate(all_products):

            # Exclude already viewed products
            if product["product_id"] in viewed_product_ids:
                continue

            score = float(similarity_scores[index])

            # Category preference boost
            if product["category_name"] in viewed_categories:
                score += 0.15

            recommended_product = product.copy()

            recommended_product["personalization_score"] = round(
                score * 100,
                2
            )

            recommendations.append(recommended_product)

        # Sort by personalization score
        recommendations.sort(
            key=lambda item: item["personalization_score"],
            reverse=True
        )

        # Return top 8 recommendations
        return recommendations[:limit]

    except Exception as error:

        print("Personalized Recommendation Error:", error)

        return []

    finally:

        if cursor:
            cursor.close()

        connection.close()
