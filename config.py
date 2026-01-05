import os
from dotenv import load_dotenv

load_dotenv()

default_vat = float(os.getenv("VAT_PCT"))
default_currency = os.getenv("CURRENCY")
material_database_path = os.getenv("MATERIAL_DATABASE_PATH")
order_database_path = os.getenv("ORDER_DATABASE_PATH")
template_path = os.getenv("TEMPLATE_PATH")
labor_rate = float(os.getenv("LABOR_RATE")) 
markup_pct = float(os.getenv("MARKUP_PCT"))
