# ML Pipeline Setup Guide

## Prerequisites

### System Requirements
- **OS**: Windows, macOS, or Linux
- **Python**: 3.9 or higher
- **Git**: Latest version
- **RAM**: Minimum 4GB, recommended 8GB
- **Disk Space**: 2GB for development environment

### AWS Requirements
- **AWS Account**: Active with billing enabled
- **Virtual Lab Access**: From BITS portal
- **AWS CLI**: Installed and configured
- **IAM Permissions**: EC2, S3, Lambda, Step Functions, CloudWatch, CloudFormation

### IDE
- **Visual Studio Code** (recommended)
- Extensions: Python, AWS Toolkit, Jupyter

---

## Installation Steps

### Step 1: Clone Repository

```bash
# Navigate to desired directory
cd ~/projects

# Clone repository
git clone https://github.com/<your-repo>/API-Assignemnt.git
cd API-Assignemnt

# Create branch for your work
git checkout -b development
```

### Step 2: Setup Python Environment

#### On Windows (PowerShell)
```powershell
# Create virtual environment
python -m venv venv

# Activate environment
.\venv\Scripts\Activate.ps1

# Upgrade pip
python -m pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

#### On macOS/Linux (Bash)
```bash
# Create virtual environment
python3 -m venv venv

# Activate environment
source venv/bin/activate

# Upgrade pip
pip install --upgrade pip

# Install dependencies
pip install -r requirements.txt
```

### Step 3: Configure AWS

```bash
# Configure AWS CLI
aws configure

# Enter credentials (from Virtual Lab)
AWS Access Key ID: [your-key]
AWS Secret Access Key: [your-secret]
Default region name: us-east-1
Default output format: json

# Verify configuration
aws sts get-caller-identity
```

**Expected Output:**
```json
{
    "UserId": "XXXXX",
    "Account": "123456789",
    "Arn": "arn:aws:iam::123456789:user/student"
}
```

### Step 4: Update Configuration Files

#### Edit `config/aws_config.json`
```json
{
  "aws": {
    "region": "us-east-1",
    "profile": "default"
  },
  "s3": {
    "bucket_name": "ml-pipeline-YOUR_STUDENT_ID",
    ...
  }
}
```

**Replace `YOUR_STUDENT_ID`** with your BITS ID (e.g., `ml-pipeline-2023A7PS1234P`)

#### Edit `config/pipeline_config.json`
- Update dataset paths if using custom dataset
- Adjust schedule if needed (currently 3 minutes)

#### Edit `config/ml_config.json`
- Review hyperparameters for algorithms
- Adjust evaluation metrics if needed

### Step 5: Setup AWS Resources

#### Option A: Using Script (Recommended)

```bash
# Make script executable (Linux/macOS)
chmod +x scripts/setup_aws_resources.sh

# Run setup script
./scripts/setup_aws_resources.sh

# Follow prompts for Student ID, Region, Environment
```

#### Option B: Manual Setup

```bash
# Create S3 bucket
aws s3 mb s3://ml-pipeline-YOUR_STUDENT_ID --region us-east-1

# Create necessary directories
aws s3api put-object --bucket ml-pipeline-YOUR_STUDENT_ID --key data/raw/
aws s3api put-object --bucket ml-pipeline-YOUR_STUDENT_ID --key models/

# Create IAM role (replace ACCOUNT_ID)
aws iam create-role \
  --role-name ml-pipeline-role \
  --assume-role-policy-document file://scripts/lambda_trust_policy.json
```

### Step 6: Download Dataset

**Option A: Automatic (Iris Dataset)**
```python
from sklearn.datasets import load_iris
import pandas as pd

iris = load_iris()
df = pd.DataFrame(iris.data, columns=iris.feature_names)
df['species'] = iris.target
df.to_csv('data/raw/iris.csv', index=False)
```

**Option B: From Kaggle**
```bash
# Install Kaggle CLI
pip install kaggle

# Configure credentials (from Kaggle profile)
kaggle datasets download -d uciml/iris
unzip iris.zip -d data/raw/

# Or download Titanic dataset
kaggle datasets download -d titanic
```

**Option C: Manual Download**
- Visit [Kaggle Datasets](https://www.kaggle.com/datasets)
- Download CSV file
- Save to `data/raw/`

**Supported Datasets:**
- **Iris** (150 rows, 4 features, 3 classes)
- **Titanic** (891 rows, 11 features, binary classification)
- **Housing** (506 rows, 13 features, regression)

---

## Running the Pipeline

### Method 1: One-Command Execution (Recommended)

```bash
# Run complete pipeline
python scripts/run_pipeline.py

# Output will show:
# ✅ Stage 1: Downloading dataset
# ✅ Stage 2: Running ETL pipeline
# ✅ Stage 3: Running EDA analysis
# ✅ Stage 4: Running ML model training
# ✅ Stage 5: Running ML model evaluation
```

### Method 2: Step-by-Step Execution

#### Step 1: Data ETL

```bash
# Open Python interactive shell
python

