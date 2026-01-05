import asyncio
from materials import MaterialsInfo
from graph import app
from langgraph.types import Command

config = {"configurable": {"thread_id": "form-1"}}
state: MaterialsInfo = {}

def main():
    result = app.invoke(state, config=config)

    while "__interrupt__" in result:
        interrupt_obj = result["__interrupt__"][0]
        node_id = interrupt_obj.id
        prompt = interrupt_obj.value

        user_input = input(prompt)
        result = app.invoke(Command(resume={node_id: user_input}), config=config)

        print("\nFINAL STATE:")
        print(result)

if __name__ == "__main__":
    main()