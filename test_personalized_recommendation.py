
from services.personalized_recommendation import get_personalized_recommendations

# Demo User ID
user_id = 1

print("SmartFind AI - Personalized Recommendations")
print("--------------------------------------------")

print("User ID:", user_id)
print("\nAnalyzing User Search and View History...")

recommendations = get_personalized_recommendations(user_id)

if recommendations:

    print("\nPersonalized Products Found:")

    for item in recommendations:
        print("\nProduct:", item["product_name"])
        print("Category:", item["category_name"])
        print("Price:", item["price"])
        print(
            "Personalization Score:",
            item["personalization_score"],
            "%"
        )

else:
    print("\nNo Personalized Recommendations Found!")
