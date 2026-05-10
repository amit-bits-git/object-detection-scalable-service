from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict
from sqlalchemy import create_engine, Column, Integer, String
from sqlalchemy.orm import declarative_base, sessionmaker
import os

app = FastAPI()


DB_URL = os.getenv(
    "DATABASE_URL", "postgresql://admin:password@postgres-db:5432/inventorydb"
)
engine = create_engine(DB_URL)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


class InventoryItem(Base):
    __tablename__ = "inventory"
    id = Column(Integer, primary_key=True, index=True)
    item_label = Column(String, unique=True, index=True)
    stock_count = Column(Integer, default=0)


Base.metadata.create_all(bind=engine)


class UpdateRequest(BaseModel):
    items: Dict[str, int]


@app.post("/inventory/update")
def update_inventory(request: UpdateRequest):
    db = SessionLocal()
    try:
        for label, count in request.items.items():
            item = (
                db.query(InventoryItem)
                .filter(InventoryItem.item_label == label)
                .first()
            )
            if item:
                item.stock_count += count
            else:
                new_item = InventoryItem(item_label=label, stock_count=count)
                db.add(new_item)
        db.commit()
        return {"status": "success"}
    finally:
        db.close()


@app.get("/inventory")
def get_inventory():
    db = SessionLocal()
    try:
        items = db.query(InventoryItem).all()
        return {item.item_label: item.stock_count for item in items}
    finally:
        db.close()
