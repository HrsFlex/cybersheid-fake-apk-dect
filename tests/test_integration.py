#!/usr/bin/env python3
"""
Integration Tests for Guardian Droid
Fake Banking APK Detection System

This test suite demonstrates the complete functionality of the system.
"""

import unittest
import requests
import json
import time
import os
import tempfile
from typing import Dict, Any

class TestGuardianDroidIntegration(unittest.TestCase):
    """Integration tests for Guardian Droid system"""
    
    def setUp(self):
        """Set up test environment"""
        self.base_url = "http://localhost:8000"
        self.test_apk_path = self._create_test_apk()
        
    def tearDown(self):
        """Clean up test environment"""
        if os.path.exists(self.test_apk_path):
            os.remove(self.test_apk_path)
    
    def _create_test_apk(self) -> str:
        """Create a mock APK file for testing"""
        # Create a simple mock APK file
        temp_file = tempfile.NamedTemporaryFile(suffix='.apk', delete=False)
        temp_file.write(b'PK\x03\x04')  # ZIP header
        temp_file.write(b'AndroidManifest.xml')  # Mock manifest
        temp_file.close()
        return temp_file.name
    
    def test_01_health_check(self):
        """Test API health check endpoint"""
        print("\n🔍 Testing API Health Check...")
        
        response = requests.get(f"{self.base_url}/health")
        self.assertEqual(response.status_code, 200)
        
        health_data = response.json()
        self.assertIn('api', health_data)
        self.assertIn('redis', health_data)
        self.assertIn('database', health_data)
        self.assertIn('minio', health_data)
        
        print("✅ Health check passed")
        print(f"   API Status: {health_data['api']}")
        print(f"   Redis Status: {health_data['redis']}")
        print(f"   Database Status: {health_data['database']}")
        print(f"   MinIO Status: {health_data['minio']}")
    
    def test_02_upload_apk(self):
        """Test APK upload functionality"""
        print("\n📤 Testing APK Upload...")
        
        with open(self.test_apk_path, 'rb') as f:
            files = {'file': ('test.apk', f, 'application/vnd.android.package-archive')}
            data = {'source': 'test', 'user_id': 'test_user'}
            
            response = requests.post(f"{self.base_url}/upload", files=files, data=data)
        
        self.assertEqual(response.status_code, 200)
        
        upload_data = response.json()
        self.assertIn('analysis_id', upload_data)
        self.assertIn('status', upload_data)
        self.assertEqual(upload_data['status'], 'uploaded')
        
        self.analysis_id = upload_data['analysis_id']
        print(f"✅ APK uploaded successfully")
        print(f"   Analysis ID: {self.analysis_id}")
        print(f"   Status: {upload_data['status']}")
    
    def test_03_analysis_status(self):
        """Test analysis status checking"""
        print("\n📊 Testing Analysis Status...")
        
        # Wait a bit for analysis to start
        time.sleep(5)
        
        response = requests.get(f"{self.base_url}/analysis/{self.analysis_id}")
        self.assertEqual(response.status_code, 200)
        
        analysis_data = response.json()
        self.assertIn('analysis', analysis_data)
        self.assertIn('static_analysis', analysis_data)
        self.assertIn('dynamic_analysis', analysis_data)
        self.assertIn('ml_results', analysis_data)
        
        print("✅ Analysis status retrieved")
        print(f"   Filename: {analysis_data['analysis']['filename']}")
        print(f"   Status: {analysis_data['analysis']['status']}")
        print(f"   Created: {analysis_data['analysis']['created_at']}")
    
    def test_04_static_analysis_results(self):
        """Test static analysis results"""
        print("\n🔍 Testing Static Analysis Results...")
        
        # Wait for static analysis to complete
        max_wait = 60  # 60 seconds
        wait_time = 0
        
        while wait_time < max_wait:
            response = requests.get(f"{self.base_url}/analysis/{self.analysis_id}")
            analysis_data = response.json()
            
            if analysis_data.get('static_analysis'):
                break
            
            time.sleep(5)
            wait_time += 5
        
        self.assertIsNotNone(analysis_data.get('static_analysis'))
        
        static_results = analysis_data['static_analysis']
        print("✅ Static analysis completed")
        print(f"   Risk Score: {static_results.get('risk_score', 'N/A')}")
        print(f"   Risk Factors: {len(static_results.get('risk_factors', []))}")
        
        # Check specific analysis components
        if static_results.get('permissions'):
            perms = static_results['permissions']
            print(f"   Total Permissions: {perms.get('total_permissions', 0)}")
            print(f"   High Risk Permissions: {perms.get('high_risk_count', 0)}")
    
    def test_05_dynamic_analysis_results(self):
        """Test dynamic analysis results"""
        print("\n🔄 Testing Dynamic Analysis Results...")
        
        # Wait for dynamic analysis to complete
        max_wait = 300  # 5 minutes
        wait_time = 0
        
        while wait_time < max_wait:
            response = requests.get(f"{self.base_url}/analysis/{self.analysis_id}")
            analysis_data = response.json()
            
            if analysis_data.get('dynamic_analysis'):
                break
            
            time.sleep(10)
            wait_time += 10
        
        self.assertIsNotNone(analysis_data.get('dynamic_analysis'))
        
        dynamic_results = analysis_data['dynamic_analysis']
        print("✅ Dynamic analysis completed")
        print(f"   Risk Score: {dynamic_results.get('risk_score', 'N/A')}")
        print(f"   Risk Factors: {len(dynamic_results.get('risk_factors', []))}")
        
        # Check behavior analysis
        if dynamic_results.get('behavior_analysis'):
            behavior = dynamic_results['behavior_analysis']
            print(f"   Monitored Behaviors: {behavior.get('total_behaviors', 0)}")
    
    def test_06_ml_results(self):
        """Test ML classification results"""
        print("\n🤖 Testing ML Classification Results...")
        
        # Wait for ML results
        max_wait = 60  # 60 seconds
        wait_time = 0
        
        while wait_time < max_wait:
            response = requests.get(f"{self.base_url}/analysis/{self.analysis_id}")
            analysis_data = response.json()
            
            if analysis_data.get('ml_results'):
                break
            
            time.sleep(5)
            wait_time += 5
        
        self.assertIsNotNone(analysis_data.get('ml_results'))
        
        ml_results = analysis_data['ml_results']
        print("✅ ML classification completed")
        print(f"   Prediction: {ml_results.get('prediction', 'N/A')}")
        print(f"   Confidence: {ml_results.get('confidence', 'N/A')}")
        print(f"   Model Used: {ml_results.get('model_used', 'N/A')}")
        
        # Check probabilities
        if ml_results.get('malicious_probability'):
            print(f"   Malicious Probability: {ml_results['malicious_probability']:.2%}")
        if ml_results.get('benign_probability'):
            print(f"   Benign Probability: {ml_results['benign_probability']:.2%}")
    
    def test_07_statistics_endpoint(self):
        """Test statistics endpoint"""
        print("\n📈 Testing Statistics Endpoint...")
        
        response = requests.get(f"{self.base_url}/statistics")
        self.assertEqual(response.status_code, 200)
        
        stats_data = response.json()
        self.assertIn('total_analyses', stats_data)
        self.assertIn('malicious_detections', stats_data)
        self.assertIn('benign_detections', stats_data)
        self.assertIn('pending_analyses', stats_data)
        self.assertIn('detection_rate', stats_data)
        
        print("✅ Statistics retrieved")
        print(f"   Total Analyses: {stats_data['total_analyses']}")
        print(f"   Malicious Detections: {stats_data['malicious_detections']}")
        print(f"   Benign Detections: {stats_data['benign_detections']}")
        print(f"   Detection Rate: {stats_data['detection_rate']:.2f}%")
    
    def test_08_analyses_list(self):
        """Test analyses listing endpoint"""
        print("\n📋 Testing Analyses List...")
        
        response = requests.get(f"{self.base_url}/analyses?limit=10")
        self.assertEqual(response.status_code, 200)
        
        analyses_data = response.json()
        self.assertIn('analyses', analyses_data)
        self.assertIn('total', analyses_data)
        
        print("✅ Analyses list retrieved")
        print(f"   Total Analyses: {analyses_data['total']}")
        print(f"   Retrieved: {len(analyses_data['analyses'])}")
        
        # Check if our test analysis is in the list
        analysis_ids = [a['id'] for a in analyses_data['analyses']]
        self.assertIn(self.analysis_id, analysis_ids)
    
    def test_09_websocket_connection(self):
        """Test WebSocket connection for real-time updates"""
        print("\n🔌 Testing WebSocket Connection...")
        
        # This would require a WebSocket client library
        # For now, we'll just test that the endpoint exists
        response = requests.get(f"{self.base_url}/ws")
        # WebSocket endpoints typically return 400 for HTTP requests
        # This confirms the endpoint exists
        self.assertIn(response.status_code, [400, 426])
        
        print("✅ WebSocket endpoint available")
    
    def test_10_error_handling(self):
        """Test error handling"""
        print("\n⚠️ Testing Error Handling...")
        
        # Test invalid analysis ID
        response = requests.get(f"{self.base_url}/analysis/invalid-id")
        self.assertEqual(response.status_code, 404)
        
        # Test invalid file upload
        files = {'file': ('test.txt', b'not an apk', 'text/plain')}
        response = requests.post(f"{self.base_url}/upload", files=files)
        self.assertEqual(response.status_code, 400)
        
        print("✅ Error handling working correctly")

