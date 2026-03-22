# ✅ AWS DEPLOYMENT & SUBMISSION CHECKLIST

**Assignment:** CCZG506 Assignment I - Cloud-Native ML Application  
**Deadline:** 05-April-2026 23:55 UTC  
**Status:** 70% Complete

---

## 📋 DEPLOYMENT CHECKLIST (20 minutes)

### Phase 1: Prepare AWS (5 minutes)

- [ ] **AWS Account Ready**
  - [ ] Virtual Lab access confirmed
  - [ ] Can login to AWS Console
  - [ ] Have Student ID handy

- [ ] **Local Environment Setup**
  - [ ] AWS CLI installed (`aws --version`)
  - [ ] Python 3.8+ available (`.venv/Scripts/python.exe`)
  - [ ] Can run Python scripts from terminal
  - [ ] boto3 installed (`pip list | grep boto3`)

- [ ] **AWS Credentials Configured**
  - [ ] Run: `aws configure`
  - [ ] Enter: Access Key ID
  - [ ] Enter: Secret Access Key
  - [ ] Enter: Region (us-east-1)
  - [ ] Enter: Output format (json)
  - [ ] Verify: `aws sts get-caller-identity` returns account info

### Phase 2: Test Locally (5 minutes)

- [ ] **Run Local API Tests**
  - [ ] Navigate to: `cd infrastructure`
  - [ ] Run: `python test_api.py`
  - [ ] Expected: 2/3 tests pass (✅✅⚠️)
  - [ ] Check log: `cat api_tests.log`

### Phase 3: Deploy to AWS (10 minutes)

**Option A: Automated Setup**
- [ ] Navigate to: `cd infrastructure`
- [ ] Windows: Run `.\setup.bat`
- [ ] Linux/macOS: Run `./setup.sh`
- [ ] Enter Student ID when prompted
- [ ] Enter AWS Region (default: us-east-1)
- [ ] Confirm deployment when asked
- [ ] Wait for completion message

**Option B: Manual Deployment**
- [ ] Navigate to: `cd infrastructure`
- [ ] Run: `python deploy_aws.py`
- [ ] Monitor: `tail -f deployment.log`
- [ ] Wait for: "✅ All deployment steps completed successfully!"

### Phase 4: Verify Deployment (5 minutes)

- [ ] **S3 Bucket Created**
  - [ ] Run: `aws s3 ls s3://ml-pipeline-{STUDENT_ID}-dev/`
  - [ ] See: data/, models/, logs/ folders

- [ ] **Lambda Functions Created**
  - [ ] Run: `aws lambda list-functions | grep ml-pipeline`
  - [ ] See: 2 functions listed
    - [ ] ml-pipeline-metrics-{STUDENT_ID}
    - [ ] ml-pipeline-status-{STUDENT_ID}

- [ ] **API Gateway Created**
  - [ ] Run: `aws apigateway get-rest-apis | grep ml-pipeline`
  - [ ] See: REST API with ID

- [ ] **Step Functions Created**
  - [ ] Run: `aws stepfunctions list-state-machines | grep ml-pipeline`
  - [ ] See: State machine ARN

- [ ] **EventBridge Configured**
  - [ ] Run: `aws events describe-rule --name ml-pipeline-schedule-{STUDENT_ID}`
  - [ ] See: `"State": "ENABLED"`
  - [ ] See: `"ScheduleExpression": "rate(3 minutes)"`

- [ ] **CloudWatch Logs Active**
  - [ ] Run: `aws logs describe-log-groups | grep /aws/lambda`
  - [ ] See: Lambda log groups created

### Phase 5: Test APIs (5 minutes)

- [ ] **Get API Gateway URL**
  - [ ] AWS Console → API Gateway → ml-pipeline-api
  - [ ] Note: Invoke URL / Stage: prod

- [ ] **Test Metrics Endpoint**
  - [ ] Command: 
    ```bash
    curl https://[API_ID].execute-api.us-east-1.amazonaws.com/prod/api/v1/models/metrics
    ```
  - [ ] Response: JSON with accuracy, precision, recall, f1_score
  - [ ] Status: 200 OK

- [ ] **Test Status Endpoint**
  - [ ] Command:
    ```bash
    curl https://[API_ID].execute-api.us-east-1.amazonaws.com/prod/api/v1/pipeline/status
    ```
  - [ ] Response: JSON with pipeline_status, stages
  - [ ] Status: 200 OK

- [ ] **Save API URL**
  - [ ] Copy: `https://[API_ID].execute-api.us-east-1.amazonaws.com/prod`
  - [ ] Save to: Notepad for documentation

