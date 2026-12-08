
import random
import logging

from e_comm.celery_app import celery_app
from e_comm.database.session import SessionLocal
from e_comm.models.models import Product, Category


logger = logging.getLogger(__name__)


@celery_app.task(name="e_comm.tasks.generate_and_insertdata")
def generate_and_insertdata(data=1000):

    db = SessionLocal()

    try:
        # Step 1: Generate categories
        categories = [
            Category(name=f"Category{i}")
            for i in range(1, 11)
        ]

        db.add_all(categories)

        # Generate category IDs
        db.flush()

        category_ids = [category.id for category in categories]

        print("Category IDs:", category_ids)

        # Step 2: Generate and insert products in batches
        batch_size = 100
        total_products = 0

        for start in range(0, data, batch_size):

            batch = []

            end = min(start + batch_size, data)

            for i in range(start + 1, end + 1):
                batch.append({
                    "name": f"Product{i}",
                    "price": random.randint(100, 10000),
                    "category_id": random.choice(category_ids)
                })

            db.bulk_insert_mappings(Product, batch)

            total_products += len(batch)

            print(f"Inserted {total_products}/{data} products")

        # Step 3: Commit everything
        db.commit()

        return {
            "status": "SUCCESS",
            "total_products": total_products,
            "total_categories": len(categories),
            "total_batches": (data + batch_size - 1) // batch_size
        }

    except Exception:
        db.rollback()
        logger.exception("Product generation failed")
        raise

    finally:
        db.close()
