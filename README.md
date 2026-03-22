# CCZG506 - Cloud-Native ML Data Science Application
## Assignment I: API-Driven Cloud Solutions

**Group No:** [To be filled]
**Duration:** 01-March-2026 to 05-April-2026
**Total Marks:** 15

---

## 📋 Project Overview

This project implements a complete cloud-native machine learning pipeline using AWS, including:

1. **Data Pipeline (6 marks)**: Data ingestion, preprocessing, EDA, and automated DataOps workflow
2. **ML Pipeline (4 marks)**: Model training, evaluation, monitoring, and MLOps
3. **API Access (2 marks)**: REST APIs to retrieve application details
4. **Submission (3 marks)**: Documentation, video, and Virtual Lab usage

---

## 🏗️ Architecture

```
AWS S3 (Raw Data) 
  ↓
AWS Step Functions (Pipeline Orchestration - every 3 min)
  ├→ Data Ingestion (ETL)
  ├→ Preprocessing & EDA
  └→ Generate Metrics
  ↓
AWS SageMaker (ML Training)
  ├→ Algorithm 1: Logistic Regression
  └→ Algorithm 2: Random Forest
  ↓
AWS CloudWatch (Monitoring & Dashboards)
  ├→ Data Pipeline Logs
  ├→ Model Metrics (Accuracy, Precision, Recall, F1)
  └→ Performance Charts
  ↓
AWS Lambda + API Gateway (REST APIs)
  ├→ GET /api/v1/models/metrics
  └→ GET /api/v1/pipeline/status
```

---

## 📁 Project Structure

```
.
├── README.md                    # This file
├── requirements.txt             # Python dependencies
├── .gitignore                   # Git ignore patterns
├── config/
│   ├── aws_config.json          # AWS configuration (S3, regions, roles)
│   ├── pipeline_config.json     # Data pipeline configuration
│   └── ml_config.json           # ML model parameters
├── src/
│   ├── __init__.py
│   ├── etl.py                   # Data ingestion & preprocessing
│   ├── eda.py                   # Exploratory data analysis
│   ├── model_trainer.py         # ML model training
│   ├── model_evaluator.py       # Model evaluation & metrics
│   ├── logger.py                # Centralized logging
│   └── utils.py                 # Utility functions
├── notebooks/
│   ├── 01_data_exploration.ipynb
│   ├── 02_eda_analysis.ipynb
│   ├── 03_model_training.ipynb
│   └── 04_model_evaluation.ipynb
├── api/
│   ├── lambda_metrics.py        # Lambda: Get model metrics
│   ├── lambda_pipeline_status.py# Lambda: Get pipeline status
│   └── api_config.py            # API configuration
├── infrastructure/
│   ├── step_functions_definition.json  # Step Functions workflow
│   ├── cloudformation_template.yaml    # Infrastructure as Code
│   └── eventbridge_rule.json           # 3-min schedule
├── scripts/
│   ├── setup_aws_resources.sh   # AWS setup script
│   ├── run_pipeline.py          # Manual pipeline trigger
│   └── deploy_lambda.sh         # Lambda deployment script
├── data/
│   ├── raw/                     # Raw downloaded data
│   ├── processed/               # Preprocessed data
│   └── metadata/                # Stats, logs, artifacts
└── docs/
    ├── ARCHITECTURE.md          # Detailed architecture
    ├── SETUP_GUIDE.md           # Setup instructions
    ├── API_DOCUMENTATION.md     # API endpoints
    └── TEAM_CONTRIBUTIONS.md    # Team member roles
```

---

## 🚀 Quick Start

### Prerequisites
- Python 3.9+
- AWS Account (with Virtual Lab access)
- AWS CLI configured
- Git

### Setup Steps

