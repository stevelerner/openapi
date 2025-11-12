from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum
import uuid

app = FastAPI(
    title="Orders API",
    description="Order management API with order tracking, status updates, and payment processing",
    version="1.0.0",
    docs_url="/docs",
    openapi_url="/openapi.json"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Enums
class OrderStatus(str, Enum):
    PENDING = "pending"
    CONFIRMED = "confirmed"
    PROCESSING = "processing"
    SHIPPED = "shipped"
    DELIVERED = "delivered"
    CANCELLED = "cancelled"

class PaymentStatus(str, Enum):
    PENDING = "pending"
    COMPLETED = "completed"
    FAILED = "failed"
    REFUNDED = "refunded"

# Models
class OrderItem(BaseModel):
    product_id: str = Field(..., description="Product ID", example="1")
    product_name: str = Field(..., description="Product name", example="Wireless Headphones")
    quantity: int = Field(..., gt=0, description="Quantity", example=2)
    unit_price: float = Field(..., gt=0, description="Unit price", example=199.99)
    total_price: float = Field(..., gt=0, description="Total price for this item", example=399.98)

class Order(BaseModel):
    id: str = Field(default_factory=lambda: str(uuid.uuid4()), description="Unique order identifier")
    user_id: str = Field(..., description="User ID who placed the order", example="1")
    items: List[OrderItem] = Field(..., description="List of order items")
    subtotal: float = Field(..., gt=0, description="Subtotal amount")
    tax: float = Field(..., ge=0, description="Tax amount")
    shipping: float = Field(..., ge=0, description="Shipping cost")
    total: float = Field(..., gt=0, description="Total order amount")
    status: OrderStatus = Field(default=OrderStatus.PENDING, description="Order status")
    payment_status: PaymentStatus = Field(default=PaymentStatus.PENDING, description="Payment status")
    shipping_address: str = Field(..., description="Shipping address", example="123 Main St, City, State 12345")
    created_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Order creation timestamp")
    updated_at: str = Field(default_factory=lambda: datetime.now().isoformat(), description="Last update timestamp")

class OrderCreate(BaseModel):
    user_id: str = Field(..., example="1")
    items: List[OrderItem]
    shipping_address: str = Field(..., min_length=10, example="123 Main St, City, State 12345")

class OrderStatusUpdate(BaseModel):
    status: OrderStatus = Field(..., example="confirmed")

class PaymentStatusUpdate(BaseModel):
    payment_status: PaymentStatus = Field(..., example="completed")

# In-memory database
orders_db = {
    "1": Order(
        id="1",
        user_id="1",
        items=[
            OrderItem(
                product_id="1",
                product_name="Wireless Headphones",
                quantity=1,
                unit_price=199.99,
                total_price=199.99
            )
        ],
        subtotal=199.99,
        tax=16.00,
        shipping=10.00,
        total=225.99,
        status=OrderStatus.SHIPPED,
        payment_status=PaymentStatus.COMPLETED,
        shipping_address="123 Main St, New York, NY 10001"
    ),
    "2": Order(
        id="2",
        user_id="2",
        items=[
            OrderItem(
                product_id="2",
                product_name="Smart Watch",
                quantity=1,
                unit_price=299.99,
                total_price=299.99
            ),
            OrderItem(
                product_id="3",
                product_name="Laptop Stand",
                quantity=2,
                unit_price=49.99,
                total_price=99.98
            )
        ],
        subtotal=399.97,
        tax=32.00,
        shipping=15.00,
        total=446.97,
        status=OrderStatus.PROCESSING,
        payment_status=PaymentStatus.COMPLETED,
        shipping_address="456 Oak Ave, Los Angeles, CA 90001"
    ),
}

@app.get("/", tags=["Root"])
async def root():
    """Root endpoint with API information"""
    return {
        "service": "Orders API",
        "version": "1.0.0",
        "description": "Order management and tracking API",
        "docs": "/docs",
        "openapi": "/openapi.json"
    }

@app.get("/health", tags=["Health"])
async def health():
    """Health check endpoint"""
    return {"status": "healthy", "service": "orders-api"}

@app.get("/orders", response_model=List[Order], tags=["Orders"])
async def list_orders(
    user_id: Optional[str] = None,
    status: Optional[OrderStatus] = None,
    payment_status: Optional[PaymentStatus] = None
):
    """
    Get all orders with optional filters
    
    - **user_id**: Filter by user ID
    - **status**: Filter by order status
    - **payment_status**: Filter by payment status
    """
    orders = list(orders_db.values())
    
    if user_id:
        orders = [o for o in orders if o.user_id == user_id]
    if status:
        orders = [o for o in orders if o.status == status]
    if payment_status:
        orders = [o for o in orders if o.payment_status == payment_status]
    
    return orders

@app.get("/orders/{order_id}", response_model=Order, tags=["Orders"])
async def get_order(order_id: str):
    """Get a specific order by ID"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    return orders_db[order_id]

@app.post("/orders", response_model=Order, status_code=201, tags=["Orders"])
async def create_order(order: OrderCreate):
    """Create a new order"""
    # Calculate totals
    subtotal = sum(item.total_price for item in order.items)
    tax = round(subtotal * 0.08, 2)  # 8% tax
    shipping = 10.00 if subtotal < 100 else 0.00  # Free shipping over $100
    total = subtotal + tax + shipping
    
    new_order = Order(
        **order.dict(),
        subtotal=subtotal,
        tax=tax,
        shipping=shipping,
        total=total
    )
    orders_db[new_order.id] = new_order
    return new_order

@app.patch("/orders/{order_id}/status", response_model=Order, tags=["Orders"])
async def update_order_status(order_id: str, update: OrderStatusUpdate):
    """Update order status"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    order.status = update.status
    order.updated_at = datetime.now().isoformat()
    return order

@app.patch("/orders/{order_id}/payment", response_model=Order, tags=["Orders"])
async def update_payment_status(order_id: str, update: PaymentStatusUpdate):
    """Update payment status"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    order.payment_status = update.payment_status
    order.updated_at = datetime.now().isoformat()
    return order

@app.delete("/orders/{order_id}", status_code=204, tags=["Orders"])
async def cancel_order(order_id: str):
    """Cancel an order"""
    if order_id not in orders_db:
        raise HTTPException(status_code=404, detail="Order not found")
    
    order = orders_db[order_id]
    if order.status in [OrderStatus.SHIPPED, OrderStatus.DELIVERED]:
        raise HTTPException(status_code=400, detail="Cannot cancel order that has been shipped or delivered")
    
    order.status = OrderStatus.CANCELLED
    order.updated_at = datetime.now().isoformat()
    return None

@app.get("/orders/user/{user_id}", response_model=List[Order], tags=["Orders"])
async def get_user_orders(user_id: str):
    """Get all orders for a specific user"""
    orders = [o for o in orders_db.values() if o.user_id == user_id]
    return orders

@app.get("/orders/stats/summary", tags=["Statistics"])
async def get_order_statistics():
    """Get order statistics and summary"""
    orders = list(orders_db.values())
    
    total_orders = len(orders)
    total_revenue = sum(o.total for o in orders)
    
    status_counts = {}
    for status in OrderStatus:
        status_counts[status.value] = len([o for o in orders if o.status == status])
    
    payment_counts = {}
    for payment_status in PaymentStatus:
        payment_counts[payment_status.value] = len([o for o in orders if o.payment_status == payment_status])
    
    return {
        "total_orders": total_orders,
        "total_revenue": round(total_revenue, 2),
        "order_status_breakdown": status_counts,
        "payment_status_breakdown": payment_counts,
        "average_order_value": round(total_revenue / total_orders if total_orders > 0 else 0, 2)
    }

