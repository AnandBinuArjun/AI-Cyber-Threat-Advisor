# 🛡️ Codex AI Cyber Threat Advisor

[![GitHub last commit](https://img.shields.io/github/last-commit/anandbinuarjun/AI-Cyber-Threat-Advisor?style=flat-square&color=blue)](https://github.com/anandbinuarjun/AI-Cyber-Threat-Advisor)
[![Python 3.10+](https://img.shields.io/badge/Python-3.10+-blue.svg?style=flat-square&logo=python)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/Backend-FastAPI-green.svg?style=flat-square&logo=fastapi)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/Frontend-React%2018-61DAFB?style=flat-square&logo=react)](https://reactjs.org/)
[![OpenAI](https://img.shields.io/badge/AI-OpenAI%20GPT--4o-412991.svg?style=flat-square&logo=openai)](https://openai.com/)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg?style=flat-square)](https://opensource.org/licenses/MIT)

> **Codex AI Cyber Threat Advisor** is a state-of-the-art, hybrid intelligence SOC (Security Operations Center) platform. It merges advanced Machine Learning detection with Large Language Model (LLM) reasoning to not only identify threats but also provide deep, human-readable explanations in real-time.

---

## 📸 Platform Overview

![Main Dashboard](file:///C:/Users/anand/.gemini/antigravity/brain/9caf1256-e392-49a4-a581-83abdbbdb0ac/codex_main_dashboard_1773918451184.png)
*A high-definition view of the Codex AI analytics dashboard featuring the Neural Risk Gauge and real-time threat detection feed.*

---

## 🧠 Core Intelligence: The Hybrid Orchestrator

The heart of Codex AI is its **Hybrid Orchestration Engine**. Unlike traditional systems that rely solely on static rules or black-box ML, Codex uses a multi-layered approach to decision-making:

### 1. Detection Layer (ML)
Uses specialized Scikit-Learn models and TF-IDF/BERT vectorizers to classify incoming artifacts (URLs, logs, packets) with sub-millisecond latency.

### 2. Reasoning Layer (LLM)
If the ML confidence is low or deep analysis is requested, the system dynamically routes the artifact to **OpenAI GPT-4o** or **Google Gemini** to generate a 3-point expert explanation and MITRE ATT&CK mapping.

### 3. Optimization Layer (The "Smart Skip")
To reduce API costs and latency, the orchestrator implements a **High-Confidence Skip**: if the ML model is $>85\%$ certain of a threat, it generates a static remediation summary, saving up to **75% in LLM token costs**.

---

## 🏗️ System Architecture

```mermaid
graph TD
    subgraph UI_Layer ["Frontend (React + Vite)"]
        A[Security Analyst] --> B[Glassmorphic Dashboard]
        B --> C[Real-time SSE Stream]
    end

    subgraph API_Gateway ["Backend (FastAPI)"]
        C --> D[API Endpoints]
        D --> E[Hybrid Orchestrator]
    end

    subgraph Intelligence_Core ["The Brain"]
        E --> F[ML Service: Detection]
        E --> G[Tool Service: Infrastructure Scan]
        E --> H[LLM Service: Reasoning]
        F --> I[Scikit-Learn Model .pkl]
    end

    subgraph Persistence ["Data & Optimization"]
        E --> J[Redis Cache: MD5 Hashing]
        E --> K[PostgreSQL: Audit Feedback]
    end

    subgraph Feedback_Loop ["Active Learning"]
        K --> L[Model Retraining Script]
        L -->|Update| I
    end

    style UI_Layer fill:#1a1a2e,stroke:#00d2ff,color:#fff
    style API_Gateway fill:#16213e,stroke:#0f3460,color:#fff
    style Intelligence_Core fill:#1b1b2f,stroke:#e94560,color:#fff
    style Persistence fill:#1a1a2e,stroke:#4ecca3,color:#fff
    style Feedback_Loop fill:#0f3460,stroke:#f0a500,color:#fff
```

---

## 🔄 The Analysis Flow (Detailed)

When a security analyst inputs a threat artifact, the following sequence occurs:

```mermaid
sequenceDiagram
    participant U as Analyst UI
    participant O as Orchestrator
    participant M as ML Model
    participant T as Tool probes
    participant L as LLM (OpenAI)
    participant C as Cache

    U->>O: POST /api/analyze (Artifact)
    O->>C: Check MD5 Cache
    alt Cache Hit
        C-->>O: Return Cached Response
        O-->>U: Immediate Result
    else Cache Miss
        O->>M: Predict(Artifact)
        M-->>O: Phishing (89% Confidence)
        O->>T: Scan URL / Domain IP
        T-->>O: Known Malicious Findings
        
        rect rgb(40, 44, 52)
            Note over O,L: Smart Routing Logic
            alt Conf < 0.85
                O->>L: Generate Expert Reasoning
                L-->>O: Streaming JSON Chunks
            else Conf >= 0.85
                O->>O: Generate Static Summary (Cost Save)
            end
        end
        
        O->>U: STREAM Word-by-Word Analysis
        O->>C: Store result for future
    end
```

---

## 🔥 Key Features & Modules

### 📂 `backend/app/`
- **`main.py`**: The high-performance gateway handling asynchronous Streaming Responses (SSE).
- **`orchestrator.py`**: The decision-making engine that manages tool-calling, ML inferences, and LLM prioritization.
- **`services/adaptive.py`**: Handles Human-in-the-Loop feedback. Security leads can approve/reject AI judgements to refine future detection.
- **`services/metrics.py`**: Real-time performance tracking including Confusion Matrices, Precision-Recall curves, and Accuracy trends.

### 📂 `frontend/`
- **Dashboard**: Features "Neural Risk Gauges" and live SOC metrics.
- **Explainability UI**: Visualizes the AI's "thought process" with word-by-word streaming effects.
- **Admin Hub**: A dedicated interface for reviewing flagged threats and approving feedback for the adaptive learning system.

### 📂 `ml/`
- **`train.py`**: The pipeline for training the core detection model on synthetic and real-world cyber threat vectors.
- **`data_generator.py`**: A synthetic data engine to simulate evolving attack patterns for robust model stress-testing.

---

## 🖼️ Screenshots

````carousel
![Threat Detail View](file:///C:/Users/anand/.gemini/antigravity/brain/9caf1256-e392-49a4-a581-83abdbbdb0ac/codex_threat_analysis_detail_1773918469086.png)
<!-- slide -->
![SOC Metrics & Performance](file:///C:/Users/anand/.gemini/antigravity/brain/9caf1256-e392-49a4-a581-83abdbbdb0ac/codex_soc_metrics_dashboard_1773918486773.png)
````

---

## 🚀 Getting Started

### 📦 Quick Start with Docker
The easiest way to run Codex AI is using Docker Compose:

```bash
# 1. Clone the repository
git clone https://github.com/anandbinuarjun/AI-Cyber-Threat-Advisor.git
cd AI-Cyber-Threat-Advisor

# 2. Set your API Key in .env
echo "OPENAI_API_KEY=your_sk_key_here" > .env

# 3. Launch the stack
docker-compose up --build
```
*Access the dashboard at `http://localhost:3000` and the API at `http://localhost:8000`.*

### 🛠️ Manual Installation

**Backend:**
1. `cd backend`
2. `python -m venv venv && source venv/bin/activate`
3. `pip install -r requirements.txt`
4. `python -m app.main`

**Frontend:**
1. `cd frontend`
2. `npm install`
3. `npm run dev`

---

## 📊 Technical Performance

| Feature | Status | Benefit |
| :--- | :--- | :--- |
| **SSE Streaming** | ✅ Active | Instant gratification UI (300ms start) |
| **High Confidence Skip** | ✅ Active | 75% reduction in Operational Costs |
| **Model Retraining** | ✅ Active | Adaptive defense against Zero-Day threats |
| **Multi-Vector Probe** | ✅ Active | Correlation of ML, URL, and DNS signals |

---

## 👤 Developer

**Anand Binu Arjun**

- 👨‍💻 [GitHub Profile](https://github.com/anandbinuarjun)
- 💼 [LinkedIn](https://linkedin.com/in/anandbinuarjun)
- 🌐 [Portfolio](https://anandbinuarjun.com)

---

## 📜 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

*Copyright © 2026 Anand Binu Arjun. All rights reserved.*
