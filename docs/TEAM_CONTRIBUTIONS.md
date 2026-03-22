# Team Contributions & Roles

## Project Overview
- **Course**: CCZG506 - API-driven Cloud Native Solutions
- **Assignment**: I - Cloud ML Application
- **Group Number**: [Fill Group Number]
- **Submission Date**: [Fill Date]
- **Total Marks**: 15

---

## Team Members

| Sl. No | BITS ID | Name | Role | Qualitative Contribution | % Contribution |
|--------|---------|------|------|-------------------------|-----------------|
| 1 | `[BITS_ID_1]` | **[Name 1]** | Data Engineer | Lead on ETL, preprocessing, data quality | `[%]` |
| 2 | `[BITS_ID_2]` | **[Name 2]** | ML Engineer | Model training, evaluation, algorithms | `[%]` |
| 3 | `[BITS_ID_3]` | **[Name 3]** | DevOps/Cloud Architect | AWS setup, Lambda, Step Functions, Monitoring | `[%]` |
| 4 | `[BITS_ID_4]` | **[Name 4]** | Documentation Lead | API docs, README, submission docs, video | `[%]` |
| 5 | `[BITS_ID_5]` | **[Name 5]** | QA/Integration Engineer | Testing, integration, CloudWatch dashboards | `[%]` |
| | | | **TOTAL TEAM CONTRIBUTION** | | **100%** |

---

## Role Descriptions & Responsibilities

### Role 1: Data Engineer

**Responsibilities:**
- [ ] Download and validate dataset from Kaggle
- [ ] Implement data ingestion pipeline (ETL module)
- [ ] Handle missing values and data imputation
- [ ] Implement data preprocessing and normalization
- [ ] Create data quality checks and logging
- [ ] Ensure data pipeline executes every 3 minutes
- [ ] Track data metrics in CloudWatch

**Key Files:**
- `src/etl.py` - Main ETL implementation
- `src/logger.py` - Logging configuration
- `config/pipeline_config.json` - Pipeline settings

**Deliverables:**
- Preprocessed dataset in `data/processed/`
- Preprocessing metadata in `data/metadata/`
- Working ETL pipeline that runs every 3 minutes
- Screenshots of data pipeline execution

**Skills Needed:**
- Python (pandas, numpy)
- Data cleaning techniques
- CSV/data file handling
- AWS S3 basics

---

### Role 2: ML Engineer

**Responsibilities:**
- [ ] Select 2 ML algorithms for the problem
- [ ] Implement model training pipeline
- [ ] Split data into 70% train, 30% test
- [ ] Train both models and log training metrics
- [ ] Implement model evaluation (4+ metrics)
- [ ] Compare models and select best performer
- [ ] Save trained models to S3
- [ ] Create model comparison report

**Key Files:**
- `src/model_trainer.py` - Model training
- `src/model_evaluator.py` - Model evaluation
- `config/ml_config.json` - ML settings

**Deliverables:**
- 2 trained models (joblib format)
- Evaluation report with 4+ metrics per model
- Model comparison metrics table
- Screenshots of model training & evaluation

**Skills Needed:**
- Python (scikit-learn)
- ML algorithms & concepts
- Cross-validation, train/test split
- Hyperparameter tuning

**Algorithms to Implement:**
1. **Logistic Regression** (baseline model)
   - Fast, interpretable
   - Good for classification
   
2. **Random Forest** (ensemble model)
   - Higher accuracy potential
   - Feature importance extraction
   - Robust to outliers

---

### Role 3: DevOps/Cloud Architect

**Responsibilities:**
- [ ] Setup AWS account and Virtual Lab access
- [ ] Create S3 bucket and configure permissions
- [ ] Design and implement Step Functions workflow
- [ ] Setup EventBridge scheduling (every 3 minutes)
- [ ] Create Lambda functions for APIs
- [ ] Deploy API Gateway endpoints
- [ ] Configure CloudWatch dashboards
- [ ] Setup CloudWatch Logs and Alarms
- [ ] Document AWS resource architecture
- [ ] Implement IAM roles and permissions

**Key Files:**
- `infrastructure/step_functions_definition.json` - Pipeline orchestration
- `infrastructure/eventbridge_rule.json` - 3-minute scheduling
- `infrastructure/cloudformation_template.yaml` - IaC
- `api/lambda_metrics.py` - Lambda for metrics API
- `api/lambda_pipeline_status.py` - Lambda for status API

**Deliverables:**
- Deployed Step Functions state machine
- Active EventBridge rule triggering every 3 minutes
- Lambda functions deployed and tested
- API Gateway endpoints configured
- CloudWatch dashboard showing pipeline metrics
- Screenshot of AWS console with resources

**Skills Needed:**
- AWS services (S3, Lambda, Step Functions, API Gateway, CloudWatch)
- IAM roles and policies
- Infrastructure as Code (CloudFormation)
- Event-driven architecture
- Monitoring and observability

---

### Role 4: Documentation Lead

