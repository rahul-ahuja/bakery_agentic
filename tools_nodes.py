import requests
from materials_nodes import MaterialsInfo
from langgraph.types import Command
from langgraph.graph import END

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