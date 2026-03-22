"""
AWS Deployment Script
Deploys CloudFormation stack, Lambda functions, and configures AWS services
"""

import json
import sys
import os
import subprocess
from pathlib import Path
from datetime import datetime
import boto3

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.logger import setup_logger
from src.utils import load_config

logger = setup_logger(__name__, log_file="infrastructure/deployment.log")


class AWSDeployer:
    """Deploy ML Pipeline Infrastructure to AWS"""
    
    def __init__(self, config_file: str = "config/aws_config.json"):
        """Initialize AWS deployer with configuration"""
        self.config = load_config(config_file)
        self.region = self.config.get('aws_region', 'us-east-1')
        self.account_id = self._get_account_id()
        self.student_id = os.environ.get('STUDENT_ID', 'student123')
        
        # Initialize AWS clients
        self.cf_client = boto3.client('cloudformation', region_name=self.region)
        self.s3_client = boto3.client('s3', region_name=self.region)
        self.lambda_client = boto3.client('lambda', region_name=self.region)
        self.apigateway_client = boto3.client('apigateway', region_name=self.region)
        self.stepfunctions_client = boto3.client('stepfunctions', region_name=self.region)
        self.events_client = boto3.client('events', region_name=self.region)
        self.iam_client = boto3.client('iam', region_name=self.region)
        
        logger.info(f"AWS Deployer initialized for region: {self.region}")
    
    def _get_account_id(self) -> str:
        """Get AWS account ID"""
        try:
            sts_client = boto3.client('sts')
            account_id = sts_client.get_caller_identity()['Account']
            logger.info(f"AWS Account ID: {account_id}")
            return account_id
        except Exception as e:
            logger.error(f"Failed to get AWS account ID: {str(e)}")
            return "ACCOUNT-ID"
    
    def create_s3_bucket(self) -> bool:
        """Create S3 bucket for ML pipeline"""
        logger.info("Creating S3 bucket...")
        
        try:
            bucket_name = f"ml-pipeline-{self.student_id}-dev"
            
            # Check if bucket exists
            try:
                self.s3_client.head_bucket(Bucket=bucket_name)
                logger.info(f"S3 bucket already exists: {bucket_name}")
                self.bucket_name = bucket_name
                return True
            except:
                pass
            
            # Create bucket
            if self.region == 'us-east-1':
                self.s3_client.create_bucket(Bucket=bucket_name)
            else:
                self.s3_client.create_bucket(
                    Bucket=bucket_name,
                    CreateBucketConfiguration={'LocationConstraint': self.region}
                )
            
            logger.info(f"✅ S3 bucket created: {bucket_name}")
            self.bucket_name = bucket_name
            
            # Create subdirectories (folders)
            folders = ['data/raw', 'data/processed', 'data/metadata', 'models', 'logs']
            for folder in folders:
                self.s3_client.put_object(
                    Bucket=bucket_name,
                    Key=f"{folder}/"
                )
                logger.info(f"   Created folder: {folder}/")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to create S3 bucket: {str(e)}")
            return False
    
    def deploy_cloudformation_stack(self) -> bool:
        """Deploy CloudFormation stack"""
        logger.info("Deploying CloudFormation stack...")
        
        try:
            stack_name = f"ml-pipeline-stack-{self.student_id}"
            template_file = Path(__file__).parent / 'cloudformation_template.yaml'
            
            # Read template
            with open(template_file, 'r') as f:
                template_body = f.read()
            
            # Check if stack exists
            try:
                self.cf_client.describe_stacks(StackName=stack_name)
                logger.info(f"Stack already exists: {stack_name}")
                return True
            except:
                pass
            
            # Create stack
            response = self.cf_client.create_stack(
                StackName=stack_name,
                TemplateBody=template_body,
                Parameters=[
                    {'ParameterKey': 'ProjectName', 'ParameterValue': 'ml-pipeline'},
                    {'ParameterKey': 'StudentID', 'ParameterValue': self.student_id},
                    {'ParameterKey': 'Environment', 'ParameterValue': 'dev'}
                ],
                Capabilities=['CAPABILITY_NAMED_IAM']
            )
            
            logger.info(f"✅ CloudFormation stack creation initiated: {response['StackId']}")
            
            # Wait for stack creation
            waiter = self.cf_client.get_waiter('stack_create_complete')
            waiter.wait(StackName=stack_name)
            
            logger.info(f"✅ CloudFormation stack created successfully")
            return True
        
        except Exception as e:
            logger.error(f"Failed to deploy CloudFormation stack: {str(e)}")
            return False
    
    def upload_lambda_functions(self) -> bool:
        """Upload Lambda function code to S3"""
        logger.info("Uploading Lambda functions...")
        
        try:
            lambda_files = [
                ('api/lambda_metrics.py', 'lambda/lambda_metrics.zip'),
                ('api/lambda_pipeline_status.py', 'lambda/lambda_pipeline_status.zip')
            ]
            
            for local_file, s3_key in lambda_files:
                local_path = Path(__file__).parent.parent / local_file
                
                if not local_path.exists():
                    logger.warning(f"Lambda file not found: {local_path}")
                    continue
                
                # Upload file
                self.s3_client.upload_file(
                    str(local_path),
                    self.bucket_name,
                    s3_key
                )
                logger.info(f"✅ Uploaded {local_file} to s3://{self.bucket_name}/{s3_key}")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to upload Lambda functions: {str(e)}")
            return False
    
    def create_lambda_functions(self) -> bool:
        """Create Lambda functions"""
        logger.info("Creating Lambda functions...")
        
        try:
            # Get IAM role (created by CloudFormation)
            role_name = f"ml-pipeline-lambda-role-{self.student_id}"
            try:
                role_response = self.iam_client.get_role(RoleName=role_name)
                lambda_role_arn = role_response['Role']['Arn']
            except:
                logger.warning(f"IAM role not found: {role_name}")
                return False
            
            # Define Lambda functions
            functions = [
                {
                    'name': f'ml-pipeline-metrics-{self.student_id}',
                    'handler': 'lambda_metrics.lambda_handler',
                    'code': 'api/lambda_metrics.py',
                    'description': 'Get model metrics from S3'
                },
                {
                    'name': f'ml-pipeline-status-{self.student_id}',
                    'handler': 'lambda_pipeline_status.lambda_handler',
                    'code': 'api/lambda_pipeline_status.py',
                    'description': 'Get pipeline execution status'
                }
            ]
            
            for func in functions:
                # Check if function exists
                try:
                    self.lambda_client.get_function(FunctionName=func['name'])
                    logger.info(f"Lambda function already exists: {func['name']}")
                    continue
                except:
                    pass
                
                # Read function code
                code_path = Path(__file__).parent.parent / func['code']
                with open(code_path, 'r') as f:
                    zip_content = f.read().encode('utf-8')
                
                # Create function
                response = self.lambda_client.create_function(
                    FunctionName=func['name'],
                    Runtime='python3.12',
                    Role=lambda_role_arn,
                    Handler=func['handler'],
                    Code={'ZipFile': zip_content},
                    Description=func['description'],
                    Timeout=60,
                    MemorySize=256,
                    Environment={
                        'Variables': {
                            'S3_BUCKET': self.bucket_name,
                            'METADATA_KEY': 'models/model_metadata.json',
                            'EVALUATION_KEY': 'data/metadata/evaluation_report.json'
                        }
                    }
                )
                
                logger.info(f"✅ Lambda function created: {func['name']}")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to create Lambda functions: {str(e)}")
            return False
    
    def create_api_gateway(self) -> bool:
        """Create API Gateway endpoints"""
        logger.info("Creating API Gateway...")
        
        try:
            # Check if API already exists
            apis = self.apigateway_client.get_rest_apis()
            api_name = f"ml-pipeline-api-{self.student_id}"
            
            api_id = None
            for api in apis['items']:
                if api['name'] == api_name:
                    api_id = api['id']
                    logger.info(f"API Gateway already exists: {api_id}")
                    break
            
            if not api_id:
                # Create API
                response = self.apigateway_client.create_rest_api(
                    name=api_name,
                    description='ML Pipeline API',
                    endpointConfiguration={'types': ['REGIONAL']}
                )
                api_id = response['id']
                logger.info(f"✅ API Gateway created: {api_id}")
            
            # Get root resource
            resources = self.apigateway_client.get_resources(restApiId=api_id)
            root_id = resources['items'][0]['id']
            
            # Create /api resource
            api_resource = self.apigateway_client.create_resource(
                restApiId=api_id,
                parentId=root_id,
                pathPart='api'
            )
            
            # Create /v1 resource
            v1_resource = self.apigateway_client.create_resource(
                restApiId=api_id,
                parentId=api_resource['id'],
                pathPart='v1'
            )
            
            # Create /models resource
            models_resource = self.apigateway_client.create_resource(
                restApiId=api_id,
                parentId=v1_resource['id'],
                pathPart='models'
            )
            
            # Create /metrics resource
            metrics_resource = self.apigateway_client.create_resource(
                restApiId=api_id,
                parentId=models_resource['id'],
                pathPart='metrics'
            )
            
            logger.info(f"✅ API Gateway resources created")
            
            return True
        
        except Exception as e:
            logger.error(f"Failed to create API Gateway: {str(e)}")
            return False
    
    def deploy_step_functions(self) -> bool:
        """Deploy Step Functions state machine"""
        logger.info("Deploying Step Functions state machine...")
        
        try:
            state_machine_name = f"ml-data-pipeline-{self.student_id}"
            
            # Read state machine definition
            definition_file = Path(__file__).parent / 'step_functions_definition.json'
            with open(definition_file, 'r') as f:
                definition = json.load(f)
            
            # Get IAM role (created by CloudFormation)
            role_name = f"ml-pipeline-stepfunctions-role-{self.student_id}"
            try:
                role_response = self.iam_client.get_role(RoleName=role_name)
                role_arn = role_response['Role']['Arn']
            except:
                logger.warning(f"IAM role not found: {role_name}")
                return False
            
            # Check if state machine exists
            try:
                machines = self.stepfunctions_client.list_state_machines()['stateMachines']
                for machine in machines:
                    if machine['name'] == state_machine_name:
                        logger.info(f"State machine already exists: {state_machine_name}")
                        return True
            except:
                pass
            
            # Create state machine
            response = self.stepfunctions_client.create_state_machine(
                name=state_machine_name,
                definition=json.dumps(definition),
                roleArn=role_arn
            )
            
            logger.info(f"✅ Step Functions state machine created: {response['stateMachineArn']}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to deploy Step Functions: {str(e)}")
            return False
    
    def configure_eventbridge_scheduler(self) -> bool:
        """Configure EventBridge scheduler for 3-minute intervals"""
        logger.info("Configuring EventBridge scheduler...")
        
        try:
            rule_name = f"ml-pipeline-schedule-{self.student_id}"
            
            # Check if rule exists
            try:
                self.events_client.describe_rule(Name=rule_name)
                logger.info(f"EventBridge rule already exists: {rule_name}")
                return True
            except:
                pass
            
            # Get state machine ARN
            state_machine_name = f"ml-data-pipeline-{self.student_id}"
            machines = self.stepfunctions_client.list_state_machines()['stateMachines']
            
            state_machine_arn = None
            for machine in machines:
                if machine['name'] == state_machine_name:
                    state_machine_arn = machine['stateMachineArn']
                    break
            
            if not state_machine_arn:
                logger.error(f"State machine not found: {state_machine_name}")
                return False
            
            # Get/create IAM role
            role_name = f"eventbridge-stepfunctions-role-{self.student_id}"
            try:
                role_response = self.iam_client.get_role(RoleName=role_name)
                role_arn = role_response['Role']['Arn']
            except:
                logger.warning(f"Creating IAM role: {role_name}")
                trust_policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Principal": {
                                "Service": "events.amazonaws.com"
                            },
                            "Action": "sts:AssumeRole"
                        }
                    ]
                }
                
                role_response = self.iam_client.create_role(
                    RoleName=role_name,
                    AssumeRolePolicyDocument=json.dumps(trust_policy),
                    Description='Role for EventBridge to invoke Step Functions'
                )
                role_arn = role_response['Role']['Arn']
                
                # Attach policy
                policy = {
                    "Version": "2012-10-17",
                    "Statement": [
                        {
                            "Effect": "Allow",
                            "Action": "states:StartExecution",
                            "Resource": state_machine_arn
                        }
                    ]
                }
                
                self.iam_client.put_role_policy(
                    RoleName=role_name,
                    PolicyName='StepFunctionsInvoke',
                    PolicyDocument=json.dumps(policy)
                )
            
            # Create EventBridge rule
            self.events_client.put_rule(
                Name=rule_name,
                ScheduleExpression='rate(3 minutes)',
                State='ENABLED',
                Description='Trigger ML pipeline every 3 minutes'
            )
            
            # Add target
            self.events_client.put_targets(
                Rule=rule_name,
                Targets=[
                    {
                        'Arn': state_machine_arn,
                        'RoleArn': role_arn,
                        'Id': '1'
                    }
                ]
            )
            
            logger.info(f"✅ EventBridge scheduler configured: {rule_name}")
            return True
        
        except Exception as e:
            logger.error(f"Failed to configure EventBridge scheduler: {str(e)}")
            return False
    
    def deploy_all(self) -> bool:
        """Deploy all AWS infrastructure"""
        logger.info("Starting AWS deployment...")
        
        steps = [
            ("S3 Bucket", self.create_s3_bucket),
            ("CloudFormation Stack", self.deploy_cloudformation_stack),
            ("Lambda Functions", self.create_lambda_functions),
            ("API Gateway", self.create_api_gateway),
            ("Step Functions", self.deploy_step_functions),
            ("EventBridge Scheduler", self.configure_eventbridge_scheduler)
        ]
        
        results = {}
        for step_name, step_func in steps:
            logger.info(f"\n{'='*50}")
            logger.info(f"Step: {step_name}")
            logger.info('='*50)
            
            try:
                success = step_func()
                results[step_name] = success
            except Exception as e:
                logger.error(f"Error in {step_name}: {str(e)}")
                results[step_name] = False
        
        # Summary
        logger.info(f"\n{'='*50}")
        logger.info("DEPLOYMENT SUMMARY")
        logger.info('='*50)
        
        all_success = True
        for step_name, success in results.items():
            status = "✅ SUCCESS" if success else "❌ FAILED"
            logger.info(f"{step_name}: {status}")
            if not success:
                all_success = False
        
        if all_success:
            logger.info("\n✅ All deployment steps completed successfully!")
        else:
            logger.warning("\n⚠️ Some deployment steps failed. Review logs above.")
        
        return all_success


def main():
    """Main entry point"""
    try:
        deployer = AWSDeployer()
        success = deployer.deploy_all()
        
        sys.exit(0 if success else 1)
    
    except Exception as e:
        logger.error(f"Deployment failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
