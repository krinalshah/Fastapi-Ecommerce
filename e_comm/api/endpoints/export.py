# --- Product ---
from fastapi import APIRouter, BackgroundTasks, HTTPException, Depends
from fastapi.responses import FileResponse
from sqlalchemy.orm import Session
from pathlib import Path
from uuid import uuid4
import csv

# Change these imports to match your project
from e_comm.database.session import SessionLocal
from e_comm.models.models import Product

router = APIRouter()

# Folder to store CSV files
EXPORT_DIR = Path("exports")
EXPORT_DIR.mkdir(parents=True, exist_ok=True)

# Store job status
jobs = {}


# Background function
def export_products(job_id):
    db = SessionLocal()
    file_path = EXPORT_DIR / f"{job_id}.csv"

    try:
        products = db.query(Product).all()

        with open(file_path, "w", newline="", encoding="utf-8") as file:
            writer = csv.writer(file)

            # CSV headers
            writer.writerow([
                "id",
                "category_id",
                "subcategory_id",
                "name",
                "description",
                "image",
                "price",
                "stock",
                "status",
                "created_at"
            ])

            # Product data
            for product in products:
                writer.writerow([
                    product.id,
                    product.category_id,
                    product.subcategory_id,
                    product.name,
                    product.description,
                    product.image,
                    product.price,
                    product.stock,
                    product.status,
                    product.created_at
                ])

        jobs[job_id] = {
            "status": "completed",
            "count": len(products),
            "download_url": f"/products/export/{job_id}/download"
        }

    except Exception as e:
        if file_path.exists():
            file_path.unlink()

        print("EXPORT ERROR:", str(e))

        jobs[job_id] = {
            "status": "failed",
            "error": str(e)
        }

    finally:
        db.close()

# 1. Start export
@router.post("/products/export")
def start_export(background_tasks: BackgroundTasks):

    job_id = str(uuid4())

    jobs[job_id] = {"status": "pending"}

    background_tasks.add_task(export_products, job_id)

    return {
        "message": "Export started",
        "job_id": job_id,
        "status": "pending"
    }


# 2. Check export status
@router.get("/products/export/{job_id}")
def check_export(job_id: str):

    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    return {
        "job_id": job_id,
        **jobs[job_id]
    }


# 3. Download CSV
@router.get("/products/export/{job_id}/download")
def download_export(job_id: str):

    if job_id not in jobs:
        raise HTTPException(status_code=404, detail="Job not found")

    if jobs[job_id]["status"] != "completed":
        raise HTTPException(status_code=400, detail="Export not completed")

    file_path = EXPORT_DIR / f"{job_id}.csv"

    if not file_path.is_file():
        raise HTTPException(status_code=404, detail="CSV file not found")

    return FileResponse(
        path=file_path,
        filename="products.csv",
        media_type="text/csv"
    )