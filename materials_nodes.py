import operator
from typing_extensions import TypedDict, Annotated, Literal
from datetime import datetime, timedelta
from config import default_currency, default_vat
import pycountry
import re
from datetime import datetime
from langgraph.types import Command, interrupt

class MaterialsInfo(TypedDict, total=False):
    system_messages: Annotated[list, operator.add]
    error_messages: Annotated[list, operator.add]
    job_type: Literal["cupcakes", "cake", "pastry_box"]
    quantity: int
    due_date: datetime.date
    customer: str
    currency: str
    vat_pct: float
    email: str
    bom_data: dict
    materials_db: dict
    pricing: dict
    confirm: str

def greeting_node(state: MaterialsInfo):
    """Greet the user """
    print('BAKERY QUOTATION SYSTEM')
    print("WELCOME! Let's gather the details for your order. \n")
    return Command(update={"system_messages": [("WELCOME! Let's gather the details for your order. ")]})


def job_type_node(state: MaterialsInfo):
    """Collect job type from user"""
    if state.get("job_type") is None:
        job_type = interrupt("Enter job type (cupcakes, cake, pastry_box): ").strip().lower()
        state["job_type"] = job_type

    job_type = state["job_type"]

    while job_type not in ["cupcakes", "cake", "pastry_box"]:
        job_type = interrupt("\nEnter job type (cupcakes, cake, pastry_box): ").strip().lower()
        state["job_type"] = job_type

    return Command(update={"job_type": job_type})


def quantity_node(state: MaterialsInfo):
    """Collect quantity from user."""
    if state.get("quantity") is None:
        quantity = interrupt("Enter quantity: ").strip()
        state["quantity"] = quantity

    quantity = state["quantity"]

    while True:
        try:
            quantity = int(quantity)
            if quantity <= 0:
                quantity = interrupt("Quantity must be positive: ")
            else:
                break
        except ValueError as e:
            quantity = interrupt(f"Please enter a valid number for quantity: ")

    return Command(update={"quantity": quantity})


def due_date_node(state: MaterialsInfo):
    """Collect due date from user."""
    
    if state.get("due_date") is None:
        due_date = interrupt("Enter due date (YYYY-MM-DD): ").strip()
        state["due_date"] = due_date

    due_date = state["due_date"]

    while True:
        try:
            due_date_dt = datetime.strptime(due_date, "%Y-%m-%d").date()
            current_date = datetime.now().date()
            if due_date_dt >= (current_date + timedelta(days=30)) and due_date_dt <= (current_date + timedelta(days=365))  :
                due_date = due_date_dt
                break
            else:
                due_date = interrupt("Due date must be at least after 30 days from now and within a year: ")
        except ValueError:
            due_date = interrupt("Invalid date format. Please use YYYY-MM-DD: ")

    return Command(update={"due_date": due_date})


def customer_node(state: MaterialsInfo):
    """Collect customer name from user."""
    if state.get("customer") is None:
        customer = interrupt("Enter customer name: ").strip()
        state["customer"] = customer

    customer = state["customer"]

    return Command(update={"customer": customer})


def currency_node(state: MaterialsInfo):
    """Collect currency code."""
    if state.get("currency") is None:
        currency_code = interrupt("Enter currency Example: USD, EUR, GBP: ").strip().upper()
        state["currency"] = currency_code

    currency_code = state["currency"]

    while True:
        if not currency_code or str(currency_code) == "":
            currency = default_currency
            break
        else:
            currency_field = pycountry.currencies.get(alpha_3=currency_code.strip().upper())
            if currency_field:
                currency = currency_field.alpha_3
                break
            else:
                currency_code = interrupt("Please enter a valid currency code: ").strip().upper()
                state["currency"] = currency_code

    return Command(update={"currency": currency})


def vat_node(state: MaterialsInfo):
    # collect vat
    if state.get("vat_pct") is None:
        vat_pct = interrupt("Enter VAT percentage. Please enter a number (e.g., 20 for 20%): ").strip()
        state["vat_pct"] = vat_pct

    vat_pct = state["vat_pct"]

    while True:
        try:
            if not vat_pct or str(vat_pct).strip() == "":
                vat_pct = default_vat
            else:
                vat_value = float(vat_pct)
                # If they entered a percentage (20) convert to decimal (0.20)
                if vat_value >= 1:
                    vat_pct = vat_value / 100
                    break
                elif 0 <= vat_value < 1:
                    vat_pct = vat_value
                    break
                else:
                    vat_pct = interrupt("Enter VAT percentage. Please enter a number (e.g., 20 for 20%): ")
        except (ValueError, TypeError):
            vat_pct = interrupt("Enter VAT percentage. Please enter a number (e.g., 20 for 20%): ")
    return Command(update={"vat_pct": vat_pct})


def email_node(state: MaterialsInfo):
    """Collect email from user."""
    if state.get("email") is None:
        email = interrupt("Enter customer email: ").strip()
        state["email"] = email

    email = state["email"]

    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'

    while not re.fullmatch(pattern, email):
        email = interrupt("Please enter a valid email address: ").strip()
        state["email"] = email

    return Command(update={"email": email})


def confirmation_router(state: MaterialsInfo) -> str:
    """Route based on user confirmation."""

    if state.get("confirm") is None:
        confirm = input("Please confirm to proceed (yes/no): ").lower().strip()
        state["confirm"] = confirm

    confirm = state["confirm"]
    
    if confirm in ['yes', 'y']:
        print("Proceeding with quotation generation...\n")
        return "proceed"
    else:
        print("Quotation cancelled. Exiting process.")
        return "cancel"
