from fastapi import FastAPI
import pandas as pd
from pathlib import Path
from fastapi import Query, HTTPException
from pydantic import BaseModel, Field
from datetime import date
from typing import Optional, Literal

DATA_FILE = Path(__file__).parent.parent / "orders_clean.csv"

app = FastAPI(title="QuickBite API")

@app.get("/health")
def health_check():
    return {"status": "ok"}


@app.get("/records")
def get_records(
    limit: int = Query(default=10, ge=1, le=100),
    offset: int = Query(default=0, ge=0),
    city: Optional[str] = None
):
    if not DATA_FILE.exists():
        raise HTTPException(
            status_code=503,
            detail="Cleaned dataset not available. Run clean_data.py first."
        )

    df = pd.read_csv(DATA_FILE)

    # Filter records by city if provided
    if city:
        df = df[
            df["city"].str.strip().str.lower() == city.strip().lower()
        ]

    total = len(df)

    # Apply pagination
    df = df.iloc[offset:offset + limit]

    # Replace missing values with JSON null
    df = df.astype(object).where(pd.notna(df), None)

    return {
        "total": total,
        "limit": limit,
        "offset": offset,
        "records": df.to_dict(orient="records")
    }


class Order(BaseModel):
    order_id: str
    customer_id: str
    customer_name: str
    phone: Optional[str] = None
    order_date: date
    city: str
    category: str
    item: str
    quantity: int = Field(gt=0)
    unit_price: float = Field(gt=0)
    discount_pct: int = Field(ge=0, le=100)
    order_total: float = Field(ge=0)
    payment_method: Optional[str] = None
    delivery_time_min: Optional[float] = Field(default=None, gt=0)
    rating: Optional[float] = Field(default=None, ge=1, le=5)
    order_status: Literal["Delivered", "Cancelled"]


@app.post("/records", status_code=201)
def create_record(order: Order):

    if not DATA_FILE.exists():
        raise HTTPException(
            status_code=503,
            detail="Cleaned dataset not available. Run clean_data.py first."
        )

    df = pd.read_csv(DATA_FILE)

    # Check for duplicate order ID
    if order.order_id in df["order_id"].astype(str).values:
        raise HTTPException(
            status_code=409,
            detail="Order ID already exists"
        )

    # Convert validated input into a dictionary
    new_order = order.model_dump(mode="json")

    # Add the new record
    new_df = pd.DataFrame([new_order])
    df = pd.concat([df, new_df], ignore_index=True)

    # Save updated data
    df.to_csv(DATA_FILE, index=False)

    return {
        "message": "Order created successfully",
        "record": new_order
    }
