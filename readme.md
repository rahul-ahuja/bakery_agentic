## 1. Folder Structure 

```
├── db
│   ├── db_script.py  
│   ├── materials.sqlite
│   ├── orders.db
├── out   
│   ├──  # rendered md files
├── resources   
│   ├── bakery_pricing_tool             # folder containing dockerized FASTAPI BOM API 
│   ├── quote_template.md        
├── workflow
│   ├── graph.py                        # script to define langgraph workflow          
│   ├── materials_nodes.py              # script to define langgraph nodes
│   ├── tools_nodes.py                  # script to define langgraph tools
├── helper
│   ├── sql_query.py
│   ├── utils.py     
├── config.py         
├── requirements.txt    # packages to be installed
├── readme.md          
├── environment.yml     # conda environment to setup the python environment
├── app.log             # logging the HTTP requests and response
└── .gitignore          # files to ignore during commits
```


## 2. Overview

Build a small agent that proactively gathers job details from a user and then orchestrates three simple 
tools to produce a professional quotation document for a bakery order.
Tools/resources integrated: 

1) SQL material-costs DB
2) Pricing/BOM tool API (very simple)
3) Quotation template (fill and export)

The agent should ask missing details, call tools, calculate prices, and output a ready-to-send quote.

## 3. Setting up the project by conda

```
conda env create -f environment.yml
conda activate bakery
```

## 4. Setup the BOM API

```
cd resources/bakery_pricing_tool/bakery_pricing_tool/
docker compose build --no-cache && docker compose up
```

## 5. Run the app from the main repository

```
python main.py
```

## 6. Change the default values such as rates or percentage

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

Alternatively you can export above into the terminal as an environment variables

## 7. Add a new material. Below is an example

```
python -m db.db_script --material 'banana' --unit 'g' --cost 0.4
```

## 8. Add a new job type using HTTP POST Request and then run GET request to see the list of job types by the BOM API

```
curl -X POST http://localhost:8000/job-types   -H "Content-Type: application/json"   -d '{
    "job_type": "cookies",
    "quantity": 1,
    "materials": [
      {"name": "flour", "unit": "kg", "qty": 0.15},
      {"name": "sugar", "unit": "kg", "qty": 0.10},
      {"name": "butter", "unit": "kg", "qty": 0.08},
      {"name": "eggs", "unit": "each", "qty": 1.0}
    ],
    "labor_hours": 0.30
  }'
```

```
curl http://localhost:8000/job-types
```


## 9. Limitations

```

i. Monitoring, Debugging and Analyzing tools and visualization dashboard for observability. 
Tools like LangSmith, Langfuse are useful. 

ii. Works locally only. There's no gurantee that this app will work on someone else's machine. 
We can dockerize the app for reproducubility. We can put the web frontend and serve in the internet. 
Cloud platforms like Heroku, AWS or other vendors can be used. 

iii. No scalability. What if there are million of users interacting with the app at the same time. 

iv. The app was build by myself. Software engineering is also about collaboration where we review 
and test each other's codes. Opening of Pull Requests and Issues on Github are some of the ways 
to collaborate.   

v. No thorough testing has been done. Unit tests, Integration tests, Stress Tests. 
CI/CD pipelines should be configured

vi. Application security concerns if deployed into the internet

```