import sqlite3
from config import order_database_path, material_database_path
from sqlalchemy import create_engine, Column, Integer, String, Float, DateTime, MetaData, Table
from sqlalchemy.orm import declarative_base, Session
from datetime import datetime
import argparse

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
order_db_engine = create_engine(f"sqlite:///{order_database_path}", echo=False)

def create_order_table():
    """Create orders table if it doesn't exist."""
    Base.metadata.create_all(order_db_engine)

def insert_order(customer, email, due_date, job_type, quantity, currency, vat_percentage):
    """Insert a new order"""
    with Session(order_db_engine) as session:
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
    
material_db_engine = create_engine(f"sqlite:///{material_database_path}", echo=False)
metadata = MetaData()

materials_table = Table('materials', metadata, autoload_with=material_db_engine)

def insert_material(material_name, unit, unit_cost):
    """Insert a material"""
    try:
        with Session(material_db_engine) as session:
            result = session.execute(materials_table.insert().values(
                name=material_name,
                unit=unit,
                unit_cost=unit_cost,
                currency="GBP",
                last_updated=datetime.now()
            ))

            session.commit()
            material_number = result.lastrowid
            return f"Material #{material_number} created successfully!"
    
    except Exception as e:
        session.rollback()
        print(f"Error: {e}")
        return None
        
    finally:
        session.close()

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="insert new material into the material table")
    parser.add_argument("--material", type=str)
    parser.add_argument("--unit", type=str, help="unit examples can kg, g, ml, l")
    parser.add_argument("--cost", type=float)
    args = parser.parse_args()


    insert_material(material_name=args.material, 
                    unit=args.unit, 
                    unit_cost=args.cost)