### Phase 6: Monitor Pipeline (5 minutes)

- [ ] **Check CloudWatch Logs**
  - [ ] AWS Console → CloudWatch → Log Groups
  - [ ] View: /aws/lambda/ml-pipeline-metrics
  - [ ] View: /aws/lambda/ml-pipeline-status
  - [ ] See: Recent execution entries

- [ ] **Check Step Functions Execution**
  - [ ] AWS Console → Step Functions
  - [ ] Click: ml-data-pipeline-{STUDENT_ID}
  - [ ] See: Execution history
  - [ ] Click: Latest execution
  - [ ] See: All 5 stages completed ✅

---

## 📄 SUBMISSION DOCUMENT CHECKLIST (2 hours)

### Part 1: Project Overview

- [ ] **Title Page**
  - [ ] Course: CCZG506
  - [ ] Assignment: Assignment I
  - [ ] Title: Cloud-Native ML Application
  - [ ] Team members and Student IDs
  - [ ] Submission date
  - [ ] University/BITS ID

- [ ] **Executive Summary** (1 page)
  - [ ] Project objectives
  - [ ] Technologies used (AWS, Python, scikit-learn)
  - [ ] Key results (91% accuracy achieved)
  - [ ] Timeline and milestones

### Part 2: Architecture Diagrams

- [ ] **High-Level Architecture**
  - [ ] Draw/include: EventBridge → Step Functions → Lambda → S3
  - [ ] Label: All AWS services
  - [ ] Show: Data flow

- [ ] **ML Pipeline Stages**
  - [ ] Stage 1: Data Ingestion (150 samples)
  - [ ] Stage 2: Preprocessing (normalization)
  - [ ] Stage 3: EDA (4 visualizations)
  - [ ] Stage 4: Model Training (2 algorithms)
  - [ ] Stage 5: Evaluation (4 metrics)

- [ ] **Data Flow Diagram**
  - [ ] Source: Iris dataset
  - [ ] Processing: ETL pipeline
  - [ ] Storage: S3 buckets
  - [ ] Models: Trained artifacts
  - [ ] Results: CloudWatch metrics

### Part 3: Sub-Objective 1 Evidence (6 marks)

- [ ] **Data Pipeline Implementation**
  - [ ] Include screenshot: Pipeline execution logs
  - [ ] Show: All 5 stages completed
  - [ ] Highlight: Data ingestion (150 rows)
  - [ ] Highlight: Preprocessing applied

- [ ] **3-Minute Scheduling**
  - [ ] Include screenshot: EventBridge rule
  - [ ] Show: `ScheduleExpression: rate(3 minutes)`
  - [ ] Show: Rule status = ENABLED
  - [ ] Include screenshot: Step Functions execution history

- [ ] **EDA Analysis**
  - [ ] Include 4 screenshots: All visualizations
    - [ ] Correlation heatmap
    - [ ] Feature distributions
    - [ ] Scatter plots
    - [ ] Box plots
  - [ ] Include text: Key findings

- [ ] **Monitoring Setup**
  - [ ] Include screenshot: CloudWatch log groups
  - [ ] Include screenshot: CloudWatch dashboard
  - [ ] Include screenshot: Metrics in dashboard
  - [ ] Include text: What's being monitored

### Part 4: Sub-Objective 2 Evidence (4 marks)

- [ ] **ML Model Architecture**
  - [ ] Document: Logistic Regression (baseline)
  - [ ] Document: Random Forest (100 trees, max_depth=10)
  - [ ] Explain: Why 2 algorithms chosen
  - [ ] Include screenshot: Model code

- [ ] **Data Split (70/30)**
  - [ ] Document: Train samples = 105
  - [ ] Document: Test samples = 45
  - [ ] Explain: Stratified split used
  - [ ] Include screenshot: Code showing split

- [ ] **Model Performance**
  - [ ] Table: Metrics for each model
    
    | Metric | Logistic Regression | Random Forest |
    |--------|-------------------|-----------------|
    | Accuracy | 91.11% | [Value] |
    | Precision | 91.55% | [Value] |
    | Recall | 91.11% | [Value] |
    | F1-Score | 91.07% | [Value] |

  - [ ] Include screenshot: Evaluation report JSON
  - [ ] Include screenshot: Confusion matrix
  - [ ] Include screenshot: Classification report

- [ ] **Monitoring & Alerts**
  - [ ] Include screenshot: CloudWatch metrics
  - [ ] Include screenshot: Model accuracy trend
  - [ ] Document: Monitoring setup

### Part 5: Sub-Objective 3 Evidence (2 marks)

