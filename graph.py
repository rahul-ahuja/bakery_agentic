from materials import MaterialsInfo, greeting_node, job_type_node
from langgraph.graph import StateGraph, START, END
from langgraph.checkpoint.memory import InMemorySaver
from PIL import Image
import io

workflow = StateGraph(MaterialsInfo)

#add nodes to the graph
workflow.add_node("greetings", greeting_node)
workflow.add_node("job_type", job_type_node)

#add edges to the graph
workflow.add_edge(START, "greetings")
workflow.add_edge("greetings", "job_type")
workflow.add_edge("job_type", END)

app = workflow.compile(checkpointer=InMemorySaver())

DISPLAY = True
# display the image
if DISPLAY:
    png_bytes = app.get_graph().draw_mermaid_png()
    img = Image.open(io.BytesIO(png_bytes))
    img.show()
