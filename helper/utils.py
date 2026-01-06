import requests

def currency_rates(currency_code):
    try:
        response = requests.get(f'https://open.er-api.com/v6/latest/GBP')
        response.raise_for_status()
        data = response.json()
        rate = data['rates'][currency_code]
        return rate
    except requests.exceptions.RequestException as e:
        print(f'Error fetching exchange rate: {e} Using the mocked  rate of 1.35 for GBP to {currency_code}.')
        return 1.35  # Mocked rate for testing purposes

def convert_units(unit_cost, bom_unit, db_unit):
    if bom_unit == db_unit:
        return unit_cost
    else:
        conversions = {('g', 'kg'): 0.001, ('kg', 'g'): 1000, ('ml', 'L'): 0.001, ('L', 'ml'): 1000,}
        key = (db_unit, bom_unit) # (unit from, unit into)
    if key in conversions:
        return unit_cost * conversions[key]
    return unit_cost