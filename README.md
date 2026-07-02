# ⚡ AI Sales Analytics Copilot

> **Portfolio-grade BI + AI platform built with Streamlit.**
> Upload any sales dataset → get instant KPI dashboards, forecasts, and AI-powered business insights.

---

## 🏗️ Architecture

```
ai_sales_copilot/
│
├── app.py                        # Main Streamlit entry point
│
├── config/
│   ├── __init__.py
│   └── settings.py               # Central config, API keys, keyword maps, colours
│
├── utils/
│   ├── __init__.py
│   ├── data_loader.py            # File upload, encoding detection, column auto-detection, cleaning
│   ├── bi_engine.py              # All KPI & metric calculations (the BI brain)
│   ├── charts.py                 # Plotly chart factory (dark professional theme)
│   ├── forecaster.py             # Prophet + sklearn fallback forecasting
│   ├── ai_copilot.py             # OpenRouter API, context builder, chat
│   └── exporter.py               # CSV / Excel / text report exports
│
├── views/
│   ├── __init__.py
│   ├── sidebar.py                # Sidebar: navigation + interactive filters
│   ├── overview.py               # Upload page + column mapping display
│   ├── dashboard.py              # Executive Dashboard with KPI cards + charts
│   ├── forecast.py               # Forecasting page
│   ├── ai_copilot.py             # AI chat interface
│   └── download_center.py        # Export/download page
│
├── data/
│   ├── generate_sample_data.py   # Script to generate a 2,000-row test dataset
│   └── sample_sales_data.csv     # Pre-generated sample (run script to regenerate)
│
├── .streamlit/
│   ├── config.toml               # Streamlit dark theme + server settings
│   └── secrets.toml.example      # Template for Streamlit Cloud secrets
│
├── .env.example                  # Environment variable template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## 🚀 Quick Start (Local)

### 1. Clone and install

```bash
git clone <your-repo-url>
cd ai_sales_copilot
python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 2. Configure API key

```bash
cp .env.example .env
# Edit .env and add your OpenRouter API key
# OPENROUTER_API_KEY=sk-or-...
```

Get a free API key at **https://openrouter.ai** (many free models available).

### 3. Generate sample data (optional)

```bash
python data/generate_sample_data.py
```

### 4. Run the app

```bash
streamlit run app.py
```

Visit **http://localhost:8501** → upload `data/sample_sales_data.csv` to test all features.

---

## ☁️ Deploy to Streamlit Cloud

1. Push the project to GitHub (do **not** commit `.env` or `secrets.toml`).
2. Go to **[share.streamlit.io](https://share.streamlit.io)** → New App.
3. Select your repo, set **Main file path** to `app.py`.
4. Go to **Settings → Secrets** and add:

```toml
OPENROUTER_API_KEY = "sk-or-your-key-here"
OPENROUTER_MODEL = "meta-llama/llama-3.1-8b-instruct:free"
```

5. Click **Deploy**. Done.

---

## ✨ Features

| Feature | Details |
|---|---|
| **Dataset Upload** | CSV / XLSX, auto-encoding detection, handles dirty data |
| **Auto Column Detection** | Date, Sales, Customer, Product, Category, Region, Segment, Profit… |
| **Executive Dashboard** | 15 KPI cards, trend charts, category/region/segment/product/customer charts |
| **Interactive Filters** | Date range, Region, Category, Segment, Product, Customer |
| **Sales Forecasting** | 30/60/90/180/365-day Prophet forecast with confidence bands + sklearn fallback |
| **AI Copilot** | Natural language Q&A powered by OpenRouter (never hallucinates) |
| **Executive Summary** | One-click AI-generated business summary |
| **Download Center** | CSV, Excel, Business Report, Executive Summary exports |
| **Dark Theme** | Professional executive BI dashboard aesthetic |

---

## 🤖 AI Copilot

The AI Copilot is backed by **OpenRouter** — a unified API gateway for 200+ models.

Default model: `meta-llama/llama-3.1-8b-instruct:free` (free tier, no credit card needed).

**How it works:**
1. When you upload data, the BI Engine calculates all KPIs.
2. These metrics are compiled into a structured plaintext context.
3. Every AI question sends this context alongside the question.
4. The model answers **only from real data** — it cannot invent numbers.

**Sample questions to ask:**
- *"Which region performs best and why?"*
- *"What are the top 3 revenue opportunities?"*
- *"Which customer segment should we focus on?"*
- *"Generate an executive summary of Q4 performance."*

---

## 📦 Tech Stack

| Layer | Tech |
|---|---|
| Frontend | Streamlit |
| Backend | Python 3.10+ |
| Data | Pandas, NumPy |
| Visualisation | Plotly |
| Forecasting | Facebook Prophet, scikit-learn |
| AI | OpenRouter API (LLaMA 3, GPT-4o-mini, Claude, etc.) |
| Export | openpyxl |
| Deployment | Streamlit Cloud |

---

## 🔒 Security

- **No hardcoded API keys.** Keys are loaded from `.env` (local) or Streamlit Cloud secrets.
- The `.gitignore` prevents `.env` and `secrets.toml` from being committed.
- All API calls use HTTPS with proper error handling.

---

## 📊 Supported Dataset Formats

The app auto-detects column roles from any CSV or XLSX with columns similar to:

| Role | Example column names |
|---|---|
| Date | `date`, `order_date`, `sale_date`, `transaction_date` |
| Sales | `sales`, `revenue`, `amount`, `total`, `value` |
| Profit | `profit`, `net_profit`, `margin` |
| Customer | `customer`, `customer_name`, `client` |
| Product | `product`, `product_name`, `item`, `sku` |
| Category | `category`, `product_category`, `type` |
| Region | `region`, `territory`, `zone` |
| Segment | `segment`, `customer_segment` |

---

## 🧪 Testing with Sample Data

The included `data/sample_sales_data.csv` contains 2,000 realistic sales records across:
- 5 regions (North, South, East, West, Central)
- 5 categories (Technology, Furniture, Office Supplies, Apparel, Electronics)
- 3 segments (Consumer, Corporate, Home Office)
- 50 unique customers
- 10 products
- 3 years of data (2022–2024)

---

*Built with ❤️ using Streamlit + OpenRouter + Prophet*
