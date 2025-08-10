from fastapi import APIRouter, Depends, HTTPException
from ..database import engine, get_db
from ..models import Order, User
from ..schemas import OrderSchema, OrderStatusSchema
from sqlalchemy.orm import Session
from fastapi_jwt_auth import AuthJWT
from fastapi.encoders import jsonable_encoder



orders_router = APIRouter(
    prefix="/orders",
    tags=["orders"]
    )

@orders_router.get("/", summary="Get all orders for the authenticated user")
async def orders(Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try: 
        Authorize.jwt_required()
        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            return {"message": "User not found"}
        

        orders = db.query(Order).filter(Order.user_id == user.id).all()
        return  jsonable_encoder(orders)

    except Exception as e:
        print(e)
        raise HTTPException(status_code=401, detail="Unauthorized access")
    

@orders_router.post("/", response_model=OrderSchema, status_code=201, summary="Create a new order")
async def create_order(order: OrderSchema, Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        new_order = Order(
            user_id=user.id,
            pizza_type=order.pizza_type,
            pizza_size=order.pizza_size,
            quantity=order.quantity,
            price=order.price,

        )

        db.add(new_order)
        db.commit()
        db.refresh(new_order)
        
        response = {
            "pizza_type": new_order.pizza_type,
            "pizza_size": new_order.pizza_size,
            "quantity": new_order.quantity,
            "price": new_order.price,
            "user_id": new_order.user_id
        }
        return jsonable_encoder(response)

    except Exception as e:
        raise HTTPException(status_code=400, detail="Unauthorized access")


@orders_router.get("/{order_id}", response_model=OrderSchema, summary="Get a specific order by ID")
async def get_order(order_id: int, Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.is_superuser:
            raise HTTPException(status_code=403, detail="Access forbidden: Only superusers can view all orders")

        order = Session(bind=engine).query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()

        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        return jsonable_encoder(order)

    except Exception as e:
        raise HTTPException(status_code=400, detail="Unauthorized access")


@orders_router.delete("/{order_id}", status_code=204, summary="Delete a specific order by ID")
async def delete_order(order_id: int, Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.is_superuser:
            raise HTTPException(status_code=403, detail="Access forbidden: Only superusers can view all orders")

        order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()

        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        db.delete(order)
        db.commit()

        return {"message": "Order deleted successfully"}

    except Exception as e:
        raise HTTPException(status_code=400, detail="Unauthorized access") 
    

@orders_router.put("/{order_id}", response_model=OrderSchema, summary="Update a specific order by ID")
async def update_order(order_id: int, order: OrderSchema, Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.is_superuser:
            raise HTTPException(status_code=403, detail="Access forbidden: Only superusers can view all orders")

        existing_order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()

        if not existing_order:
            raise HTTPException(status_code=404, detail="Order not found")

        existing_order.pizza_type = order.pizza_type
        existing_order.pizza_size = order.pizza_size
        existing_order.quantity = order.quantity
        existing_order.price = order.price

        db.commit()
        db.refresh(existing_order)

        response = {
            "pizza_type": existing_order.pizza_type,
            "pizza_size": existing_order.pizza_size,
            "quantity": existing_order.quantity,
            "price": existing_order.price,
            "user_id": existing_order.user_id
        }
        return jsonable_encoder(response)

    except Exception as e:
        raise HTTPException(status_code=400, detail="Unauthorized access")  
    
@orders_router.get("/user/orders", response_model=list[OrderSchema], summary="Get all orders for the authenticated user")
async def user_orders(Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")

        orders = db.query(Order).filter(Order.user_id == user.id).all()
        
        return jsonable_encoder(orders)

    except Exception as e:
        raise HTTPException(status_code=401, detail="Unauthorized access")
    


@orders_router.put("/{order_id}/status", response_model=OrderStatusSchema, summary="Update order status by ID")
async def update_order_status(order_id: int, status: OrderStatusSchema, Authorize: AuthJWT = Depends(), db: Session = Depends(get_db)):
    try:
        Authorize.jwt_required()

        current_user = Authorize.get_jwt_subject()
        user = db.query(User).filter(User.username == current_user).first()

        if not user:
            raise HTTPException(status_code=404, detail="User not found")
        
        if not user.is_superuser:
            raise HTTPException(status_code=403, detail="Access forbidden: Only superusers can update order status")

        order = db.query(Order).filter(Order.id == order_id, Order.user_id == user.id).first()

        if not order:
            raise HTTPException(status_code=404, detail="Order not found")

        order.status = status.status
        db.commit()
        db.refresh(order)

        return jsonable_encoder({"status": order.status})

    except Exception as e:
        raise HTTPException(status_code=40, detail="Unauthorized access")