- [ ] **API Endpoint 1: /api/v1/models/metrics**
  - [ ] Include screenshot: API Gateway console
  - [ ] Include screenshot: Request example
  - [ ] Include screenshot: Response (JSON with metrics)
  - [ ] Include: cURL command
  - [ ] Include: Sample response body

- [ ] **API Endpoint 2: /api/v1/pipeline/status**
  - [ ] Include screenshot: API Gateway console
  - [ ] Include screenshot: Request example
  - [ ] Include screenshot: Response (JSON with status)
  - [ ] Include: cURL command
  - [ ] Include: Sample response body

- [ ] **API Testing Results**
  - [ ] Include screenshot: AWS test console
  - [ ] Show: 200 OK responses
  - [ ] Show: Valid JSON responses
  - [ ] Include: Response headers

### Part 6: Technical Implementation

- [ ] **Technology Stack**
  - [ ] Cloud: AWS (Lambda, S3, API Gateway, Step Functions, EventBridge, CloudWatch)
  - [ ] Language: Python 3.12
  - [ ] ML Framework: scikit-learn 1.3.2
  - [ ] Data Processing: pandas 2.0.3
  - [ ] Visualization: matplotlib, seaborn
  - [ ] Infrastructure: CloudFormation

- [ ] **Code Structure**
  - [ ] Include: Folder structure diagram
  - [ ] Include: Key files list
    - [ ] etl.py (280 lines)
    - [ ] eda.py (285 lines)
    - [ ] model_trainer.py (270 lines)
    - [ ] model_evaluator.py (210 lines)
    - [ ] lambda_metrics.py
    - [ ] lambda_pipeline_status.py
  - [ ] Include: Code snippets for key functions

- [ ] **Infrastructure as Code**
  - [ ] Include screenshot: CloudFormation template
  - [ ] Include screenshot: Step Functions definition
  - [ ] Include screenshot: EventBridge configuration
  - [ ] Explain: IaC benefits

### Part 7: Team Contributions

- [ ] **Team Member 1**
  - [ ] Name: [Name]
  - [ ] Student ID: [ID]
  - [ ] Contributions: [List tasks - e.g., 30%]
    - [ ] Data pipeline implementation
    - [ ] Model training

- [ ] **Team Member 2**
  - [ ] Name: [Name]
  - [ ] Student ID: [ID]
  - [ ] Contributions: [List tasks - e.g., 25%]
    - [ ] AWS infrastructure setup
    - [ ] API implementation

- [ ] **Team Member 3** (if applicable)
  - [ ] Name: [Name]
  - [ ] Student ID: [ID]
  - [ ] Contributions: [List tasks - e.g., 25%]
    - [ ] EDA analysis
    - [ ] Testing

- [ ] **[Additional members]**
  - [ ] Similar structure for remaining team members

- [ ] **Summary Table**
  - [ ] Member | Role | Contribution %
  - [ ] Ensure: Total = 100%
  - [ ] Include: Key deliverables per person

### Part 8: Deployment Instructions

- [ ] **Prerequisites**
  - [ ] List: AWS account, AWS CLI, Python 3.8+
  - [ ] Step 1: Configure AWS credentials

- [ ] **Deployment Steps**
  - [ ] Step 1: Set Student ID environment variable
  - [ ] Step 2: Run `python infrastructure/deploy_aws.py`
  - [ ] Step 3: Wait 5-10 minutes
  - [ ] Step 4: Verify resources in AWS Console

- [ ] **Cost Estimation**
  - [ ] S3: ~$0.50/month
  - [ ] Lambda: ~$0.20/month
  - [ ] API Gateway: $0 (free tier)
  - [ ] Total: <$1/month

### Part 9: Screenshots & Evidence

- [ ] **S3 Bucket Screenshots**
  - [ ] Bucket created: ml-pipeline-{STUDENT_ID}-dev
  - [ ] Folders: data, models, logs

- [ ] **Lambda Functions Screenshots**
  - [ ] ml-pipeline-metrics function
  - [ ] ml-pipeline-status function
  - [ ] Function code visible

- [ ] **API Gateway Screenshots**
  - [ ] REST API created
  - [ ] /api/v1/models/metrics endpoint
  - [ ] /api/v1/pipeline/status endpoint
  - [ ] Test endpoint responses

- [ ] **Step Functions Screenshots**
  - [ ] State machine created
  - [ ] All 5 stages defined
  - [ ] Execution history
  - [ ] Successful execution

- [ ] **EventBridge Screenshots**
  - [ ] Rule created: ml-pipeline-schedule
  - [ ] Schedule: rate(3 minutes)
  - [ ] Status: ENABLED
  - [ ] Target: Step Functions

