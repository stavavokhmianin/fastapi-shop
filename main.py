import time

from fastapi import Depends, FastAPI, HTTPException, Query, Request
from sqlalchemy.orm import Session

import repository
import schemas
from database import Base, engine, get_db
from models import Order, Product, User


Base.metadata.create_all(engine)
app = FastAPI(title="Интернет-магазин")


@app.middleware("http")
async def add_process_time(request: Request, call_next):
    start = time.perf_counter()
    response = await call_next(request)
    response.headers["X-Process-Time"] = str(time.perf_counter() - start)
    return response


@app.post("/users", response_model=schemas.UserResponse, status_code=201, tags=["Users"])
def create_user(data: schemas.UserCreate, db: Session = Depends(get_db)):
    user = User(**data.model_dump())
    return repository.save(db, user)


@app.get("/users", response_model=list[schemas.UserResponse], tags=["Users"])
def get_users(db: Session = Depends(get_db)):
    return repository.get_users(db)


@app.get("/users/{id}", response_model=schemas.UserResponse, tags=["Users"])
def get_user(id: int, db: Session = Depends(get_db)):
    return repository.get_by_id(db, User, id)


@app.patch("/users/{id}", response_model=schemas.UserResponse, tags=["Users"])
def update_user(id: int, data: schemas.UserUpdate, db: Session = Depends(get_db)):
    user = repository.get_by_id(db, User, id)
    return repository.update(db, user, data)


@app.delete("/users/{id}", status_code=204, tags=["Users"])
def delete_user(id: int, db: Session = Depends(get_db)):
    user = repository.get_by_id(db, User, id)
    repository.delete(db, user)


@app.post("/products", response_model=schemas.ProductResponse, status_code=201, tags=["Products"])
def create_product(data: schemas.ProductCreate, db: Session = Depends(get_db)):
    product = Product(**data.model_dump())
    return repository.save(db, product)


@app.get("/products", response_model=list[schemas.ProductResponse], tags=["Products"])
def get_products(min_price: float | None = Query(None, ge=0), db: Session = Depends(get_db)):
    return repository.get_products(db, min_price)


@app.get("/products/{id}", response_model=schemas.ProductResponse, tags=["Products"])
def get_product(id: int, db: Session = Depends(get_db)):
    return repository.get_by_id(db, Product, id)


@app.patch("/products/{id}", response_model=schemas.ProductResponse, tags=["Products"])
def update_product(id: int, data: schemas.ProductUpdate, db: Session = Depends(get_db)):
    product = repository.get_by_id(db, Product, id)
    return repository.update(db, product, data)


@app.delete("/products/{id}", status_code=204, tags=["Products"])
def delete_product(id: int, db: Session = Depends(get_db)):
    product = repository.get_by_id(db, Product, id)
    if product.order_items:
        raise HTTPException(409, "Товар есть в заказе")
    repository.delete(db, product)


@app.post("/orders", response_model=schemas.OrderResponse, status_code=201, tags=["Orders"])
def create_order(data: schemas.OrderCreate, db: Session = Depends(get_db)):
    return repository.create_order(db, data)


@app.get("/orders", response_model=list[schemas.OrderResponse], tags=["Orders"])
def get_orders(db: Session = Depends(get_db)):
    return repository.get_orders(db)


@app.get("/orders/{id}", response_model=schemas.OrderResponse, tags=["Orders"])
def get_order(id: int, db: Session = Depends(get_db)):
    return repository.get_by_id(db, Order, id)


@app.patch("/orders/{id}", response_model=schemas.OrderResponse, tags=["Orders"])
def update_order(id: int, data: schemas.OrderUpdate, db: Session = Depends(get_db)):
    order = repository.get_by_id(db, Order, id)
    return repository.update_order(db, order, data)


@app.delete("/orders/{id}", status_code=204, tags=["Orders"])
def delete_order(id: int, db: Session = Depends(get_db)):
    order = repository.get_by_id(db, Order, id)
    repository.delete(db, order)
