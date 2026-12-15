# QAOS OMS AI Engine

[![FastAPI](https://img.shields.io/badge/FastAPI-0.165+-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)
[![Python](https://img.shields.io/badge/Python-3.11%2B-3776AB?logo=python&logoColor=white)](https://www.python.org/)
[![Google GenAI](https://img.shields.io/badge/Google%20GenAI-Gemini%20SDK-4285F4?logo=google&logoColor=white)](https://ai.google.dev/)
[![Deployment](https://img.shields.io/badge/Deployment-Render-46E3B7?logo=render&logoColor=black)](https://render.com/)

AI Microservice Backend built with **FastAPI** for the **SmartOrder Order Management System (OMS)** of **PT QA'OS Kreasi Indonesia** (an MSME specializing in custom screen printing and embroidery). Developed as part of the **Asah 2026 Capstone Project**.

This microservice powers two core intelligent capabilities consumed by the main Express.js & Frontend OMS web application ([smartorder-oms-web](https://github.com/Ysf-com/smartorder-oms-web)):
1. **LLM-Powered WhatsApp Chat Order Extraction** — Converts raw/summarized customer WhatsApp conversations into validated, structured JSON for partial form auto-fill.
2. **ML-Powered Production Duration Prediction** — Estimates order completion duration (in days) and target completion date based on historical production patterns.

---

## Table of Contents

- [Problem Statement & Business Impact](#problem-statement--business-impact)
- [System Architecture](#system-architecture)
- [Core Features](#core-features)
  - [1. LLM WhatsApp Chat Extraction](#1-llm-whatsapp-chat-extraction)
  - [2. ML Production Duration Prediction](#2-ml-production-duration-prediction)
- [Model Evaluation & Comparison](#model-evaluation--comparison)
- [Tech Stack](#tech-stack)
- [Project Structure](#project-structure)
- [Local Setup & Installation](#local-setup--installation)
- [Environment Variables](#environment-variables)
- [API Reference](#api-reference)
  - [Health Check](#1-health-check)
  - [Extract Orders from WhatsApp Chat](#2-extract-orders-from-whatsapp-chat)
  - [Predict Production Duration](#3-predict-production-duration)
- [Deployment Guide (Render)](#deployment-guide-render)
- [Related Repositories](#related-repositories)
- [Contributors](#contributors)

---

## Problem Statement & Business Impact

At **PT QA'OS Kreasi Indonesia**, all administrative order documents — **Quotation**, **Invoice 1 (Down Payment / DP)**, **Invoice 2 (Final Settlement)**, and **Delivery Note (Surat Jalan)** — are currently created manually. This manual workflow creates a critical operational bottleneck across the entire business:

- **Delayed Production Start:** Production can only begin after the owner manually drafts and sends an official DP invoice to the customer.
- **Peak-Season Bottleneck & Human Error:** During high order volume periods, manual transcription from unstructured WhatsApp chats into order records increases cognitive load on the owner and raises the risk of costly data-entry mistakes (wrong quantities, sizes, colors, or print positions).
- **Uncertain Production Timelines:** Without data-driven estimation, giving accurate completion dates to customers during order intake relies purely on guesswork.

### How This AI Engine Solves It
1. **Partial Auto-Fill via LLM Chat Extraction:** The owner simply copies and pastes a customer's WhatsApp conversation into the OMS. The AI Engine extracts customer details, agreed deadlines, and itemized product specifications into a structured draft that partially auto-fills the order form for human-in-the-loop validation — significantly reducing cognitive load and manual typing errors.
2. **Data-Driven Production Time Estimation:** While the owner inputs or validates order details, the ML prediction service provides an immediate, historical-pattern-based estimate of how many days production will take and the expected completion date.

---

## System Architecture

### High-Level Microservice Architecture

```mermaid
flowchart LR
    Owner["MSME Owner / Admin"] --> WebUI["Web OMS Frontend\n(smartorder-oms-web)"]
    WebUI --> Express["Express.js Backend\n& PostgreSQL DB"]

    subgraph AIEngine["QAOS OMS AI Engine (FastAPI - Render)"]
        Router["API Gateway\n(/api/v1)"]
        ChatSvc["Chat Extraction Service\n(Gemini SDK + Fallback)"]
        PredSvc["Duration Prediction Service\n(Scikit-Learn / Joblib)"]
        Router --> ChatSvc
        Router --> PredSvc
    end

    Express -- "POST /api/v1/extract-orders\n(HTTP Timeout >= 40s)" --> Router
    Express -- "POST /api/v1/duration-prediction/predict" --> Router
    ChatSvc -- "Structured JSON Output" --> Gemini["Google Gemini API\n(Primary + 2 Fallbacks)"]
    PredSvc --> ModelFile["app/duration_prediction/duration_model.joblib\n(Gradient Boosting Tuned + Heuristic Fallback)"]
```

### LLM Cascading Fallback & Timeout Flow

```mermaid
flowchart TD
    Req["POST /api/v1/extract-orders"] --> Val{"Chat length >= 20 chars?"}
    Val -- No --> Err400["400 Bad Request"]
    Val -- Yes --> P1["Primary Model\ngemini-3.5-flash-lite (10s timeout)"]
    P1 -- Success --> CheckItems{"items not empty?"}
    P1 -- "Timeout / 408 / 429 / 5xx" --> P2["Fallback Model 1\ngemini-3.1-flash-lite (10s timeout)"]
    P2 -- Success --> CheckItems
    P2 -- Timeout --> Err504["504 Gateway Timeout"]
    P2 -- "429 Rate Limit" --> Err429["429 Too Many Requests"]
    P2 -- "Other APIError" --> Err502["502 Bad Gateway"]
    CheckItems -- No --> Err422["422 Unprocessable Entity"]
    CheckItems -- Yes --> Ok200["200 OK + X-Model-Used Header"]
```

---

## Core Features

### 1. LLM WhatsApp Chat Extraction
*Engineered by **Thierry Yudha Diantha***

- **Strict Structured Output:** Uses Google GenAI `response_schema` backed by Pydantic models (`ChatExtractResponse`) to guarantee schema-compliant JSON responses.
- **Anti-Hallucination & Human-in-the-Loop Design:** Fields not explicitly mentioned in the WhatsApp chat are returned as `null` rather than fabricated, allowing the Express.js frontend to render a safe partial draft for admin confirmation.
- **Cascading 2-Tier Model Fallback with Per-Request Timeout:** Automatically falls back across `GEMINI_PRIMARY_MODEL` -> `GEMINI_FALLBACK_MODEL_1` upon client-side timeouts (`httpx2.TimeoutException`) or transient upstream API errors (`408`, `429`, `500`, `502`, `503`, `504`), with SDK hidden retries disabled (`attempts=1`) for deterministic timeout budgets.
- **Dynamic Temporal Grounding (WIB / UTC+7):** Injects the current day and date in Western Indonesian Time (`UTC+7`) per request, including automatic month/year rollover rules when customers mention only a day number (e.g., *"tanggal 2"*) or relative dates (*"besok"*, *"minggu depan"*).
- **Catalog Standardization:** Maps raw chat descriptions to PT QA'OS Kreasi Indonesia's standardized catalog (`Kaos`, `Kaos Polo`, `Topi`, `Tote Bag Velcro`, `Tote Bag Zipper`, 36 official colors, print config codes `A1`–`A9`, `1S`/`2S` tote bag print areas, and `1T`–`3T` hat embroidery/print points).
- **Observability:** Logs actual per-attempt latency in milliseconds and exposes the active model via the `X-Model-Used` HTTP response header.

### 2. ML Production Duration Prediction
*Engineered by **Naqib Zuhair Al-Hudri***

- **Catalog-Synchronized Feature Engineering Pipeline:** Evaluates each order item (product_type, material, customization_type, customization_code, item_qty, order_month, stock_status, and order_priority), applies a bulk-volume scaling adjustment for items exceeding 450 pcs, takes the bottleneck (maximum) item duration, and adds a +1-day multi-item setup buffer when an order contains multiple distinct items.
- **Tuned Gradient Boosting Regressor & Graceful Fallback:** Loads the trained Scikit-Learn pipeline artifact from `app/duration_prediction/duration_model.joblib` (`gradient-boosting-tuned-v1`), while retaining a deterministic rule-based heuristic fallback (`baseline-heuristic-v0`) if the model artifact is unavailable.
- **Monday–Friday Business Calendar Computation:** Rounds raw predictions up (`math.ceil`) to whole working days and calculates `estimated_completion_date` (`YYYY-MM-DD`) strictly along a Monday–Friday workshop schedule (skipping Saturday and Sunday).

---

## Model Evaluation & Comparison

### Dataset & Data Source Attribution
- **Dataset Source:** Curated by the A26-CS118 Data Science team based on business rules and operational records from **PT QA'OS Kreasi Indonesia** (`Data_Lengkap` sheet, 316 total rows):
  - **300 Synthetic / Simulated Training Records (`Sumber_Label: Simulasi`):** Domain-rule-based synthetic records generated and labeled by the Data Science team to reflect realistic workshop production patterns (quantities, materials, print/embroidery complexity, stock availability, and urgency) because the MSME previously did not log historical production durations.
  - **16 Real MSME Order Records (`Sumber_Label: Data Asli - Estimasi Belum Dicatat`):** Authentic transaction records from PT QA'OS Kreasi Indonesia (October–November 2026) without recorded duration labels, held out for end-to-end inference validation.
- **Target Variable:** Production completion duration in working days (`Estimasi Durasi Produksi (Hari)`, ranging from **5 to 18 working days**, peaking at 7 days).
- **Train / Test Split:** **80% Training Set (240 rows)** and **20% Hold-Out Test Set (60 rows)** (`random_state=42`), evaluated with **5-Fold Cross-Validation** during hyperparameter tuning.
- **Selected Production Model:** **Gradient Boosting Regressor (Tuned)** (`gradient-boosting-tuned-v1`).

### Preprocessing, Distribution & Imbalance / Outlier Analysis
1. **Data Cleaning & Feature Engineering:** Filtered out 16 unlabeled live records from the 316 raw rows to isolate 300 valid labeled training samples, standardized product names (`Kaos Oblong` $\rightarrow$ `Kaos`, `Polo Shirt` $\rightarrow$ `Kaos Polo`), consolidated special polyflex materials (`glow`, `bludru`, `flock`, `metallic`) into `Sablon Polyflex Khusus`, extracted base print position codes (`print_config_code`), and derived `order_month` from order dates.
2. **Feature Standardization & Encoding:** Categorical features (`product_type`, `material`, `custom_method`, `print_config_code`, `stock_status`, `order_priority`) are encoded via `OneHotEncoder(handle_unknown="ignore")`, while numerical features (`total_qty`, `order_month`) are scaled using `StandardScaler` inside a unified Scikit-Learn `Pipeline` to prevent data leakage.
3. **Product & Target Distribution Check:** Exploratory analysis confirmed a natural right-skewed distribution matching MSME order volume (`Kaos Oblong` as the highest-volume category, followed by `Polo Shirt` and `Jersey`). Because this is a continuous regression task rather than discrete classification, target values were preserved without synthetic oversampling to avoid distorting real workshop lead times.
4. **IQR Outlier Analysis (Bulk Orders):** Interquartile Range (`1.5 * IQR`) analysis identified **13 high-quantity records (240–450 pcs)**. Domain verification confirmed these represent valid B2B/institutional bulk orders rather than data-entry errors; therefore, all 13 records were retained so the model accurately generalizes to large batch orders.

### Model Comparison & Hyperparameter Tuning Impact 

All candidate models were trained and evaluated on the exact same 20% hold-out test set (`60 rows`) using **Mean Absolute Error (MAE)**, **Root Mean Squared Error (RMSE)**, and **Coefficient of Determination ($R^2$)**:

| Model / Configuration | Key Hyperparameters | MAE (Days) $\downarrow$ | RMSE (Days) $\downarrow$ | $R^2$ Score $\uparrow$ | Notes |
| :--- | :--- | :---: | :---: | :---: | :--- |
| **Ridge Regression (Baseline Linear)** | `alpha=1.0` | 1.5865 | 2.0124 | 0.5757 | Linear baseline; underfits non-linear stock/quantity jumps |
| **Gradient Boosting (Default)** | `n_estimators=200, learning_rate=0.1, max_depth=3` | 1.5389 | 1.9116 | 0.6172 | Before tuning; slight overfitting on 240 training rows |
| **Random Forest (Tuned)** | `n_estimators=300, max_depth=6, min_samples_leaf=4` | 1.5073 | 1.9705 | 0.5932 | Higher regularization slightly increased bias |
| **Random Forest (Default)** | `n_estimators=200, max_depth=None` | 1.4433 | 1.9398 | 0.6058 | Strong untuned tree baseline |
| **Gradient Boosting (Tuned)** | `learning_rate=0.03, max_depth=3, min_samples_leaf=2, n_estimators=100` | **1.3902** | **1.8426** | **0.6443** | **Selected Production Model (`gradient-boosting-tuned-v1`)** |

### Key Findings & Model Selection Rationale
- **Impact of Hyperparameter Tuning (`GridSearchCV` 5-Fold CV):** Tuning `Gradient Boosting Regressor` by lowering `learning_rate` (`0.1` $\rightarrow$ `0.03`), constraining tree count (`200` $\rightarrow$ `100`), and enforcing `min_samples_leaf=2` reduced hold-out **MAE by 9.66%** (from `1.5389` to `1.3902` days), reduced **RMSE** from `1.9116` to `1.8426` days, and improved **$R^2$** from `0.6172` to `0.6443`.
- **Why Tree-Based Boosting Won:** Production lead time exhibits non-linear step changes (e.g., empty raw material stock adds a discrete +3-day procurement delay regardless of small order size), which `Gradient Boosting` captures significantly better than linear `Ridge Regression`.
- **Hold-Out & Live Validation:** On the 16 unlabeled live transactions (`INV-QA-202610-001` to `INV-QA-202611-006`), the tuned model produced realistic workshop schedules: 7 working days for ready-stock DTF/Jersey orders (12–90 pcs), 10 working days for 100-pc embroidered hats, and 11 working days for out-of-stock special polyflex orders.

---

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| **Framework** | FastAPI (`0.165+`), Uvicorn (`0.54+`), Pydantic v2 (`2.14+`), `pydantic-settings` |
| **LLM Integration** | Google GenAI Python SDK (`google-genai==3.6.1`), `httpx2` |
| **ML & Data Processing** | `scikit-learn`, `pandas`, `joblib` |
| **Configuration** | `python-dotenv` (`.env` 12-Factor App configuration) |
| **API Documentation** | OpenAPI 3.1 / Swagger UI (`/docs`) & ReDoc (`/redoc`) |
| **Deployment Platform** | Render (Web Service) |

### Data, API & Library Attribution
To ensure full transparency and reproducibility, the following datasets, external APIs, and open-source libraries are used in this repository:
- **Proprietary MSME Dataset:** Operational and historical production order records (`Data_Lengkap`, 316 rows) provided with permission by **PT QA'OS Kreasi Indonesia** and curated by the A26-CS118 Data Science team.
- **External Generative AI API:** **Google Gemini API** (`gemini-3.5-flash-lite` & `gemini-3.1-flash-lite`) via Google AI Studio (`https://ai.google.dev/`).
- **Core Backend & Validation Libraries:** **FastAPI** (`https://fastapi.tiangolo.com/`), **Uvicorn** (`https://www.uvicorn.org/`), **Pydantic** (`https://docs.pydantic.dev/`), **Google GenAI Python SDK** (`https://pypi.org/project/google-genai/`), **HTTPX** (`https://www.python-httpx.org/`), and **python-dotenv** (`https://pypi.org/project/python-dotenv/`).
- **Machine Learning & Data Science Libraries:** **Scikit-Learn** (`https://scikit-learn.org/`), **Pandas** (`https://pandas.pydata.org/`), **NumPy** (`https://numpy.org/`), **Joblib** (`https://joblib.readthedocs.io/`), **Matplotlib** (`https://matplotlib.org/`), and **Seaborn** (`https://seaborn.pydata.org/`).
- **Pre-trained ML Model Artifact:** Serialized Gradient Boosting pipeline (`duration_model.joblib`, ~142 KB, `gradient-boosting-tuned-v1`) — bundled directly in `app/duration_prediction/duration_model.joblib` and downloadable via [Google Drive — QAOS Duration Prediction Model](https://drive.google.com/drive/folders/1nNpgsI2X62biaJziXHLVEkgsAc2NP0pD?usp=drive_link).
---

## Project Structure

```text
qaos-oms-ai-engine/
├── .github/
│   └── workflows/
│       └── wake-up.yml                 # Scheduled health-check ping to prevent Render cold-start
├── app/
│   ├── __init__.py
│   ├── main.py                         # FastAPI app entrypoint, CORS middleware, /health
│   ├── api/
│   │   ├── __init__.py
│   │   └── v1/
│   │       ├── __init__.py
│   │       └── router.py               # Aggregates v1 feature routers & X-API-Key auth
│   ├── core/
│   │   ├── __init__.py
│   │   └── config.py                   # Pydantic BaseSettings (.env loader & validation)
│   ├── chat_extraction/
│   │   ├── __init__.py
│   │   ├── router.py                   # POST /api/v1/extract-orders
│   │   ├── schemas.py                  # Request/Response Pydantic schemas & catalog specs
│   │   └── gemini_service.py           # Gemini client, fallback chain, timeout & WIB grounding
│   └── duration_prediction/
│       ├── __init__.py
│       ├── duration_model.joblib       # Serialized Gradient Boosting (Tuned)
│       ├── router.py                   # POST /api/v1/duration-prediction/predict
│       ├── schemas.py                  # Prediction Request/Response Pydantic schemas
│       └── prediction_service.py       # Joblib model loader, feature prep & business-day logic
├── docs/
│   ├── contoh_format_ekstraksi_chat.JSON
│   ├── folder_structure.txt
│   └── openapi.json                    # Exported OpenAPI specification for Web Dev handoff
├── notebooks/
│   └── Model_Prediction_Qaos_Kreasi_Indonesia.ipynb  # EDA, preprocessing, tuning & model evaluation
├── .env.example                        # Environment variable template
├── .gitignore
├── requirements.txt
└── README.md
```

---

## Local Setup & Installation

### Prerequisites
- **Python 3.11+** (developed & tested on Python 3.13)
- A valid **Google Gemini API Key**

### Step-by-Step Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd qaos-oms-ai-engine
   ```

2. **Create and activate a virtual environment**
   - **Windows (PowerShell):**
     ```powershell
     python -m venv .venv
     .\.venv\Scripts\Activate.ps1
     ```
   - **macOS / Linux:**
     ```bash
     python3 -m venv .venv
     source .venv/bin/activate
     ```

3. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

4. **Configure environment variables**
   ```bash
   cp .env.example .env
   ```
   Open .env and fill in GEMINI_API_KEY (your Google Gemini API key) and AI_ENGINE_API_KEY (the shared secret key for X-API-Key endpoint authentication).

5. **Verify or download the pre-trained ML model artifact**
   - The trained duration prediction model (`duration_model.joblib`) is already included inside `app/duration_prediction/duration_model.joblib`, so no manual download is required to run locally.
   - If you need to download the standalone model artifact separately, fetch it from [Google Drive — QAOS Duration Prediction Model](https://drive.google.com/drive/folders/1nNpgsI2X62biaJziXHLVEkgsAc2NP0pD?usp=drive_link) and place `duration_model.joblib` inside `app/duration_prediction/`.
   - On application startup, `DurationPredictionService` (`app/duration_prediction/prediction_service.py`) automatically loads the artifact via `joblib.load()`.

6. **Run the development server**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

7. **Verify via interactive Swagger UI**
   - Swagger UI: `http://localhost:8000/docs`
   - ReDoc: `http://localhost:8000/redoc`
   - OpenAPI JSON: `http://localhost:8000/openapi.json`

---

## Environment Variables

Configure these variables in `.env` (local) or in the Render dashboard (production):

| Variable | Required | Default | Description |
| :--- | :---: | :--- | :--- |
| `GEMINI_API_KEY` | Yes | — | Google Gemini API key |
| `AI_ENGINE_API_KEY` | Yes | — | Secret API key required in the `X-API-Key` header for all `/api/v1/*` endpoints |
| `GEMINI_PRIMARY_MODEL` | No | `gemini-3.5-flash-lite` | Primary LLM model for chat extraction |
| `GEMINI_PRIMARY_MODEL_TIMEOUT_MS` | No | `10000` | Request timeout in ms for primary model (min 10000ms recommended for Google API) |
| `GEMINI_FALLBACK_MODEL_1` | No | `gemini-3.1-flash-lite` | First fallback LLM model |
| `GEMINI_FALLBACK_MODEL_1_TIMEOUT_MS` | No | `10000` | Request timeout in ms for fallback model 1 |
| `ALLOWED_ORIGINS` | No | `*` | Comma-separated CORS allowed origins (restrict to Express.js / Frontend domains in production) |

> **Note for Express.js Consumers:** With the default 3-tier timeout budget (`10s + 10s + 12s = 32s` worst-case), configure the Express.js HTTP client timeout to at least **40,000–45,000 ms** so requests are not aborted prematurely before the final fallback completes.

---

## API Reference
> **Authentication:** All `/api/v1/*` endpoints require the `X-API-Key` request header matching `AI_ENGINE_API_KEY`. Requests with a missing or invalid key return `401 Unauthorized` (`{"detail": "Invalid or missing API Key"}`).

### 1. Health Check
Checks whether the AI microservice is running and reachable.

- **Endpoint:** `GET /health`
- **Response (`200 OK`):**
```json
{
  "status": "healthy",
  "service": "oms-AI-service"
}
```

---

### 2. Extract Orders from WhatsApp Chat
Extracts customer information, agreed deadline, and itemized product orders from raw or summarized WhatsApp text.

- **Endpoint:** `POST /api/v1/extract-orders`
- **Response Headers:** Includes `X-Model-Used` indicating which Gemini model served the request.

#### Request Body
```json
{
  "raw_chat": "Customer: siang min mau pesen kaos lengan pendek warna navy bahan combed 30s sablon dada tengah 28x10cm, ukuran M 30 pcs, L 50 pcs, XL 20 pcs. Sama topi item 100 pcs bordir 1 titik. Atas nama Yudha PT Indokoin Semesta 081213141516 kirim ke Sequis Tower Jakarta Selatan. Tanggal 2 udah jadi ya min? Admin: Siap kak tanggal 2 selesai."
}
```

#### Response (`200 OK`)
```json
{
  "customer_info": {
    "customer_name": "Yudha",
    "company_name": "PT Indokoin Semesta",
    "phone_number": "081213141516",
    "shipping_address": "Sequis Tower Jakarta Selatan"
  },
  "deadline_requested": "2026-12-02",
  "items": [
    {
      "product_type": "Kaos",
      "sleeve_type": "Short Sleeve",
      "material": "Cotton Combed 30s",
      "color": "Navy Tua",
      "customization_type": "Sablon",
      "customization_code": "A4",
      "size_breakdown": [
        { "size": "M", "quantity": 30 },
        { "size": "L", "quantity": 50 },
        { "size": "XL", "quantity": 20 }
      ]
    },
    {
      "product_type": "Topi",
      "sleeve_type": null,
      "material": "Bahan Topi Baseball",
      "color": "Hitam Solid",
      "customization_type": "Bordir",
      "customization_code": "1T",
      "size_breakdown": [
        { "size": "All Size", "quantity": 100 }
      ]
    }
  ],
  "notes": null
}
```

#### Error Responses
| Status Code | Meaning | Example Body |
| :---: | :--- | :--- |
| `400` | Input text is empty or shorter than 20 characters | `{"detail": "Teks percakapan terlalu pendek atau kosong..."}` |
| `422` | Validation error or no valid order items found in chat | `{"detail": "Tidak ditemukan rincian produk pesanan yang valid..."}` |
| `429` | Upstream Gemini API rate limit exceeded across models | `{"detail": "Batas frekuensi penggunaan layanan AI tercapai..."}` |
| `500` | Unexpected internal server error | `{"detail": "Terjadi kesalahan internal pada server AI."}` |
| `502` | Upstream external LLM API error | `{"detail": "Layanan AI sedang mengalami gangguan sementara."}` |
| `504` | All primary & fallback LLM models exceeded timeout budget | `{"detail": "Layanan AI membutuhkan waktu terlalu lama untuk merespons..."}` |

---

### 3. Predict Production Duration
Predicts the estimated production duration (in days) and expected completion date from structured order items.

- **Endpoint:** `POST /api/v1/duration-prediction/predict`

#### Request Body
```json
{
  "order_date": "2026-11-28",
  "items": [
    {
      "product_type": "Kaos",
      "sleeve_type": "Short Sleeve",
      "material": "Cotton Combed 30s",
      "customization_type": "Sablon",
      "customization_code": "A4",
      "size_breakdown": [
        { "size": "M", "quantity": 30 },
        { "size": "L", "quantity": 50 },
        { "size": "XL", "quantity": 20 }
      ]
    },
    {
      "product_type": "Topi",
      "sleeve_type": null,
      "material": "Bahan Topi Baseball",
      "customization_type": "Bordir",
      "customization_code": "1T",
      "size_breakdown": [
        { "size": "All Size", "quantity": 100 }
      ]
    }
  ]
}
```

#### Response (`200 OK`)
```json
{
  "estimated_days": 8,
  "estimated_completion_date": "2026-12-09",
  "total_quantity": 200,
  "model_version": "gradient-boosting-tuned-v1"
}
```

#### Error Responses
| Status Code | Meaning | Example Body |
| :---: | :--- | :--- |
| `422` | Invalid request payload (e.g., empty `items` or `quantity <= 0`) | FastAPI validation detail |
| `500` | Internal error during feature preparation or model inference | `{"detail": "Gagal memproses prediksi durasi produksi: ..."}` |

---

## Deployment Guide (Render)

This service is designed to be deployed as a **Python Web Service** on **Render**:

1. Connect this GitHub repository in the [Render Dashboard](https://dashboard.render.com/) -> **New + -> Web Service**.
2. Configure the service settings:
   - **Runtime:** `Python 3`
   - **Build Command:**
     ```bash
     pip install -r requirements.txt
     ```
   - **Start Command:**
     ```bash
     uvicorn app.main:app --host 0.0.0.0 --port $PORT
     ```
   - **Health Check Path:** `/health`
3. Add all required environment variables (`GEMINI_API_KEY`, `AI_ENGINE_API_KEY`, model names/timeouts, and production `ALLOWED_ORIGINS`) under **Environment -> Environment Variables**.
4. Deploy and verify `https://<your-render-service>.onrender.com/health`.

---

## Related Repositories

- **SmartOrder OMS Web (Frontend & Express.js Backend):** [https://github.com/Ysf-com/smartorder-oms-web](https://github.com/Ysf-com/smartorder-oms-web)

---

## Contributors

**AI Engineer of A26-CS118 Team — Asah 2026 Capstone Project (PT QA'OS Kreasi Indonesia)**

- **Thierry Yudha Diantha** — Team Leader & AI Engineer *(LLM WhatsApp Chat Extraction Service, Cascading Fallback & Timeout Architecture, API Contract)*
- **Naqib Zuhair Al-Hudri** — AI Engineer *(ML Production Duration Prediction Service, Feature Engineering & Model Evaluation)*
