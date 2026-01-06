from materials_nodes import MaterialsInfo, greeting_node, job_type_node, quantity_node, due_date_node
from materials_nodes import customer_node, currency_node, vat_node, email_node, confirmation_router
from tools_nodes import bom_node, db_query_node, pricing_node, rendering_node
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from PIL import Image
import io

workflow = StateGraph(MaterialsInfo)

#add material nodes to the graph
workflow.add_node("greetings", greeting_node)
workflow.add_node("job_type", job_type_node)
workflow.add_node("quantity", quantity_node)
workflow.add_node("due_date", due_date_node)
workflow.add_node("customer", customer_node)
workflow.add_node("currency", currency_node)
workflow.add_node("vat", vat_node)
workflow.add_node("email", email_node)
workflow.add_node("rendering", rendering_node)

#add tool nodes to the graph
workflow.add_node("bom", bom_node)
workflow.add_node("db_query", db_query_node)
workflow.add_node("pricing", pricing_node)

#add edges of materials to the graph
workflow.add_edge(START, "greetings")
workflow.add_edge("greetings", "job_type")
workflow.add_edge("job_type", "quantity")
workflow.add_edge("quantity", "currency")
workflow.add_edge("currency", "vat")
workflow.add_edge("vat", "customer")
workflow.add_edge("customer", "due_date")
workflow.add_edge("due_date", "email")


#add edges with tools to the graph
workflow.add_edge("quantity", "bom")
workflow.add_edge("bom", "db_query")
workflow.add_edge("db_query", "pricing")
workflow.add_edge("rendering", END)

#edges of materials and tools
workflow.add_edge("vat", "pricing")
workflow.add_edge("pricing", "due_date")
#workflow.add_edge("due_date", "rendering")
workflow.add_conditional_edges("email", confirmation_router, {"proceed": "rendering", "cancel": END})

app = workflow.compile(checkpointer=InMemorySaver())

DISPLAY = True
# display the image
if DISPLAY:
    png_bytes = app.get_graph().draw_mermaid_png()
    img = Image.open(io.BytesIO(png_bytes))
    img.show()
