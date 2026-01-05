from materials import MaterialsInfo, greeting_node, job_type_node, quantity_node, due_date_node
from materials import customer_node, currency_node, vat_node, email_node
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from PIL import Image
import io

workflow = StateGraph(MaterialsInfo)

#add nodes to the graph
workflow.add_node("greetings", greeting_node)
workflow.add_node("job_type", job_type_node)
workflow.add_node("quantity", quantity_node)
workflow.add_node("due_date", due_date_node)
workflow.add_node("customer", customer_node)
workflow.add_node("currency", currency_node)
workflow.add_node("vat", vat_node)
workflow.add_node("email", email_node)

#add edges to the graph
workflow.add_edge(START, "greetings")
workflow.add_edge("greetings", "job_type")
workflow.add_edge("job_type", "quantity")
workflow.add_edge("quantity", "due_date")
workflow.add_edge("due_date", "customer")
workflow.add_edge("customer", "currency")
workflow.add_edge("currency", "vat")
workflow.add_edge("vat", "email")
workflow.add_edge("email", END)

app = workflow.compile(checkpointer=InMemorySaver())

DISPLAY = True
# display the image
if DISPLAY:
    png_bytes = app.get_graph().draw_mermaid_png()
    img = Image.open(io.BytesIO(png_bytes))
    img.show()
