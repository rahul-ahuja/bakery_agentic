import operator
from typing_extensions import TypedDict, Annotated, Literal
from datetime import datetime, timedelta
from config import default_currency, default_vat
#import pycountry
import re
from datetime import datetime
from langgraph.types import Command, interrupt

class MaterialsInfo(TypedDict, total=False):
    system_messages: Annotated[list, operator.add]
    error_messages: Annotated[list, operator.add]
    job_type: Literal["cupcakes", "cake", "pastry_box"]


def greeting_node(state: MaterialsInfo):
    """Greet the user """
    print('BAKERY QUOTATION SYSTEM')
    print("WELCOME! Let's gather the details for your order. \n")
    return Command(update={"system_messages": [("WELCOME! Let's gather the details for your order. ")]})

