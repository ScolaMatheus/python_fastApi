from fastapi import APIRouter, Depends, HTTPException
from models import Pedido, db
from dependencies import get_session
from schemas import OrderSchema
from sqlalchemy.orm import Session

order_router = APIRouter(prefix="/order", tags=["orders"])

@order_router.post("/pedido")
async def create_order(order_schema: OrderSchema, session: Session = Depends(get_session)):
    new_order = Pedido(order_schema.id_usuario)
    session.add(new_order)
    session.commit()
    return {"message": f"Order Created Successfully. Order ID: {new_order.id}"}