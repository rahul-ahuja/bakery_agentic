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