import sqlite3
from config import order_database_path
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime

Base = declarative_base()

class Order(Base):
    __tablename__ = 'orders'
    
    order_number = Column(Integer, primary_key=True, autoincrement=True)
    customer = Column(String, nullable=False)
    email = Column(String, nullable=False)
    due_date = Column(DateTime, nullable=True)
    job_type = Column(String, nullable=False)
    quantity = Column(Integer, nullable=False)
    currency = Column(String, nullable=False)
    vat_percentage = Column(Float, nullable=False)

# Create engine
engine = create_engine(f"sqlite:///{order_database_path}", echo=False)

def create_order_table():
    """Create orders table if it doesn't exist."""
    Base.metadata.create_all(engine)

def insert_order(customer, email, due_date, job_type, quantity, currency, vat_percentage):
    """Insert a new order using SQLAlchemy."""
    with Session(engine) as session:
        new_order = Order(
            customer=customer,
            email=email,
            due_date=due_date,
            job_type=job_type,
            quantity=quantity,
            currency=currency,
            vat_percentage=vat_percentage
        )
        session.add(new_order)
        session.commit()
        session.refresh(new_order)  # Get the auto-generated order_number
        return new_order.order_number