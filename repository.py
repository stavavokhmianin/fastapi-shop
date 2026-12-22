from fastapi import HTTPException
from sqlalchemy import select
from sqlalchemy.orm import Session

from models import Order, OrderItem, Product, User


def get_by_id(db: Session, model, item_id: int):
    obj = db.get(model, item_id)
    if obj is None:
        raise HTTPException(404, f"{model.__name__} с id={item_id} не найден")
    return obj


def get_users(db: Session):
    return db.scalars(select(User)).all()


def get_products(db: Session, min_price: float | None):
    query = select(Product)
    if min_price is not None:
        query = query.where(Product.price >= min_price)
    return db.scalars(query).all()


def get_orders(db: Session):
    return db.scalars(select(Order)).all()


def save(db: Session, obj):
    db.add(obj)
    db.commit()
    db.refresh(obj)
    return obj


def update(db: Session, obj, data):
    for field, value in data.model_dump(exclude_unset=True).items():
        setattr(obj, field, value)
    return save(db, obj)


def delete(db: Session, obj):
    db.delete(obj)
    db.commit()


def make_items(db: Session, items):
    result = []
    for item in items:
        get_by_id(db, Product, item["product_id"])
        result.append(OrderItem(**item))
    return result


def create_order(db: Session, data):
    get_by_id(db, User, data.user_id)
    items = make_items(db, data.model_dump()["items"])
    order = Order(user_id=data.user_id, items=items)
    return save(db, order)


def update_order(db: Session, order: Order, data):
    changes = data.model_dump(exclude_unset=True)
    if "user_id" in changes:
        get_by_id(db, User, changes["user_id"])
        order.user_id = changes["user_id"]
    if "items" in changes:
        order.items = make_items(db, changes["items"])
    return save(db, order)