- [ ] **CloudWatch Screenshots**
  - [ ] Log groups created
  - [ ] Recent log entries
  - [ ] Dashboard with metrics
  - [ ] Metric statistics

### Part 10: Appendix

- [ ] **A: Full API Documentation**
  - [ ] Endpoint specifications
  - [ ] Request/response formats
  - [ ] Error codes
  - [ ] Example cURL commands

- [ ] **B: System Architecture Details**
  - [ ] AWS service details
  - [ ] Security considerations
  - [ ] Scalability notes

- [ ] **C: References**
  - [ ] AWS documentation links
  - [ ] scikit-learn documentation
  - [ ] GitHub repositories

- [ ] **Format & Submission**
  - [ ] File format: PDF or Word (.docx)
  - [ ] File name: `CCZG506_Assignment1_Team_{TEAM_ID}.pdf`
  - [ ] Size: 20-30 pages (with screenshots)
  - [ ] Graphics: Clear, labeled diagrams
  - [ ] Text: Times New Roman, 12pt, 1.5 spacing

---

## 🎥 VIDEO DEMONSTRATION CHECKLIST (1 hour)

### Pre-Recording Preparation (10 minutes)

- [ ] **Equipment Setup**
  - [ ] Screen recording software ready (OBS, Camtasia, etc.)
  - [ ] Microphone working
  - [ ] Camera ready (if showing team members)
  - [ ] Screen resolution: 1920x1080 recommended

- [ ] **Demo Environment**
  - [ ] AWS Console tabs open and ready
  - [ ] Terminal ready with commands
  - [ ] AWS services dashboard visible
  - [ ] All prerequisites met

- [ ] **Outline Prepared**
  - [ ] Script written (conversational)
  - [ ] Timing planned (5-10 minutes)
  - [ ] Key points listed
  - [ ] Backups ready (if something fails)

### Recording Script (6-10 minutes)

- [ ] **Section 1: Introduction (1 minute)**
  - [ ] Project title and objectives
  - [ ] Team members introduction
  - [ ] Technologies overview (AWS, ML, Python)
  - [ ] Scope: 150 sample Iris dataset

- [ ] **Section 2: Project Overview (1.5 minutes)**
  - [ ] Show: Architecture diagram
  - [ ] Explain: 5-stage pipeline
  - [ ] Show: Data flow visualization
  - [ ] Mention: 2 ML algorithms, 4 metrics

- [ ] **Section 3: Data Pipeline Execution (2 minutes)**
  - [ ] Pull up: AWS Console
  - [ ] Navigate to: Step Functions
  - [ ] Show: ml-data-pipeline-{STUDENT_ID}
  - [ ] Click: Latest execution
  - [ ] Explain: Each stage (5 of them)
  - [ ] Show: Success status all stages
  - [ ] Duration: Should be 5-10 seconds total

- [ ] **Section 4: ML Model Results (1.5 minutes)**
  - [ ] Navigate to: S3 bucket
  - [ ] Show: evaluation_report.json
  - [ ] Display: Metrics
    - [ ] Accuracy: 91.11%
    - [ ] Precision: 91.55%
    - [ ] Recall: 91.11%
    - [ ] F1-Score: 91.07%
  - [ ] Explain: Why metrics matter
  - [ ] Show: Confusion matrix

- [ ] **Section 5: API Endpoints (1.5 minutes)**
  - [ ] Show: API Gateway console
  - [ ] Display: /api/v1/models/metrics endpoint
  - [ ] Make request: Show curl command or browser
  - [ ] Show: JSON response with metrics
  - [ ] Display: /api/v1/pipeline/status endpoint
  - [ ] Make request: Show response
  - [ ] Explain: How APIs accessed

- [ ] **Section 6: CloudWatch Monitoring (1.5 minutes)**
  - [ ] Navigate to: CloudWatch
  - [ ] Show: Log groups
  - [ ] Show: Recent log entries
  - [ ] Display: Dashboard
  - [ ] Explain: Metrics being tracked
  - [ ] Show: Pipeline execution count

- [ ] **Section 7: Virtual Lab Usage (30 seconds)**
  - [ ] Show: Virtual Lab interface
  - [ ] Mention: Free tier usage
  - [ ] Highlight: No cost for project
  - [ ] Screenshot: AWS account info

- [ ] **Section 8: Team Contributions (1 minute)**
  - [ ] Show: Team member list
  - [ ] Explain: Who did what
  - [ ] Show: Contribution breakdown
  - [ ] Mention: Collaboration process

