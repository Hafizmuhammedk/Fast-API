from fastapi import Depends, FastAPI 
from fastapi.middleware.cors import CORSMiddleware
from models import product
from database import engine, sessionlocal
import database_models
from sqlalchemy.orm import Session

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:3000"],
    allow_methods=["*"]
    

)
database_models.Base.metadata.create_all(bind=engine)


@app.get("/")
def greet():
    return "welcome" 


products = [
    product(id=1, name="phone", description="budget phone",
            price=99.0, quantity=10),
    product(id=2, name="laptop", description="budget laptop",
            price=999.0, quantity=10),
    product(id=3, name="pc", description="budget pc",
            price=989.0, quantity=10),
    product(id=4, name="rtx", description="rtx 5090",
            price=9999.0, quantity=10)
]


def get_db():
    db = sessionlocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    db = sessionlocal()

    count = db.query(database_models.product).count
    if count == 0:
        for product in products:
            db.add(database_models.product(**product.model_dump()))

    db.commit()


init_db()


@app.get("/products")
def get_all_products(db: Session = Depends(get_db)):
    db_products = db.query(database_models.product).all()
    
    return db_products


@app.get("/products/{id}")
def get_product_by_id(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.product).filter(database_models.product.id == id).first()
    if db_product:
            return db_product
    return "product not found"


@app.post("/products")
def add_product(product: product, db: Session = Depends(get_db)):
    db.add(database_models.product(**product.model_dump()))
    db.commit()
    return product


@app.put("/products/{id}")
def update_product(id: int, product: product, db: Session = Depends(get_db)):
    db_product = db.query(database_models.product).filter(database_models.product.id == id).first()
    if db_product:
        db_product.name = product.name
        db_product.description = product.description
        db_product.price = product.price
        db_product.quantity = product.quantity
        db.commit()
        return "updated"
    else:
        return "no found"


@app.delete("/products/{id}")
def delete_product(id: int, db: Session = Depends(get_db)):
    db_product = db.query(database_models.product).filter(database_models.product.id == id).first()
    if db_product:
        db.delete(db_product)
        db.commit()
        return "product delete"
    else:
        return"not found"