# Run ETL
from src.etl import run_etl_pipeline
df, metadata = run_etl_pipeline("data/raw/iris.csv")
print(f"Processed data shape: {df.shape}")
```

#### Step 2: EDA

```python
from src.eda import run_eda_analysis
report = run_eda_analysis(df)
print(f"EDA visualizations saved: {report['visualizations'].keys()}")
```

#### Step 3: Model Training & Evaluation

```python
from src.model_trainer import train_ml_pipeline
from src.model_evaluator import evaluate_ml_pipeline

models, paths = train_ml_pipeline(df)
results = evaluate_ml_pipeline(models, X_test, y_test)
print(f"Best model: {results['best_model']}")
```

### Method 3: Using Jupyter Notebooks

```bash
# Start Jupyter
jupyter notebook

# Navigate to notebooks/ and open:
# - 01_data_exploration.ipynb
# - 02_eda_analysis.ipynb
# - 03_model_training.ipynb
# - 04_model_evaluation.ipynb
```

---

## Verifying Setup

### Checklist

- [ ] Python environment activated
- [ ] All dependencies installed (`pip list | grep scikit`)
- [ ] AWS credentials configured (`aws sto get-caller-identity`)
- [ ] S3 bucket created (`aws s3 ls | grep ml-pipeline`)
- [ ] Dataset downloaded (`ls data/raw/`)
- [ ] Configuration files updated with Student ID
- [ ] IAM roles created with necessary permissions

### Quick Test

```bash
# Test Python setup
python -c "import pandas, sklearn, boto3; print('✅ All imports OK')"

# Test AWS setup
aws sts get-caller-identity

# Test pipeline
python scripts/run_pipeline.py
```

---

## Troubleshooting

### Issue: AWS Credentials Not Found
**Solution:**
```bash
# Reconfigure AWS CLI
aws configure --profile default

# Or set environment variables
export AWS_ACCESS_KEY_ID=your-key
export AWS_SECRET_ACCESS_KEY=your-secret
export AWS_DEFAULT_REGION=us-east-1
```

### Issue: S3 Bucket Already Exists
**Solution:**
- Add random suffix to bucket name (e.g., `ml-pipeline-2023A7PS1234P-v2`)
- Or use existing bucket if you created it earlier

### Issue: Permission Denied for Lambda Deployment
**Solution:**
```bash
# Verify IAM role has Lambda permissions
aws iam attach-role-policy \
  --role-name ml-pipeline-role \
  --policy-arn arn:aws:iam::aws:policy/AWSLambdaFullAccess
```

### Issue: Memory Error During EDA
**Solution:**
- Use smaller dataset (first 500 rows)
- Increase system RAM or use cloud environment
- Process data in batches

### Issue: Models Not Training
**Solution:**
```bash
# Check scikit-learn version
pip show scikit-learn

# Reinstall if needed
pip install --upgrade scikit-learn
```

---

## Project Structure Post-Setup

```
API-Assignemnt/
├── venv/                          # Virtual environment
├── data/
│   ├── raw/
│   │   └── iris.csv              # Downloaded dataset
│   ├── processed/
│   │   └── iris_processed.csv    # Cleaned & preprocessed
│   └── metadata/
│       ├── preprocessing_metadata.json
│       ├── eda_report.json
│       └── evaluation_report.json
├── models/
│   ├── logistic_regression_model.joblib
│   ├── random_forest_model.joblib
│   └── model_metadata.json
├── src/
│   ├── etl.py                    # ETL implementation
│   ├── eda.py                    # EDA implementation
│   ├── model_trainer.py          # Model training
│   ├── model_evaluator.py        # Model evaluation
│   ├── logger.py                 # Logging setup
│   └── utils.py                  # Utilities
├── api/
│   ├── lambda_metrics.py         # API: Get metrics
│   ├── lambda_pipeline_status.py # API: Get status
│   └── api_config.py             # API configuration
├── scripts/
│   ├── run_pipeline.py           # Main pipeline executor
│   ├── test_apis.py              # API test suite
│   └── setup_aws_resources.sh    # AWS setup script
└── config/
    ├── aws_config.json           # AWS settings
    ├── pipeline_config.json      # Pipeline settings
    └── ml_config.json            # ML settings
```

---

## Next Steps

1. **Verify Setup**
   - Run `python scripts/run_pipeline.py`
   - Check `data/metadata/` for outputs

2. **Develop LocallyFirst**
   - Test with Jupyter notebooks
   - Verify model training works

3. **Deploy to AWS Cloud**
   - Create API Gateway endpoints
   - Deploy Lambda functions
   - Configure CloudWatch dashboards

4. **Automate with Step Functions**
   - Deploy state machine
   - Setup EventBridge schedule
   - Configure monitoring & alerts

5. **Document & Video**
   - Capture screenshots
   - Record execution demo
   - Create presentation video

---

## Support & Resources

### Documentation
- [AWS Documentation](https://docs.aws.amazon.com/)
- [scikit-learn Guide](https://scikit-learn.org/stable/documentation.html)
- [Pandas Documentation](https://pandas.pydata.org/docs/)

### Troubleshooting
- Check logs: `data/metadata/*.log`
- AWS CloudWatch: Console → Logs
- GitHub Issues: [Your Repository](https://github.com/your-repo)

### Team Communication
- Use slack/Teams for collaboration
- Document decisions in wiki
- Share learnings in team meetings

---

**Last Updated**: March 22, 2026
**Status**: Ready for Development
**Contact**: Your Instructor Email
