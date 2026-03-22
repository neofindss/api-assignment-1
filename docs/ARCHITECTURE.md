# ML Pipeline Architecture

## System Overview

```
┌─────────────────────────────────────────────────────────────────┐
│                     AWS Cloud Infrastructure                     │
├─────────────────────────────────────────────────────────────────┤
│                                                                   │
│  ┌─────────────┐     ┌──────────────────┐    ┌────────────┐   │
│  │ S3 Bucket   │────▶│  Step Functions  │───▶│  Lambda    │   │
│  │ (Raw Data)  │     │  (Orchestration) │    │  Functions │   │
│  └─────────────┘     └──────────────────┘    └────────────┘   │
│                            │                        │            │
│                            │                        ▼            │
│                            │                   ┌──────────────┐  │
│                            │                   │ Data ETL     │  │
│                            │                   │ Preprocess   │  │
│                            │                   │ EDA          │  │
│                            │                   └──────────────┘  │
│                            │                        │            │
│                            ▼                        ▼            │
│                    ┌─────────────────┐                           │
│                    │  SageMaker      │                           │
│                    │  ML Training    │                           │
│                    │  Model Storage  │                           │
│                    └─────────────────┘                           │
│                            │                                     │
│                            ▼                                     │
│            ┌─────────────────────────────────┐                  │
│            │    CloudWatch Monitoring        │                  │
│            │    Logs & Metrics               │                  │
│            │    Dashboards & Alerts          │                  │
│            └─────────────────────────────────┘                  │
│                            │                                     │
│                            ▼                                     │
│              ┌──────────────────────────┐                       │
│              │  API Gateway + Lambda    │                       │
│              │  REST API Endpoints      │                       │
│              └──────────────────────────┘                       │
│                                                                   │
└─────────────────────────────────────────────────────────────────┘
```

## Component Details

### 1. Data Ingestion Layer
- **S3 Bucket**: Stores raw data, processed data, models, and artifacts
- **Data Sources**: Kaggle, local files, or public datasets
- **Versioning**: Enabled for data tracking and rollback

### 2. Orchestration Layer
- **AWS Step Functions**: Orchestrates the entire pipeline
- **EventBridge**: Triggers pipeline execution every 3 minutes
- **Scheduling**: Fully serverless, event-driven architecture

### 3. Processing Layer

#### Data ETL (Extract-Transform-Load)
```
Raw Data → Load → Validate → Clean → Preprocess → Normalize → Output
                      ↓
                  Missing Values
                  Data Type Validation
                  Outlier Detection
```

**Activities:**
- Data ingestion from S3
- Missing value imputation (mean strategy for numeric)
- Categorical encoding (one-hot, label encoding)
- Data normalization (StandardScaler)
- Quality metrics logging

#### EDA (Exploratory Data Analysis)
**Analysis Performed:**
- Correlation matrix (Pearson correlation)
- Feature importance (variance-based)
- Distribution analysis (histograms, box plots)
- Univariate analysis (statistics, distributions)
- Bivariate analysis (scatter plots, correlation pairs)

**Visualizations Generated:**
- Correlation heatmap
- Distribution plots
- Scatter plots
- Box plots
- Feature importance charts

### 4. Machine Learning Layer

#### Algorithm 1: Logistic Regression
- **Type**: Linear classification model
- **Training Time**: < 1 second
- **Use Case**: Fast baseline, interpretable model
- **Best For**: Understanding feature relationships

#### Algorithm 2: Random Forest
- **Type**: Ensemble classification model
- **n_estimators**: 100 trees
- **max_depth**: 10 levels
- **Use Case**: Higher accuracy, feature importance extraction
- **Best For**: Production deployments

#### Model Evaluation
**Metrics Tracked (4+ per model):**
- Accuracy: Overall correctness rate
- Precision: Positive prediction accuracy
- Recall: True positive identification rate
- F1-Score: Harmonic mean of precision & recall

**Train/Test Split:**
- Training: 70% of data
- Testing: 30% of data
- Random seed: 42 (for reproducibility)
- Stratification: Applied for balanced class distribution

### 5. Monitoring Layer

#### CloudWatch Metrics
- **Namespace**: `MLPipeline`
- **Custom Metrics:**
  - `PipelineExecutionCount`: Tracks pipeline runs
  - `Model_{name}_Accuracy`: Model performance
  - `Model_{name}_Precision`: Prediction precision
  - `Model_{name}_Recall`: Recall rate
  - `Model_{name}_F1Score`: F1 score

#### Logging
- **Log Groups**: `/aws/ml-pipeline`
- **Retention**: 30 days
- **Format**: JSON structured logs
- **Details**: Execution ID, timestamp, metrics, errors

#### Dashboard
**Displays:**
- Real-time metric trends
- Model performance comparison
- Pipeline execution history
- Data quality metrics
- Error rate tracking

### 6. API Layer

#### Endpoint 1: `/api/v1/models/metrics`
**Purpose**: Retrieve latest model performance metrics
**Method**: GET
**Parameters**:
- `model_name` (optional): Specific model, default = best model