- [ ] **Section 9: Conclusion (30 seconds)**
  - [ ] Summarize: Project achievements
  - [ ] Highlight: All objectives met
  - [ ] Thank: Viewers/evaluators
  - [ ] Mention: Submission date

### Post-Recording (15 minutes)

- [ ] **Video Editing**
  - [ ] Remove: Long pauses
  - [ ] Trim: Unnecessary parts
  - [ ] Add: Title screen
  - [ ] Add: Team member credits
  - [ ] Adjust: Audio levels
  - [ ] Check: Video quality

- [ ] **Export & Format**
  - [ ] Format: MP4 (most compatible)
  - [ ] Resolution: 1920x1080 or 1280x720
  - [ ] Bitrate: 5000-8000 kbps
  - [ ] Duration: 5-10 minutes
  - [ ] File name: `CCZG506_Assignment1_Video_{TEAM_ID}.mp4`

- [ ] **Review**
  - [ ] Watch full video once
  - [ ] Check: Audio quality
  - [ ] Check: Screen clarity
  - [ ] Check: Timing (within 5-10 min)
  - [ ] Verify: All content present
  - [ ] Check: Team intro/outro

### Submission

- [ ] **File Preparation**
  - [ ] Video size < 500MB (for easy upload)
  - [ ] Backup: Save to multiple locations
  - [ ] Upload: To YouTube (unlisted) or cloud storage

- [ ] **Metadata**
  - [ ] Title: `CCZG506 Assignment I - Team {TEAM_ID}`
  - [ ] Description: Project overview
  - [ ] Tags: AWS, ML, Python, Cloud
  - [ ] Visibility: Unlisted or Private

---

## 📋 FINAL SUBMISSION CHECKLIST

### Ready for Submission?

- [ ] **AWS Deployment Complete**
  - [ ] All 6 AWS resources deployed
  - [ ] APIs tested and working
  - [ ] Pipeline executing every 3 minutes
  - [ ] CloudWatch monitoring active

- [ ] **Submission Document Ready**
  - [ ] 20-30 pages PDF/Word
  - [ ] 10+ screenshots
  - [ ] All diagrams included
  - [ ] Code snippets formatted
  - [ ] Team contributions documented
  - [ ] File name correct

- [ ] **Video Demo Ready**
  - [ ] 5-10 minute duration
  - [ ] All sections covered
  - [ ] Audio clear
  - [ ] Video quality good
  - [ ] File name correct
  - [ ] Uploaded to accessible location

- [ ] **All Files Organized**
  - [ ] Project code in folder
  - [ ] Infrastructure scripts ready
  - [ ] Documentation complete
  - [ ] API tests passing
  - [ ] Everything in GitHub

### Submission Submission

- [ ] **Create Submission Package**
  - [ ] Folder: `CCZG506_Assignment1_Submission_{TEAM_ID}/`
  - [ ] Include: PDF document
  - [ ] Include: Video link (or embed)
  - [ ] Include: Code repository link
  - [ ] Include: AWS architecture notes
  - [ ] Include: README with instructions

- [ ] **Upload to LMS**
  - [ ] Platform: [Your university LMS]
  - [ ] Assignment: CCZG506 Assignment I
  - [ ] Upload: Submission document
  - [ ] Upload: Video or link
  - [ ] Include: Note about AWS resources
  - [ ] Include: Deployment instructions

- [ ] **Verify Submission**
  - [ ] Confirm: Files uploaded
  - [ ] Check: All items present
  - [ ] Verify: Deadline met (05-April-2026 23:55 UTC)
  - [ ] Keep: Proof of submission

- [ ] **Post-Submission**
  - [ ] Save: Backup of all files
  - [ ] Document: Lessons learned
  - [ ] Collect: Team feedback
  - [ ] Plan: Deployment maintenance

---

## 🎉 SUCCESS CRITERIA

**You've successfully completed the assignment if you have:**

- ✅ **Code Complete** (5/5 pipeline stages working)
- ✅ **AWS Deployed** (All 6 services active)
- ✅ **APIs Working** (Both endpoints responding)
- ✅ **Documents Submitted** (PDF with screenshots)
- ✅ **Video Submitted** (5-10 min demo)
- ✅ **Team Documented** (Contributions recorded)
- ✅ **On Time** (Before 05-April-2026 23:55 UTC)

---

**Current Status:** 70% Complete  
**Remaining Work:** 4-5 hours  
**Estimated Completion:** Today or tomorrow  

**Next Action:** Run `python infrastructure/deploy_aws.py`

🚀 **Let's finish this assignment strong!** 🚀