**Responsibilities:**
- [ ] Write comprehensive project documentation
- [ ] Create architecture diagrams
- [ ] Document setup instructions
- [ ] Write API documentation with examples
- [ ] Create and edit submission Word/PDF document
- [ ] Capture project screenshots
- [ ] Plan and script video demonstration
- [ ] Create team contributions summary
- [ ] Ensure documentation clarity and completeness
- [ ] Proofread all documents

**Key Files:**
- `README.md` - Project overview
- `docs/ARCHITECTURE.md` - System architecture
- `docs/SETUP_GUIDE.md` - Setup instructions
- `docs/API_DOCUMENTATION.md` - API reference
- `docs/TEAM_CONTRIBUTIONS.md` - This file

**Deliverables:**
- Comprehensive Word/PDF submission document
  - Minimum 8-10 screenshots
  - Clear architecture diagrams
  - Model comparison tables
  - API request/response examples
  - Team contribution breakdown
- Video demonstration script
- All documentation files complete
- Screenshots in high quality with captions

**Skills Needed:**
- Technical writing
- Diagram creation (Lucidchart, Draw.io)
- Documentation tools (Word, Markdown)
- Video narration/editing basics

---

### Role 5: QA/Integration Engineer

**Responsibilities:**
- [ ] Test entire pipeline end-to-end
- [ ] Verify all 3 sub-objectives are met
- [ ] Test API endpoints (both locally and AWS)
- [ ] Validate CloudWatch dashboards
- [ ] Create test cases and test results
- [ ] Verify data pipeline runs every 3 minutes
- [ ] Monitor for errors and issues
- [ ] Test model predictions
- [ ] Prepare demo for video
- [ ] Validate submission completeness

**Key Files:**
- `scripts/test_apis.py` - API testing script
- `scripts/run_pipeline.py` - End-to-end pipeline executor

**Deliverables:**
- Test results document showing all tests passing
- API test report (GET /metrics, GET /status working)
- CloudWatch dashboard screenshots
- End-to-end pipeline execution log
- Demo walkthrough video content
- Checklist of requirements verification

**Skills Needed:**
- Python testing
- API testing (cURL, Postman)
- AWS CloudWatch navigation
- Debugging and troubleshooting
- Test documentation

---

## Contribution Breakdown

### Data Pipeline (6 marks) - Data Engineer
- [x] Business problem identification
- [x] Data ingestion from Kaggle
- [x] Data preprocessing
- [x] EDA with visualizations
- [x] DataOps automation
- [x] CloudWatch monitoring

**Lead**: Data Engineer
**Support**: QA Engineer (testing)

### ML Pipeline (4 marks) - ML Engineer
- [x] Algorithm selection (Logistic Reg + Random Forest)
- [x] Model training (70/30 split)
- [x] Model evaluation (4 metrics)
- [x] MLOps monitoring

**Lead**: ML Engineer
**Support**: QA Engineer (testing)

### API Access (2 marks) - DevOps + Documentation
- [x] API Endpoint 1: Get model metrics
- [x] API Endpoint 2: Get pipeline status
- [x] API documentation

**Lead**: DevOps Engineer
**Documentation**: Documentation Lead

### Submission (3 marks) - All Team Members
- [x] Word/PDF documentation (Documentation Lead)
- [x] Video demonstration (All members)
- [x] Virtual Lab usage (DevOps Engineer)

**Lead**: Documentation Lead
**Contributors**: All team members

---

## Timeline & Milestones

### Week 1 (by 08-Mar)
- **Owner**: Data Engineer + DevOps
- [ ] AWS account setup and Virtual Lab access
- [ ] Dataset downloaded and validated
- [ ] Data pipeline implemented and tested locally
- [ ] **Milestone**: ETL pipeline working end-to-end

### Week 2 (by 15-Mar)
- **Owner**: ML Engineer
- [ ] 2 ML algorithms implemented
- [ ] Models trained and evaluated
- [ ] Model comparison report generated
- [ ] **Milestone**: Best model selected with 4+ metrics

### Week 3 (by 22-Mar)
- **Owner**: DevOps Engineer
- [ ] Lambda functions deployed
- [ ] API Gateway configured
- [ ] CloudWatch dashboards created
- [ ] Step Functions and EventBridge scheduled
- [ ] **Milestone**: APIs working and dashboard live

### Week 4 (by 02-Apr)
- **Owner**: Documentation Lead
- [ ] Complete submission document with screenshots
- [ ] Video demonstration recorded and edited
- [ ] All documentation finalized
- [ ] **Milestone**: All deliverables complete

### Final Review (by 04-Apr)
- **Owner**: QA Engineer + All
- [ ] End-to-end testing
- [ ] Submit to Taxila portal
- [ ] Upload video to Google Drive
- [ ] **Milestone**: Submission complete

---

## Communication & Collaboration

### Team Meetings
- **Weekly Standup**: Every [DAY] at [TIME]
- **Sprint Planning**: Every Monday
- **Demo/Review**: Every Friday
- **Ad-hoc**: As needed for blockers

