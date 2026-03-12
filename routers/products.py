from fastapi import APIRouter, HTTPException
from pydantic import BaseModel
from typing import List, Optional
import sqlite3

router = APIRouter()

class Product(BaseModel):
    id: int
    title: str
    price: float
    description: str
    category: str
    image: str
    rating: dict

# Connect to the SQLite database
def get_db_connection():
    conn = sqlite3.connect("myntra_products.db")
    conn.row_factory = sqlite3.Row  # Return rows as dictionaries
    return conn

@router.get("/", response_model=List[Product])
@router.get("", response_model=List[Product])
async def get_products():
    """Get all products"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products")
        products = cursor.fetchall()
        conn.close()

        # Convert SQLite rows to a list of dictionaries
        result = []
        for row in products:
            result.append({
                "id": row["id"],
                "title": row["name"],
                "price": row["price"],
                "description": row["description"],
                "category": row["category"],
                "image": row["img"],
                "rating": {"rate": row["rating"], "count": row["ratingTotal"]}
            })

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/{product_id}", response_model=Product)
async def get_product(product_id: int):
    """Get a specific product by ID"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE id = ?", (product_id,))
        row = cursor.fetchone()
        conn.close()

        if not row:
            raise HTTPException(status_code=404, detail="Product not found")

        return {
            "id": row["id"],
            "title": row["name"],
            "price": row["price"],
            "description": row["description"],
            "category": row["category"],
            "image": row["img"],
            "rating": {"rate": row["rating"], "count": row["ratingTotal"]}
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/category/{category}", response_model=List[Product])
async def get_products_by_category(category: str):
    """Get products by category"""
    try:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM products WHERE category = ?", (category.lower(),))
        products = cursor.fetchall()
        conn.close()

        if not products:
            raise HTTPException(status_code=404, detail="Category not found")

        result = []
        for row in products:
            result.append({
                "id": row["id"],
                "title": row["name"],
                "price": row["price"],
                "description": row["description"],
                "category": row["category"],
                "image": row["img"],
                "rating": {"rate": row["rating"], "count": row["ratingTotal"]}
            })

        return result
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