**Response**:
```json
{
  "timestamp": "2026-03-22T10:30:00Z",
  "best_model": "random_forest",
  "metrics": {
    "accuracy": 0.95,
    "precision": 0.93,
    "recall": 0.94,
    "f1_score": 0.935
  },
  "status": "success"
}
```

#### Endpoint 2: `/api/v1/pipeline/status`
**Purpose**: Get pipeline execution status and data statistics
**Method**: GET
**Parameters**:
- `limit` (optional): Execution records to return, default = 5

**Response**:
```json
{
  "timestamp": "2026-03-22T10:32:00Z",
  "pipeline_status": "active",
  "last_5_runs": [
    {
      "execution_id": "exec-12345",
      "status": "SUCCEEDED",
      "duration_seconds": 45
    }
  ],
  "data_statistics": {
    "total_rows": 1050,
    "missing_values": 12
  },
  "status": "success"
}
```

## Data Flow

```
┌─────────────────────────────────────────────────────────────────┐
│ Every 3 Minutes (EventBridge Trigger)                           │
└────────────────────────────┬────────────────────────────────────┘
                             │
                             ▼
                    ┌────────────────────┐
                    │ Step Functions     │
                    │ State Machine      │
                    │ Starts Execution   │
                    └────────┬───────────┘
                             │
        ┌────────────────────┼────────────────────┐
        │                    │                    │
        ▼                    ▼                    ▼
    ┌────────┐          ┌────────┐          ┌────────┐
    │ Ingest │          │Process │          │  EDA   │
    │ Data   │──────────▶│  Data  │──────────▶Analysis│
    └────────┘          └────────┘          └────────┘
        │                    │                    │
        ▼                    ▼                    ▼
    S3 Raw              S3 Processed         S3 Metadata
      Data              & Stats              & Reports
        │                    │                    │
        ▼                    ▼                    ▼
    CloudWatch Logs & Metrics
        │
        ▼
    Dashboard Update
```

## Model Training Flow (Daily/On-Demand)

```
Preprocessed Data
        │
        ▼
┌───────────────────┐
│  Data Splitting   │
│  70% train        │
│  30% test         │
└────┬──────────┬───┘
     │          │
     ▼          ▼
Training Set  Test Set
     │          │
     ▼          ▼
┌─────────────────────────────┐
│  Model 1: Logistic Reg.     │
│  Model 2: Random Forest     │
│  Train on 70% data          │
└────┬────────────┬───────────┘
     │            │
     ▼            ▼
  Model 1      Model 2
  Predict      Predict
  on Test      on Test
     │            │
     ▼            ▼
Metrics:       Metrics:
- Accuracy     - Accuracy
- Precision    - Precision
- Recall       - Recall
- F1-Score     - F1-Score
     │            │
     └────┬───────┘
          ▼
    ┌──────────────┐
    │ Comparison   │
    │ Select Best  │
    │ Model        │
    └──────────────┘
          │
          ▼
    Save to S3
    Log Metrics
```

## Technology Stack

| Component | Technology | Version |
|-----------|-----------|---------|
| Orchestration | AWS Step Functions | N/A |
| Scheduling | AWS EventBridge | N/A |
| Storage | AWS S3 | N/A |
| ML Training | scikit-learn | 1.3.2 |
| Data Processing | pandas, numpy | Latest |
| Visualization | matplotlib, seaborn | Latest |
| APIs | AWS Lambda + API Gateway | Python 3.11 |
| Monitoring | AWS CloudWatch | N/A |
| Logging | Python logging + CloudWatch | N/A |
| IaC | CloudFormation, Terraform | N/A |

## Key Metrics & KPIs

1. **Pipeline Reliability**
   - Execution success rate: Target > 99%
   - Average execution time: < 2 minutes

2. **Model Performance**
   - Accuracy threshold: > 85%
   - F1-Score: >= 0.80

3. **System Performance**
   - API response time: < 500ms
   - Data processing throughput: > 1000 rows/sec

## Security Considerations

1. **IAM Security**
   - Least privilege principle
   - Role-based access control

2. **Data Protection**
   - S3 encryption at rest (SSE-S3)
   - Encryption in transit (TLS/SSL)

3. **Access Control**
   - CloudWatch Logs encryption
   - Lambda execution role restrictions

4. **Monitoring**
   - CloudTrail logging for audit
   - CloudWatch alarms for anomalies

## Scalability & Performance

1. **Serverless Architecture**
   - Auto-scales with demand
   - No infrastructure management

2. **Data Volume**
   - Current: 1000+ rows per pipeline run
   - Scalable to billions of rows

3. **Model Training**
   - Parallelizable algorithms
   - Ready for distributed training

## Cost Optimization

1. **Use AWS Free Tier** when available
2. **On-demand Lambda** pricing
3. **S3 lifecycle policies** for old data
4. **CloudWatch Insights** for efficient logging
5. **Reserved capacity** for predictable workloads

---

**Last Updated**: March 22, 2026
**Architect**: ML Pipeline Team
**Version**: 1.0
