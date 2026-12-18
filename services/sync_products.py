
from services.external_api import get_products
from models.product import save_product
from models.category import get_category_id


def sync_all_products():

    print("Starting Product Sync...")

    products = get_products(limit=100)

    if not products:
        print("No Products Found!")
        return

    success_count = 0
    skipped_count = 0

    for product in products:

        category_name = product.get("category")

        category_id = get_category_id(category_name)

        if category_id is None:
            skipped_count += 1
            continue

        saved = save_product(product, category_id)

        if saved:
            success_count += 1
        else:
            skipped_count += 1

    print("\nProduct Sync Completed!")
    print("Successfully Saved:", success_count)
    print("Skipped Products:", skipped_count)


if __name__ == "__main__":
    sync_all_products()
