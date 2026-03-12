from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List, Optional
from database import get_db
from routers.auth import get_current_user
from models.user import User

router = APIRouter()

class CartItem(BaseModel):
    product_id: int
    title: str
    price: float
    image: str
    quantity: int

class CartResponse(BaseModel):
    items: List[CartItem]
    total: float

# In-memory cart storage (in production, use Redis or database)
user_carts = {}

def get_user_cart(user_id: int):
    if user_id not in user_carts:
        user_carts[user_id] = []
    return user_carts[user_id]

@router.post("/add")
def add_to_cart(
    product_id: int,
    title: str,
    price: float,
    image: str,
    quantity: int = 1,
    current_user: User = Depends(get_current_user)
):
    cart = get_user_cart(current_user.id)
    
    # Check if item already exists
    for item in cart:
        if item["product_id"] == product_id:
            item["quantity"] += quantity
            return {"message": "Item quantity updated in cart"}
    
    # Add new item
    cart.append({
        "product_id": product_id,
        "title": title,
        "price": price,
        "image": image,
        "quantity": quantity
    })
    
    return {"message": "Item added to cart"}

@router.get("/", response_model=CartResponse)
@router.get("", response_model=CartResponse)
def get_cart(current_user: User = Depends(get_current_user)):
    cart = get_user_cart(current_user.id)
    total = sum(item["price"] * item["quantity"] for item in cart)
    
    return {
        "items": cart,
        "total": total
    }

@router.put("/update/{product_id}")
def update_cart_item(
    product_id: int,
    quantity: int,
    current_user: User = Depends(get_current_user)
):
    cart = get_user_cart(current_user.id)
    
    for item in cart:
        if item["product_id"] == product_id:
            if quantity <= 0:
                cart.remove(item)
                return {"message": "Item removed from cart"}
            item["quantity"] = quantity
            return {"message": "Cart item updated"}
    
    raise HTTPException(status_code=404, detail="Item not found in cart")

@router.delete("/remove/{product_id}")
def remove_from_cart(
    product_id: int,
    current_user: User = Depends(get_current_user)
):
    cart = get_user_cart(current_user.id)
    
    for item in cart:
        if item["product_id"] == product_id:
            cart.remove(item)
            return {"message": "Item removed from cart"}
    
    raise HTTPException(status_code=404, detail="Item not found in cart")

@router.delete("/clear")
def clear_cart(current_user: User = Depends(get_current_user)):
    user_carts[current_user.id] = []
    return {"message": "Cart cleared"}
