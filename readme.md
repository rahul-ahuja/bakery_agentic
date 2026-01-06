## 1. Overview

Check out Agentic Quotation Mini-assessment (bakery).pdf file for overview

## 2. Setting up the project by conda

```
conda env create -f environment.yml
conda activate bakery
```
## 3. Setup the BOM API

```
cd resources/bakery_pricing_tool/bakery_pricing_tool/docker-compose.yml
docker compose up
```


## 3. Run the app from the main repository
```
python frontend.py
```

## 4. Change the default values such as rates or percentage

Create .env file with the following content;
```
MATERIAL_DATABASE_PATH=XX
ORDER_DATABASE_PATH=XX
TEMPLATE_PATH=XX
LABOR_RATE=XX
MARKUP_PCT=XX
VAT_PCT=XX
CURRENCY=XX
```
Alternatively you can export above into the terminal as an environmental variables

