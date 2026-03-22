"""
API Testing Script
Test the deployed Lambda APIs locally and on AWS
"""

import json
import requests
import sys
from pathlib import Path
from datetime import datetime


class APITester:
    """Test ML Pipeline APIs"""
    
    def __init__(self, base_url="http://localhost:3000"):
        self.base_url = base_url
        self.results = []
    
    def test_get_metrics(self, model_name=None):
        """Test GET /api/v1/models/metrics endpoint"""
        print("\n" + "=" * 70)
        print("TEST: Get Model Metrics")
        print("=" * 70)
        
        url = f"{self.base_url}/api/v1/models/metrics"
        params = {}
        if model_name:
            params['model_name'] = model_name
        
        try:
            response = requests.get(url, params=params, timeout=5)
            
            print(f"URL: {url}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Response:\n{json.dumps(data, indent=2)}")
                
                # Validate response structure
                assert 'timestamp' in data, "Missing timestamp"
                assert 'best_model' in data, "Missing best_model"
                assert 'metrics' in data, "Missing metrics"
                assert 'status' in data, "Missing status"
                
                assert all(m in data['metrics'] for m in ['accuracy', 'precision', 'recall', 'f1_score']), \
                    "Missing required metrics"
                
                self.results.append({
                    "test": "get_metrics",
                    "status": "PASSED",
                    "response_code": response.status_code
                })
                
                print("✅ Test PASSED")
                return True
            else:
                print(f"❌ Test FAILED - Status: {response.status_code}")
                print(f"Response: {response.text}")
                self.results.append({
                    "test": "get_metrics",
                    "status": "FAILED",
                    "response_code": response.status_code,
                    "error": response.text
                })
                return False
        
        except Exception as e:
            print(f"❌ Test FAILED - Exception: {str(e)}")
            self.results.append({
                "test": "get_metrics",
                "status": "FAILED",
                "error": str(e)
            })
            return False
    
    def test_get_pipeline_status(self, limit=5):
        """Test GET /api/v1/pipeline/status endpoint"""
        print("\n" + "=" * 70)
        print("TEST: Get Pipeline Status")
        print("=" * 70)
        
        url = f"{self.base_url}/api/v1/pipeline/status"
        params = {'limit': limit}
        
        try:
            response = requests.get(url, params=params, timeout=5)
            
            print(f"URL: {url}")
            print(f"Status Code: {response.status_code}")
            
            if response.status_code == 200:
                data = response.json()
                print(f"Response:\n{json.dumps(data, indent=2)}")
                
                # Validate response structure
                assert 'timestamp' in data, "Missing timestamp"
                assert 'pipeline_status' in data, "Missing pipeline_status"
                assert 'last_5_runs' in data, "Missing last_5_runs"
                assert 'data_statistics' in data, "Missing data_statistics"
                assert 'status' in data, "Missing status"
                
                self.results.append({
                    "test": "get_pipeline_status",
                    "status": "PASSED",
                    "response_code": response.status_code,
                    "runs_count": len(data.get('last_5_runs', []))
                })
                
                print("✅ Test PASSED")
                return True
            else:
                print(f"❌ Test FAILED - Status: {response.status_code}")
                print(f"Response: {response.text}")
                self.results.append({
                    "test": "get_pipeline_status",
                    "status": "FAILED",
                    "response_code": response.status_code,
                    "error": response.text
                })
                return False
        
        except Exception as e:
            print(f"❌ Test FAILED - Exception: {str(e)}")
            self.results.append({
                "test": "get_pipeline_status",
                "status": "FAILED",
                "error": str(e)
            })
            return False
    
    def test_local_json(self):
        """Test using local JSON files (for offline testing)"""
        print("\n" + "=" * 70)
        print("TEST: Local JSON Validation")
        print("=" * 70)
        
        try:
            # Check evaluation report
            eval_path = Path("data/metadata/evaluation_report.json")
            if eval_path.exists():
                with open(eval_path) as f:
                    eval_data = json.load(f)
                
                print(f"✅ Evaluation Report: {len(eval_data.get('evaluation_results', {}))} models")
                
                best_model = eval_data.get('best_model')
                if best_model:
                    metrics = eval_data['evaluation_results'][best_model].get('metrics', {})
                    print(f"   Best Model: {best_model}")
                    print(f"   Accuracy: {metrics.get('accuracy', 0):.4f}")
                    print(f"   F1-Score: {metrics.get('f1_score', 0):.4f}")
            
            # Check pipeline metadata
            metadata_path = Path("data/metadata/preprocessing_metadata.json")
            if metadata_path.exists():
                with open(metadata_path) as f:
                    metadata = json.load(f)
                
                ingestion = metadata.get('ingestion', {})
                print(f"\n✅ Data Pipeline: {ingestion.get('rows', 0)} rows ingested")
            
            self.results.append({
                "test": "local_json",
                "status": "PASSED"
            })
            
            return True
        
        except Exception as e:
            print(f"❌ Test FAILED: {str(e)}")
            self.results.append({
                "test": "local_json",
                "status": "FAILED",
                "error": str(e)
            })
            return False
    
    def print_summary(self):
        """Print test summary"""
        print("\n" + "=" * 70)
        print("TEST SUMMARY")
        print("=" * 70)
        
        passed = sum(1 for r in self.results if r['status'] == 'PASSED')
        failed = sum(1 for r in self.results if r['status'] == 'FAILED')
        
        for result in self.results:
            status_icon = "✅" if result['status'] == 'PASSED' else "❌"
            print(f"{status_icon} {result['test']:30} [{result['status']}]")
        
        print("\n" + "-" * 70)
        print(f"Total: {len(self.results)} | Passed: {passed} | Failed: {failed}")
        print("=" * 70)
        
        return failed == 0


def main():
    """Main test execution"""
    print("ML Pipeline API Test Suite")
    print("=" * 70)
    
    # Check if AWS endpoint is available
    base_url = "https://your-api-gateway-url.execute-api.us-east-1.amazonaws.com/prod"
    use_local = input("Test local JSON files? (y/n, default: y): ").lower() != 'n'
    
    tester = APITester(base_url if not use_local else "http://localhost")
    
    if use_local:
        # Test with local files
        tester.test_local_json()
    else:
        # Test with AWS endpoints (requires deployed API)
        tester.test_get_metrics()
        tester.test_get_pipeline_status()
    
    # Print summary
    all_passed = tester.print_summary()
    
    return 0 if all_passed else 1


if __name__ == "__main__":
    exit_code = main()
    sys.exit(exit_code)
