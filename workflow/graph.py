from workflow.materials_nodes import MaterialsInfo, greeting_node, job_type_node, quantity_node, due_date_node
from workflow.materials_nodes import customer_node, currency_node, vat_node, email_node, confirmation_router
from workflow.tools_nodes import bom_node, db_query_node, pricing_node, rendering_node
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from PIL import Image
import io

builder = StateGraph(MaterialsInfo)

#add material nodes to the graph
builder.add_node("greetings", greeting_node)
builder.add_node("job_type", job_type_node)
builder.add_node("quantity", quantity_node)
builder.add_node("due_date", due_date_node)
builder.add_node("customer", customer_node)
builder.add_node("currency", currency_node)
builder.add_node("vat", vat_node)
builder.add_node("email", email_node)
builder.add_node("rendering", rendering_node)

#add tool nodes to the graph
builder.add_node("bom", bom_node)
builder.add_node("db_query", db_query_node)
builder.add_node("pricing", pricing_node)

#add edges of materials to the graph
builder.add_edge(START, "greetings")
builder.add_edge("greetings", "job_type")
builder.add_edge("job_type", "quantity")
builder.add_edge("quantity", "currency")
builder.add_edge("currency", "vat")
builder.add_edge("vat", "customer")
builder.add_edge("customer", "due_date")
builder.add_edge("due_date", "email")


#add edges with tools to the graph
builder.add_edge("quantity", "bom")
builder.add_edge("bom", "db_query")
builder.add_edge("db_query", "pricing")
builder.add_edge("rendering", END)

#edges of materials and tools
builder.add_edge("vat", "pricing")
builder.add_edge("pricing", "due_date")
#workflow.add_edge("due_date", "rendering")
builder.add_conditional_edges("email", confirmation_router, {"proceed": "rendering", "cancel": END})

app = builder.compile(checkpointer=InMemorySaver())

DISPLAY = True
# display the image
if DISPLAY:
    png_bytes = app.get_graph().draw_mermaid_png()
    img = Image.open(io.BytesIO(png_bytes))
    img.show()
