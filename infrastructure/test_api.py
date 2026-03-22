"""
Test API Endpoints
Local testing of API responses before and after AWS deployment
"""

import json
import sys
import os
from pathlib import Path
from datetime import datetime
import time

# Add src to path
sys.path.insert(0, str(Path(__file__).parent.parent))

from src.logger import setup_logger
from src.utils import load_config

logger = setup_logger(__name__, log_file="infrastructure/api_tests.log")


class APITester:
    """Test API endpoints"""
    
    def __init__(self):
        """Initialize API tester"""
        self.base_url = os.environ.get('API_BASE_URL', 'http://localhost:8000')
        self.region = os.environ.get('AWS_REGION', 'us-east-1')
        self.test_results = {}
        logger.info(f"API Tester initialized for {self.base_url}")
    
    def test_local_metrics_endpoint(self) -> bool:
        """Test local metrics endpoint"""
        logger.info("\n" + "="*50)
        logger.info("TEST: Local Metrics Endpoint")
        logger.info("="*50)
        
        try:
            # Simulate lambda_metrics.py logic
            eval_file = Path(__file__).parent.parent / "data/metadata/evaluation_report.json"
            
            if not eval_file.exists():
                logger.error(f"Evaluation report not found: {eval_file}")
                return False
            
            with open(eval_file, 'r') as f:
                evaluation_data = json.load(f)
            
            # Get best model
            best_model = "logistic_regression"
            if best_model in evaluation_data.get('evaluation_results', {}):
                model_result = evaluation_data['evaluation_results'][best_model]
                metrics = model_result.get('metrics', {})
                
                response = {
                    "statusCode": 200,
                    "body": json.dumps({
                        "model": best_model,
                        "accuracy": metrics.get('accuracy', 0),
                        "precision": metrics.get('precision', 0),
                        "recall": metrics.get('recall', 0),
                        "f1_score": metrics.get('f1_score', 0),
                        "timestamp": datetime.utcnow().isoformat() + "Z"
                    })
                }
                
                logger.info(f"✅ Response: {json.dumps(response, indent=2)}")
                self.test_results['local_metrics'] = True
                return True
        
        except Exception as e:
            logger.error(f"❌ Failed: {str(e)}")
            self.test_results['local_metrics'] = False
            return False
    
    def test_local_status_endpoint(self) -> bool:
        """Test local pipeline status endpoint"""
        logger.info("\n" + "="*50)
        logger.info("TEST: Local Pipeline Status Endpoint")
        logger.info("="*50)
        
        try:
            # Get latest execution log
            log_files = sorted(Path("data/metadata").glob("execution_log_*.json"), reverse=True)
            
            if not log_files:
                logger.warning("No execution logs found yet")
                response = {
                    "statusCode": 200,
                    "body": json.dumps({
                        "status": "no_execution",
                        "message": "Pipeline has not been executed yet"
                    })
                }
            else:
                with open(log_files[0], 'r') as f:
                    exec_log = json.load(f)
                
                response = {
                    "statusCode": 200,
                    "body": json.dumps({
                        "pipeline_status": exec_log.get('overall_status', 'unknown'),
                        "last_execution": exec_log.get('end_time', 'unknown'),
                        "stages": exec_log.get('stages', {}),
                        "execution_id": exec_log.get('execution_id', 'unknown')
                    })
                }
            
            logger.info(f"✅ Response: {json.dumps(response, indent=2)}")
            self.test_results['local_status'] = True
            return True
        
        except Exception as e:
            logger.error(f"❌ Failed: {str(e)}")
            self.test_results['local_status'] = False
            return False
    
    def test_data_in_s3(self) -> bool:
        """Test accessing data files from S3"""
        logger.info("\n" + "="*50)
        logger.info("TEST: Check S3 Data Files")
        logger.info("="*50)
        
        try:
            import boto3
            s3_client = boto3.client('s3', region_name=self.region)
            
            # This will fail if credentials are not configured, which is expected
            logger.info("Testing S3 access (requires AWS credentials)")
            
            bucket_name = os.environ.get('S3_BUCKET', 'ml-pipeline-dev')
            
            try:
                response = s3_client.list_objects_v2(Bucket=bucket_name, MaxKeys=10)
                logger.info(f"✅ S3 bucket accessible: {bucket_name}")
                logger.info(f"   Objects: {len(response.get('Contents', []))}")
                self.test_results['s3_access'] = True
                return True
            except:
                logger.warning("S3 bucket not accessible (expected if AWS credentials not configured)")
                self.test_results['s3_access'] = False
                return False
        
        except Exception as e:
            logger.error(f"❌ Failed: {str(e)}")
            self.test_results['s3_access'] = False
            return False
    
    def run_all_tests(self) -> bool:
        """Run all API tests"""
        logger.info("\n" + "="*60)
        logger.info("STARTING API TESTS")
        logger.info("="*60)
        
        tests = [
            ("Local Metrics Endpoint", self.test_local_metrics_endpoint),
            ("Local Status Endpoint", self.test_local_status_endpoint),
            ("S3 Data Access", self.test_data_in_s3)
        ]
        
        for test_name, test_func in tests:
            try:
                time.sleep(0.5)
                test_func()
            except Exception as e:
                logger.error(f"Error running {test_name}: {str(e)}")
                self.test_results[test_name] = False
        
        # Summary
        logger.info("\n" + "="*60)
        logger.info("TEST SUMMARY")
        logger.info("="*60)
        
        passed = sum(1 for v in self.test_results.values() if v)
        total = len(self.test_results)
        
        for test_name, result in self.test_results.items():
            status = "✅ PASS" if result else "❌ FAIL"
            logger.info(f"{test_name}: {status}")
        
        logger.info(f"\nTotal: {passed}/{total} tests passed")
        
        all_passed = all(self.test_results.values())
        return all_passed


def main():
    """Main entry point"""
    try:
        tester = APITester()
        success = tester.run_all_tests()
        
        sys.exit(0 if success else 1)
    
    except Exception as e:
        logger.error(f"Test execution failed: {str(e)}")
        sys.exit(1)


if __name__ == "__main__":
    main()
