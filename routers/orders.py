from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session
from pydantic import BaseModel
from typing import List
from datetime import datetime
import sqlite3
from database import get_db
from routers.auth import get_current_user
from routers.cart import get_user_cart
from models.user import User
from models.order import Order, OrderItem

router = APIRouter()

class OrderItemResponse(BaseModel):
    product_id: int
    product_name: str
    product_image: str
    quantity: int
    price: float

class OrderCreate(BaseModel):
    items: List[dict]  # Changed to accept product_id, quantity, price
    total: float
    shipping_address: dict

class OrderResponse(BaseModel):
    id: int
    total: float
    created_at: datetime
    items: List[OrderItemResponse]

    class Config:
        from_attributes = True

# Helper function to get product details from SQLite
def get_product_details(product_id: int):
    conn = sqlite3.connect("myntra_products.db")
    conn.row_factory = sqlite3.Row
    cursor = conn.cursor()
    cursor.execute("SELECT name, img FROM products WHERE id = ?", (product_id,))
    product = cursor.fetchone()
    conn.close()
    return product

@router.post("/create", response_model=OrderResponse)
def create_order(
    order_data: OrderCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    # Create order
    db_order = Order(
        user_id=current_user.id,
        total=order_data.total,
        created_at=datetime.utcnow()
    )
    db.add(db_order)
    db.commit()
    db.refresh(db_order)

    # Create order items
    for item in order_data.items:
        db_order_item = OrderItem(
            order_id=db_order.id,
            product_id=item["product_id"],
            quantity=item["quantity"],
            price=item["price"]
        )
        db.add(db_order_item)

    db.commit()

    # Clear cart after order creation
    cart = get_user_cart(current_user.id)
    cart.clear()

    # Fetch the complete order with items and product details
    db_order_items = db.query(OrderItem).filter(OrderItem.order_id == db_order.id).all()

    items_with_details = []
    for item in db_order_items:
        product = get_product_details(item.product_id)
        if product:
            items_with_details.append(OrderItemResponse(
                product_id=item.product_id,
                product_name=product["name"],
                product_image=product["img"],
                quantity=item.quantity,
                price=item.price
            ))

    return OrderResponse(
        id=db_order.id,
        total=db_order.total,
        created_at=db_order.created_at,
        items=items_with_details
    )

@router.get("/", response_model=List[OrderResponse])
def get_orders(
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    orders = db.query(Order).filter(Order.user_id == current_user.id).all()

    order_responses = []
    for order in orders:
        order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()

        # Fetch product details for each item
        items_with_details = []
        for item in order_items:
            product = get_product_details(item.product_id)
            if product:
                items_with_details.append(OrderItemResponse(
                    product_id=item.product_id,
                    product_name=product["name"],
                    product_image=product["img"],
                    quantity=item.quantity,
                    price=item.price
                ))

        order_responses.append(OrderResponse(
            id=order.id,
            total=order.total,
            created_at=order.created_at,
            items=items_with_details
        ))

    return order_responses

@router.get("/{order_id}", response_model=OrderResponse)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db)
):
    order = db.query(Order).filter(
        Order.id == order_id,
        Order.user_id == current_user.id
    ).first()

    if not order:
        raise HTTPException(status_code=404, detail="Order not found")

    order_items = db.query(OrderItem).filter(OrderItem.order_id == order.id).all()

    # Fetch product details for each item
    items_with_details = []
    for item in order_items:
        product = get_product_details(item.product_id)
        if product:
            items_with_details.append(OrderItemResponse(
                product_id=item.product_id,
                product_name=product["name"],
                product_image=product["img"],
                quantity=item.quantity,
                price=item.price
            ))

    return OrderResponse(
        id=order.id,
        total=order.total,
        created_at=order.created_at,
        items=items_with_details
    )
