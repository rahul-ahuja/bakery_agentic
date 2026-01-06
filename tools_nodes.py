import requests
from materials_nodes import MaterialsInfo
from langgraph.types import Command
from langgraph.graph import END
from config import material_database_path, labor_rate, markup_pct, template_path, order_database_path
from datetime import datetime
import os
import sqlite3
from utils import convert_units, currency_rates
import chevron
from order_db import create_order_table, insert_order
from sqlalchemy import select, Table, MetaData
from sqlalchemy.ext.asyncio import create_async_engine, AsyncSession
from sqlalchemy.exc import SQLAlchemyError
import aiohttp


async def bom_node(state: MaterialsInfo):
    """Call the BOM API to get material and labour hours"""

    job_type = state["job_type"]
    quantity = state["quantity"]

    try:
        payload = {'job_type': job_type, 'quantity': quantity}
        headers = {'accept': 'application/json', 'Content-Type': 'application/json'}

        async with aiohttp.ClientSession() as session:
            async with session.post('http://0.0.0.0:8000/estimate', json=payload, headers=headers) as response:
                response.raise_for_status()
                bom_data = await response.json()
        
        print(f'Labor hours: ', bom_data['labor_hours'])
        print('bom_data materials: ', bom_data['materials'])
        return Command(update={"bom_data": bom_data})
    
    except aiohttp.ClientError as e:
        return Command(update={"error_messages": [("system", f"Please ensure the API server is running. BOM API error: {e}")]},
                       goto=END)
    

async def db_query_node(state: MaterialsInfo):
    """Query SQLite database for material costs."""
    
    bom_data = state["bom_data"]
    if not bom_data:
        return Command(
            update={"error_messages": [("system", "No BOM data available")]}, 
            goto=END
        )
    
    async_engine = create_async_engine(f"sqlite+aiosqlite:///{material_database_path}", echo=False)
    metadata = MetaData()

    async def get_materials_table():
        """Lazy load and reflect the materials table."""
        if 'materials' not in metadata.tables:
            async with async_engine.begin() as conn:
                await conn.run_sync(metadata.reflect, only=['materials'])
        return metadata.tables['materials']
    
    try:
        # Check if database file exists
        if not os.path.exists(material_database_path):
            return Command(
                update={"error_messages": [("system", "No database file exists in the given path")]}, 
                goto=END
            )
        
        # Extract material names from BOM
        material_names = [m['name'] for m in bom_data['materials']]
        
        # Get materials table
        materials = await get_materials_table()
        
        updated_materials_db = {}
        
        # Query database using SQLAlchemy
        async with AsyncSession(async_engine) as session:
            # Query all materials at once (more efficient)
            stmt = select(materials).where(materials.c.name.in_(material_names))
            result = await session.execute(stmt)
            
            for row in result:
                updated_materials_db[row.name] = {
                    'unit': row.unit,
                    'unit_cost': row.unit_cost,
                    'currency': row.currency,
                    'last_updated': row.last_updated
                }
        
        # Check if any materials are missing
        found_materials = set(updated_materials_db.keys())
        missing_materials = set(material_names) - found_materials
        
        if missing_materials:
            return Command(
                update={"error_messages": [
                    ("system", f"Missing materials in database: {', '.join(missing_materials)}. "
                              "Please add these materials to the database before proceeding.")
                ]}, 
                goto=END
            )
        
        print('Retrieved Material info from DB Query:', updated_materials_db)
        return Command(update={"materials_db": updated_materials_db})
        
    except SQLAlchemyError as e:
        return Command(
            update={"error_messages": [
                ("system", f"Database error: {e}. Please ensure materials.db exists and has the correct schema.")
            ]}, 
            goto=END
        )
    