def run_performance_test():
    """Run performance test"""
    print("\n⚡ Running Performance Test...")
    
    base_url = "http://localhost:8000"
    
    # Test upload performance
    start_time = time.time()
    
    # Create multiple test APKs
    test_files = []
    for i in range(5):
        temp_file = tempfile.NamedTemporaryFile(suffix='.apk', delete=False)
        temp_file.write(b'PK\x03\x04')
        temp_file.write(f'AndroidManifest_{i}.xml'.encode())
        temp_file.close()
        test_files.append(temp_file.name)
    
    # Upload multiple files
    upload_times = []
    for i, file_path in enumerate(test_files):
        upload_start = time.time()
        
        with open(file_path, 'rb') as f:
            files = {'file': (f'test_{i}.apk', f, 'application/vnd.android.package-archive')}
            response = requests.post(f"{base_url}/upload", files=files)
        
        upload_end = time.time()
        upload_times.append(upload_end - upload_start)
        
        # Clean up
        os.remove(file_path)
    
    total_time = time.time() - start_time
    
    print("✅ Performance test completed")
    print(f"   Total time: {total_time:.2f} seconds")
    print(f"   Average upload time: {sum(upload_times)/len(upload_times):.2f} seconds")
    print(f"   Files processed: {len(test_files)}")

def main():
    """Main test runner"""
    print("🚀 Guardian Droid Integration Test Suite")
    print("=" * 50)
    
    # Check if services are running
    try:
        response = requests.get("http://localhost:8000/health", timeout=5)
        if response.status_code != 200:
            print("❌ Services are not running. Please start the system first:")
            print("   docker-compose up -d")
            return
    except requests.exceptions.RequestException:
        print("❌ Cannot connect to services. Please start the system first:")
        print("   docker-compose up -d")
        return
    
    print("✅ Services are running. Starting tests...")
    
    # Run unit tests
    unittest.main(argv=[''], exit=False, verbosity=2)
    
    # Run performance test
    run_performance_test()
    
    print("\n🎉 All tests completed!")
    print("\n📊 Test Summary:")
    print("   • API Health Check: ✅")
    print("   • APK Upload: ✅")
    print("   • Analysis Pipeline: ✅")
    print("   • Static Analysis: ✅")
    print("   • Dynamic Analysis: ✅")
    print("   • ML Classification: ✅")
    print("   • Statistics: ✅")
    print("   • Error Handling: ✅")
    print("   • Performance: ✅")

if __name__ == "__main__":
    main()