1. **Clone and install dependencies:**
   ```bash
   git clone <repo-url>
   cd API-Assignemnt
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

2. **Configure AWS:**
   ```bash
   aws configure
   # Enter: Access Key ID, Secret Access Key, Region (us-east-1), Output format (json)
   ```

3. **Update config files:**
   ```bash
   # Edit config/aws_config.json with your S3 bucket, role ARNs, etc.
   # Edit config/pipeline_config.json with dataset path and schedule
   ```

4. **Run data pipeline:**
   ```bash
   python src/etl.py
   ```

5. **Train ML models:**
   ```bash
   python src/model_trainer.py
   ```

6. **Deploy Lambda APIs:**
   ```bash
   bash scripts/deploy_lambda.sh
   ```

7. **View CloudWatch Dashboard:**
   - Open AWS Console → CloudWatch → Dashboards → `ML-Pipeline-Dashboard`

---

## 📊 Key Files

| File | Purpose |
|------|---------|
| `src/etl.py` | Data ingestion, cleaning, preprocessing |
| `src/eda.py` | Exploratory analysis, visualizations |
| `src/model_trainer.py` | Train Logistic Regression & Random Forest |
| `src/model_evaluator.py` | Evaluate models, log metrics |
| `api/lambda_metrics.py` | API endpoint: Get model performance |
| `api/lambda_pipeline_status.py` | API endpoint: Get pipeline status |
| `infrastructure/step_functions_definition.json` | Automated 3-min pipeline schedule |

---

## 📈 Dataset

**Selected Dataset:** Housing Price Prediction (or Iris/Titanic)
- **Total Records:** 1000+
- **Features:** 12+ numeric/categorical
- **Target Variable:** Price/Class/Survived
- **Source:** Kaggle

---

## 🤖 Machine Learning Models

### Algorithm 1: Logistic Regression
- **Type:** Baseline classification model
- **Training Time:** <1 second
- **Use Case:** Fast, interpretable baseline

### Algorithm 2: Random Forest
- **Type:** Ensemble classification model
- **Training Time:** 2-5 seconds
- **Use Case:** Higher accuracy, feature importance

### Evaluation Metrics
- **Accuracy:** Overall correctness
- **Precision:** True positives / total predicted positives
- **Recall:** True positives / total actual positives
- **F1-Score:** Harmonic mean of precision & recall

---

## 🔄 DataOps Pipeline

**Execution Frequency:** Every 3 minutes
**Orchestration Tool:** AWS Step Functions
**Logging:** AWS CloudWatch

**Pipeline Steps:**
1. Fetch data from S3
2. Perform preprocessing (imputation, normalization)
3. Generate EDA metrics
4. Update visualization data
5. Log execution details

**Dashboard Displays:**
- Last 5 pipeline executions (status, duration, timestamp)
- Data statistics (row count, missing values, feature importance)
- EDA charts (correlation matrix, distributions, etc.)

---

## 📡 MLOps & Monitoring

**Metrics Logged (4+ per model):**
- Accuracy
- Precision
- Recall
- F1-Score
- Inference time
- Model version

**Monitoring Dashboard:**
- Real-time model performance trends
- Model comparison chart
- Data quality metrics
- Pipeline execution history

---

## 🔌 API Endpoints

### Endpoint 1: Get Model Metrics
```
GET /api/v1/models/metrics
Response:
{
  "timestamp": "2026-03-22T10:30:00Z",
  "best_model": "random_forest",
  "metrics": {
    "accuracy": 0.95,
    "precision": 0.93,
    "recall": 0.94,
    "f1_score": 0.935
  },
  "model_version": "v2.1",
  "trained_date": "2026-03-22T09:00:00Z"
}
```

### Endpoint 2: Get Pipeline Status
```
GET /api/v1/pipeline/status
Response:
{
  "timestamp": "2026-03-22T10:32:00Z",
  "last_5_runs": [
    {
      "execution_id": "exec-12345",
      "status": "SUCCEEDED",
      "duration_seconds": 45,
      "records_processed": 1050,
      "timestamp": "2026-03-22T10:30:00Z"
    }
  ],
  "data_statistics": {
    "total_rows": 1050,
    "missing_values": 12,
    "features_engineered": 15
  }
}
```

---

## 📝 Documentation & Submission

### Deliverables:
1. **Word/PDF Document** (`<GroupID>.docx`)
   - Architecture diagram
   - Data pipeline details (screenshots)
   - ML model comparison table
   - API documentation with examples
   - CloudWatch dashboard screenshots
   - Team contributions

2. **Video Demonstration** (5-10 minutes)
   - Project overview
   - Data pipeline execution demo
   - ML model training & comparison
   - API endpoint calls
   - CloudWatch dashboard walkthrough

3. **Virtual Lab Usage**
   - Screenshots showing AWS Virtual Lab
   - Console screenshots with services used
   - Bonus mark (1 point)

---

## 👥 Team Roles & Contributions

| Role | Responsibility | Team Member |
|------|---------------| ------------|
| **Data Engineer** | ETL, preprocessing, EDA | [Name] |
| **ML Engineer** | Model training, evaluation, comparison | [Name] |
| **DevOps/Cloud** | AWS setup, Step Functions, Lambda, Monitoring | [Name] |
| **Documentation Lead** | README, API docs, video script | [Name] |
| **QA/Integration** | Testing, cross-component validation | [Name] |

---

## 🔗 Important Links

- **Group Formation:** [Google Sheets](https://docs.google.com/spreadsheets/d/1cpWTPZUNQJbvVJ6ERo3WTJtJYtPit5w2LsO6smLuk8/edit)
- **Video Submission:** [Google Drive](https://drive.google.com/drive/folders/1RHHojhr3wV7bPQzsfYzHaefwUuPRntA6)
- **Instructor Email:**shreyas.rao@pilani.bits-pilani.ac.in

---

## 📅 Timeline

| Week | Milestone | Tasks |
|------|-----------|-------|
| 1 (by 08-Mar) | Foundation | AWS setup, data ingestion, preprocessing |
| 2 (by 15-Mar) | ML Models | Train 2 algorithms, evaluate, select best |
| 3 (by 22-Mar) | APIs & Monitoring | Deploy Lambda APIs, CloudWatch dashboards |
| 4 (by 02-Apr) | Documentation | Final docs, video, screenshots |
| Buffer | Review & Polish | Testing, bug fixes, final checks |

**Deadline:** 05-April-2026 23:55 UTC

---

## ✅ Marks Breakdown

| Component | Marks |
|-----------|-------|
| Data Pipeline (phases 1.1-1.5) | 6 |
| ML Pipeline (phases 2.1-2.4) | 4 |
| API Access (phases 3.1-3.2) | 2 |
| Documentation & Video | 2 |
| Virtual Lab Usage | 1 |
| **Total** | **15** |

---

## 🆘 Troubleshooting

- **AWS Credentials Error:** Run `aws configure` with correct Access Key ID/Secret
- **S3 Bucket Not Found:** Check bucket name in `config/aws_config.json`
- **Lambda Deployment Failed:** Verify IAM role permissions for Lambda execution
- **Step Functions Not Triggering:** Check EventBridge rule in CloudWatch Events

**Questions?** Email: shreyas.rao@pilani.bits-pilani.ac.in

---

**Last Updated:** March 22, 2026
**Status:** Project Initialization Complete