def pricing_node(state: MaterialsInfo):
    """Calculate all pricing componenets"""

    bom_data = state['bom_data']
    materials_info = state['materials_db']

    if not (bom_data and materials_info):
        return Command(update={"error_messages": [("system", f"Missing BOM or material costs data")]},
                       goto=END)


    currency_rate = currency_rates(state['currency'])
    lines = []
    materials_subtotal = 0.0
    subtotal = 0.0
    for bom_material in bom_data['materials']:
        bom_material_name = bom_material['name']
        material_info = materials_info[bom_material_name]
        material_qty = bom_material['qty']
        bom_material_unit = bom_material['unit']
        material_unit_cost = material_info['unit_cost'] * currency_rate
        db_material_unit = material_info['unit']
        line_cost = material_qty * convert_units(unit_cost=material_unit_cost, bom_unit=bom_material_unit, db_unit=db_material_unit)
        materials_subtotal += line_cost

        lines.append({
                'name': bom_material_name,
                'qty': material_qty,
                'unit': bom_material_unit,
                'unit_cost': material_unit_cost,
                'line_cost': line_cost
            })
        
    labor_cost = labor_rate * bom_data['labor_hours'] * currency_rate
    subtotal = materials_subtotal + labor_cost
    price_before_vat = subtotal * (1+markup_pct)
    total_cost = price_before_vat * (1 + state['vat_pct'])
    unit_price = total_cost / state['quantity']
    
    #print('materials subtotal : ', materials_subtotal)
    #print('unit price : ', unit_price)
    pricing = {"unit_price": unit_price, "materials_subtotal": materials_subtotal, 
                           "labor_cost": labor_cost, "subtotal_cost": subtotal, 
                           "price_before_vat": price_before_vat, "total_cost": total_cost,
                           'lines': lines}

    return Command(update={"pricing": pricing})


def rendering_node(state: MaterialsInfo):
    """Render the quotation using a template file"""

    if not os.path.exists(order_database_path):
        create_order_table()

    quote_id = insert_order(customer = state['customer'], 
                            email = state['email'], 
                            due_date = state['due_date'], 
                            job_type = state['job_type'], 
                            quantity = state['quantity'], 
                            currency = state['currency'], 
                            vat_percentage = state['vat_pct'])
    
    pricing = state['pricing']
    data_map = {
        'customer_name': state['customer'],
        'quantity': state['quantity'],
        'unit_price': f"{pricing['unit_price']:.2f}",
        'due_date': state['due_date'],
        'vat_pct': f"{state['vat_pct'] * 100:.2f}",
        'quote_date': datetime.now().strftime('%Y-%m-%d'),
        'valid_until': state['due_date'],
        'company_name': state['customer'],
        'quote_id': quote_id, 
        'job_type': state['job_type'],
        'currency': state["currency"],
        'materials_subtotal': f"{pricing['materials_subtotal']:.2f}",
        'labor_cost': f"{pricing['labor_cost']:.2f}",
        'labor_rate': float(os.getenv("LABOR_RATE")),
        'labor_hours': state['bom_data']['labor_hours'],
        'subtotal': f"{pricing['subtotal_cost']:.2f}",
        'markup_pct': f"{markup_pct * 100:.2f}",
        'markup_value': f"{(pricing['subtotal_cost'] * markup_pct):.2f}",
        'price_before_vat': f"{pricing['price_before_vat']:.2f}",
        'vat_value': f"{(pricing['price_before_vat'] * state['vat_pct']):.2f}",
        'total': f"{pricing['total_cost']:.2f}",
        'lines': pricing['lines'],
        'notes': f"The currency exchange rate applied at today's rate 1 GBP equal to {currency_rates(state['currency']):.4f} {state['currency']},"
    }   

    # Render the whole file at once
    with open(template_path, 'r') as f:
        render_file = chevron.render(f, data_map)
        print("\nDisplaying the calculations summary")
        print(render_file)

    os.makedirs('./out', exist_ok=True)
    template_rendered_path = f"./out/quote_{data_map['quote_id']}.md"
    with open(template_rendered_path, 'w') as f:
        f.write(render_file)
    
    print("Quotation rendered and saved to: ", template_rendered_path)
    return Command(goto=END)