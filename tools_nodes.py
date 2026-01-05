import requests
from materials_nodes import MaterialsInfo
from langgraph.types import Command
from langgraph.graph import END
from config import material_database_path
import os
import sqlite3

def bom_node(state: MaterialsInfo):
    """Call the BOM API to get material and labour hours"""

    job_type = state["job_type"]
    quantity = state["quantity"]

    try:
        payload = {'job_type': job_type, 'quantity': quantity}
        headers = {'accept': 'application/json', 'Content-Type': 'application/json'}

        response = requests.post('http://0.0.0.0:8000/estimate', json=payload, headers=headers)
        response.raise_for_status()

        bom_data = response.json()
        
        #print(f'Labor hours: ', bom_data['labor_hours'])
        #print('bom_data materials: ', bom_data['materials'])
        return Command(update={"bom_data": bom_data})
    
    except requests.exceptions.RequestException as e:
        return Command(update={"error_messages": [("system", f"Please ensure the API server is running. BOM API error: {e}")]},
                       goto=END)
    

def db_query_node(state: MaterialsInfo):
    """Query SQLite database for material costs."""
    
    bom_data = state["bom_data"]
    if not bom_data:
        return Command(update={"error_messages": [("system", f"No BOM data available")]}, goto=END)
    
    try:
        if not os.path.exists(material_database_path):
            #print(" No database file exists in the given path")
            return Command(update={"error_messages": [("system", f"No database file exists in the given path")]}, 
                           goto=END)
        
        # Extract material names from BOM
        material_names = [m['name'] for m in bom_data['materials']]
        with sqlite3.connect(material_database_path) as conn: 
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            rows = []
            # Query for all materials
            for material in material_names:
                #print('Material to query from DB: ', material)

                query = f"SELECT * FROM materials WHERE name='{material}'"
                cursor.execute(query)

                for row in cursor.fetchall():
                    if len(row) > 0:
                        rows.append(dict(row))
                    else:
                        return Command(update={"error_messages": 
                                   [("system", f"Missing materials in database. Please add these materials to the database before proceeding.")]}, 
                           goto=END)
        

        updated_materials_db = {}
        for row in rows:
            updated_materials_db[row['name']] = {'unit': row['unit'], 'unit_cost': row['unit_cost'], 
                                                'currency': row['currency'], 'last_updated': row['last_updated']}

        #print('Retrived Material info from DB Query ', updated_materials_db)
        return Command(update={"materials_db": updated_materials_db})
        
    except sqlite3.Error as e:
        return Command(update={"error_messages": [("system", f"Database error: {e} Please ensure materials.db exists and has the correct schema.")]}, goto=END)