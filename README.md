# Bybit PnL ETL Pipeline

![Python](https://img.shields.io/badge/Python-3.11-blue?logo=python)
![Azure](https://img.shields.io/badge/Azure-Blob%20%7C%20Key%20Vault%20%7C%20ACI-0078D4?logo=microsoftazure)
![Docker](https://img.shields.io/badge/Docker-containerized-2496ED?logo=docker)
![Power BI](https://img.shields.io/badge/Power%20BI-Dashboard-F2C811?logo=powerbi)
![Bybit](https://img.shields.io/badge/Bybit-API%20v5-F7A600)

An end-to-end automated data pipeline that extracts daily closed Profit & Loss (PnL) data from the Bybit futures exchange and delivers it to a Power BI dashboard for KPI monitoring.

Built end-to-end by a Data Analyst — from API integration and ETL scripting to cloud storage, containerization, and BI reporting.

---

## Architecture

```
Azure Logic Apps (daily trigger at 18:00 UTC)
         |
         v
Azure Container Instance
         |
         v
  Docker Container [Python ETL Script]
         |
         |-- Azure Key Vault  <- Bybit API keys + Azure SAS token
         |-- Bybit API        <- GET /v5/position/closed-pnl (futures)
         |
         v
  Azure Blob Storage
  [Closed_PnL_bybit.xlsx]
         |
         v
  Power BI Web Dashboard
  [Daily KPI monitoring]
```

---

## Tech Stack

| Tool | Role |
|------|------|
| Python 3.11 | ETL scripting (requests, pandas, openpyxl) |
| Docker | Containerization of the ETL script |
| Azure Logic Apps | Daily scheduler — triggers at 18:00 UTC |
| Azure Container Instance | Serverless container execution |
| Azure Key Vault | Secrets management (API keys, SAS token) |
| Azure Blob Storage | Excel file persistence layer |
| Power BI Web | Daily KPI dashboard with scheduled refresh |
| Bybit API v5 | Data source — closed PnL futures endpoint |

---

## Pipeline Flow

1. **Azure Logic Apps** triggers the pipeline daily at 18:00 UTC
2. **Azure Container Instance** spins up the Docker container
3. The script authenticates with **Azure Key Vault** via Managed Identity to retrieve Bybit API keys and the Azure SAS token
4. The current Excel snapshot is downloaded from **Azure Blob Storage**
5. The script calls `GET /v5/position/closed-pnl` on the **Bybit API** with HMAC SHA256 authentication
6. New records are deduplicated against existing data using `orderId`
7. The merged Excel is uploaded back to **Azure Blob Storage**
8. **Power BI Web** refreshes its dataset daily from the updated file

---

## KPIs Monitored

The Power BI dashboard tracked these trading metrics:

| KPI | Description |
|-----|-------------|
| Daily closed PnL | Profit/loss per trading day |
| Cumulative PnL | Running total PnL over time |
| Win rate | Percentage of profitable trades |
| Top symbols by PnL | Best and worst performing futures contracts |
| Trade count per day | Volume of closed positions per day |

> Dashboard screenshot will be added in a future update (was hosted on company cloud).

---

## Project Structure

```
Bybit-PnL-ETL/
├── .env.example          # Environment variable template
├── Dockerfile            # Container definition
├── requirements.txt      # Python runtime dependencies
├── src/
│   ├── main.py           # ETL orchestrator
│   ├── auth.py           # Bybit HMAC SHA256 authentication
│   └── storage.py        # Azure Blob Storage utilities
├── data/
│   └── sample_output.xlsx  # Anonymized sample of the output schema
└── docs/
    └── architecture.png  # Architecture diagram
```

---

## Setup

### Prerequisites

- Python 3.11+
- Docker
- Azure subscription (Blob Storage + Key Vault + Container Instance)
- Bybit account with API key (read permissions on futures)

### Local development

```bash
git clone <repo-url>
cd Bybit-PnL-ETL
pip install -r requirements.txt
cp .env.example .env
# Edit .env: set USE_KEY_VAULT=false and fill in BYBIT_API_KEY, BYBIT_API_SECRET, AZURE_SAS_TOKEN
python src/main.py
```

### Production deployment (Azure)

```bash
# 1. Build and push image
docker build -t bybit-pnl-etl .
docker tag bybit-pnl-etl <your-acr>.azurecr.io/bybit-pnl-etl:latest
docker push <your-acr>.azurecr.io/bybit-pnl-etl:latest

# 2. Deploy ACI with environment variables from .env.example (USE_KEY_VAULT=true)
# 3. Configure Azure Logic Apps to trigger the ACI container daily at 18:00 UTC
# 4. Connect Power BI Desktop to the Azure Blob Storage container and publish to Power BI Web
```

---

## Author

**[Your Name]**
Blockchain Data Analyst | ETL & On-Chain Analytics | Python · SQL · Ethereum · Power BI
[LinkedIn](https://linkedin.com/in/your-profile)
