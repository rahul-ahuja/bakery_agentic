import asyncio
from workflow.materials_nodes import MaterialsInfo
from workflow.graph import app
from langgraph.types import Command
import logging

logging.basicConfig(
    filename='app.log',
    level=logging.DEBUG, # Log all messages including DEBUG
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    filemode='a' # 'a' for append (default), 'w' to overwrite each run
)
config = {"configurable": {"thread_id": "form-1"}}
state: MaterialsInfo = {}


async def main():
    result = await app.ainvoke(state, config=config)

    while "__interrupt__" in result:
        interrupt_obj = result["__interrupt__"][0]
        node_id = interrupt_obj.id
        prompt = interrupt_obj.value
        
        print("\n")
        user_input = input(prompt)
        print("\n")
        
        result = await app.ainvoke(Command(resume={node_id: user_input}), config=config)

    logging.info(result)

if __name__ == "__main__":
    asyncio.run(main())