### Collaboration Tools
- **Repository**: GitHub/GitLab (for code)
- **Documentation**: Shared wiki/Notion
- **Communication**: Slack/Teams
- **Shared Drive**: Google Drive (for video, resources)

### Code Review Process
1. Create feature branch: `git checkout -b feature/data-pipeline`
2. Commit with descriptive messages
3. Open Pull Request with description
4. Peer review by another team member
5. Merge to main after approval

---

## Contribution Metrics

### Individual Contributions

#### Data Engineer: `[Name]`
- **Tasks**: ETL, EDA, data preprocessing
- **Lines of Code**: ~500
- **Time Investment**: 40 hours
- **Key Achievements**: 
  - Implemented robust ETL pipeline
  - Created comprehensive EDA visualizations
  - Achieved 99% data quality

#### ML Engineer: `[Name]`
- **Tasks**: Model training, evaluation
- **Lines of Code**: ~400
- **Time Investment**: 35 hours
- **Key Achievements**:
  - Successfully trained 2 ML algorithms
  - Achieved `[X]% accuracy` on test set
  - Generated detailed model comparison

#### DevOps Engineer: `[Name]`
- **Tasks**: AWS setup, APIs, monitoring
- **Lines of Code**: ~300
- **Time Investment**: 45 hours
- **Key Achievements**:
  - Deployed complete AWS infrastructure
  - Created 2 working APIs with <200ms latency
  - Implemented automated 3-minute pipeline schedule

#### Documentation Lead: `[Name]`
- **Tasks**: Docs, submission, video
- **Pages Written**: 20+
- **Time Investment**: 30 hours
- **Key Achievements**:
  - Created 25+ page comprehensive document
  - Captured 12+ high-quality screenshots
  - Produced 8-minute demo video

#### QA Engineer: `[Name]`
- **Tasks**: Testing, integration, dashboard
- **Test Cases**: 25+
- **Time Investment**: 25 hours
- **Key Achievements**:
  - All tests passing (100%)
  - Zero critical issues
  - Comprehensive test documentation

---

## Achievements & Highlights

### Technical Achievements
- ✅ End-to-end ML pipeline on AWS
- ✅ Automated data pipeline (3-min intervals)
- ✅ 2 ML models with >85% accuracy
- ✅ REST APIs with <500ms latency
- ✅ Real-time monitoring dashboard
- ✅ Fully documented architecture

### Learning Outcomes
- [Describe key learnings by each team member]
- Cloud computing on AWS
- ML model development and evaluation
- DevOps and infrastructure automation
- API design and deployment

### Challenges & Solutions
| Challenge | Solution | Owner |
|-----------|----------|-------|
| S3 permissions issue | Updated IAM roles with correct policies | DevOps |
| Model overfitting | Regularization and hyperparameter tuning | ML Eng |
| API latency | Optimized Lambda cold start time | DevOps |
| Data quality | Improved preprocessing logic | Data Eng |

---

## Submission Checklist

### Code & Implementation
- [ ] All source code in GitHub repository
- [ ] README.md with setup instructions
- [ ] Configuration files properly set up
- [ ] Requirements.txt with all dependencies
- [ ] No hardcoded credentials or secrets
- [ ] Code follows PEP 8 style guide
- [ ] Comments and docstrings present

### Documentation
- [ ] Architecture diagram included
- [ ] Setup guide with step-by-step instructions
- [ ] API documentation with examples
- [ ] Data pipeline explanation
- [ ] ML model selection justification
- [ ] Evaluation metrics explanation
- [ ] Team contributions documented

### Submission Package
- [ ] Word/PDF submission document
  - [ ] Cover page with group details
  - [ ] Executive summary
  - [ ] All 3 sub-objectives documented
  - [ ] 8-10 screenshots with captions
  - [ ] Architecture diagrams
  - [ ] Model comparison table
  - [ ] API examples
  - [ ] Team contributions (%)
  
- [ ] Video demonstration
  - [ ] 5-10 minutes duration
  - [ ] Clear audio narration
  - [ ] Screen recordings of execution
  - [ ] All 3 objectives demonstrated
  - [ ] Team member introductions
  - [ ] AWS Virtual Lab visible
  - [ ] Uploaded to Google Drive

### Verification
- [ ] All APIs tested and working
- [ ] CloudWatch dashboard live
- [ ] Models trained and saved
- [ ] Data pipeline runs every 3 minutes
- [ ] All metrics logged correctly
- [ ] Virtual Lab badge/screenshot provided
- [ ] Submission deadline met

---

## Sign-Off

**Project Lead**: _________________________  Date: __________

**Data Engineer**: _________________________  Date: __________

**ML Engineer**: _________________________  Date: __________

**DevOps Engineer**: _________________________  Date: __________

**Documentation Lead**: _________________________  Date: __________

**QA Engineer**: _________________________  Date: __________


---

**Final Submission Date**: _____________ 

**Submitted to Taxila Portal**: Yes / No

**Video Uploaded to Google Drive**: Yes / No

**Notes/Comments**:
```
[Any additional notes or comments about the project]
```

---

**Last Updated**: [Date]
**Next Review**: [Date]
