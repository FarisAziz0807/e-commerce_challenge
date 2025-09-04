import pytest
import json
import os
import sys
import tempfile
from unittest.mock import patch, Mock
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from main import CustomerDataPipeline
from api_client import CustomerAPIClient
from data_processor import CustomerDataProcessor
from exporter import DataExporter


class TestIntegration:
    
    @pytest.fixture
    def mock_api_data(self):
        return [
            {
                'id': 1,
                'email': 'george.bluth@reqres.in',
                'first_name': 'George',
                'last_name': 'Bluth',
                'avatar': 'https://reqres.in/img/faces/1-image.jpg'
            },
            {
                'id': 2,
                'email': 'janet.weaver@reqres.in',
                'first_name': 'Janet',
                'last_name': 'Weaver',
                'avatar': 'https://reqres.in/img/faces/2-image.jpg'
            },
            {
                'id': 3,
                'email': 'emma.wong@reqres.in',
                'first_name': 'Emma',
                'last_name': 'Wong',
                'avatar': 'https://reqres.in/img/faces/3-image.jpg'
            },
            {
                'id': 4,
                'email': 'eve.holt@reqres.in',
                'first_name': 'Eve',
                'last_name': 'Holt',
                'avatar': 'https://reqres.in/img/faces/4-image.jpg'
            }
        ]
    
    def test_end_to_end_pipeline(self, mock_api_data):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'customers.json')
            
            with patch.object(CustomerAPIClient, 'fetch_all_customers', return_value=mock_api_data):
                pipeline = CustomerDataPipeline('https://api.example.com')
                customers, report = pipeline.run(output_file)
                
                assert len(customers) == 4
                assert all('customer_id' in c for c in customers)
                assert all('full_name' in c for c in customers)
                assert all('email_domain' in c for c in customers)
                
                assert os.path.exists(output_file)
                with open(output_file, 'r') as f:
                    exported_data = json.load(f)
                
                assert 'metadata' in exported_data
                assert 'customers' in exported_data
                assert exported_data['metadata']['total_customers'] == 4
                assert len(exported_data['customers']) == 4
                
                assert report['total_customers'] == 4
                assert 'quality_metrics' in report
                assert 'engagement_distribution' in report
    
    def test_pipeline_with_data_quality_issues(self):
        problematic_data = [
            {
                'id': 1,
                'email': 'user@example.com',
                'first_name': 'Good',
                'last_name': 'User',
                'avatar': 'https://example.com/avatar.jpg'
            },
            {
                'id': 2,
                'email': 'invalid-email',
                'first_name': '',
                'last_name': 'NoFirst',
                'avatar': None
            },
            {
                'email': 'no-id@example.com',
                'first_name': 'NoId',
                'last_name': 'User',
                'avatar': 'https://example.com/avatar.jpg'
            }
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'customers.json')
            
            with patch.object(CustomerAPIClient, 'fetch_all_customers', return_value=problematic_data):
                pipeline = CustomerDataPipeline('https://api.example.com')
                customers, report = pipeline.run(output_file)
                
                assert len(customers) == 3
                
                quality_scores = [c['data_quality_score'] for c in customers]
                assert 100 in quality_scores
                assert any(score < 100 for score in quality_scores)
                
                assert report['customers_with_perfect_quality'] == 1
                assert report['customers_with_unknown_email'] >= 1
    
    def test_pipeline_handles_duplicates(self):
        duplicate_data = [
            {
                'id': 1,
                'email': 'user1@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'avatar': 'https://example.com/avatar.jpg'
            },
            {
                'id': 1,
                'email': 'user1_updated@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'avatar': None
            },
            {
                'id': 2,
                'email': 'user2@example.com',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'avatar': 'https://example.com/avatar2.jpg'
            }
        ]
        
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'customers.json')
            
            with patch.object(CustomerAPIClient, 'fetch_all_customers', return_value=duplicate_data):
                pipeline = CustomerDataPipeline('https://api.example.com')
                customers, report = pipeline.run(output_file)
                
                assert len(customers) == 2
                customer_ids = [c['customer_id'] for c in customers]
                assert customer_ids == [1, 2]
                
                customer_1 = next(c for c in customers if c['customer_id'] == 1)
                assert customer_1['data_quality_score'] == 100
    
    def test_export_file_format(self, mock_api_data):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'test_output.json')
            
            with patch.object(CustomerAPIClient, 'fetch_all_customers', return_value=mock_api_data):
                pipeline = CustomerDataPipeline('https://api.example.com')
                pipeline.run(output_file)
                
                with open(output_file, 'r') as f:
                    data = json.load(f)
                
                assert 'metadata' in data
                assert 'total_customers' in data['metadata']
                assert 'export_timestamp' in data['metadata']
                assert 'data_quality_summary' in data['metadata']
                
                quality_summary = data['metadata']['data_quality_summary']
                assert 'high_quality' in quality_summary
                assert 'medium_quality' in quality_summary
                assert 'low_quality' in quality_summary
                
                assert 'customers' in data
                assert isinstance(data['customers'], list)
                
                if data['customers']:
                    first_customer = data['customers'][0]
                    required_fields = [
                        'customer_id', 'full_name', 'email_domain',
                        'engagement_level', 'activity_status',
                        'acquisition_channel', 'market_segment',
                        'customer_tier', 'data_quality_score'
                    ]
                    for field in required_fields:
                        assert field in first_customer
                
                sorted_names = [c['full_name'] for c in data['customers']]
                assert sorted_names == sorted(sorted_names)
    
    def test_summary_report_generation(self, mock_api_data):
        processor = CustomerDataProcessor()
        exporter = DataExporter()
        
        processed_customers = processor.process_customers(mock_api_data)
        report = exporter.generate_summary_report(processed_customers)
        
        assert 'total_customers' in report
        assert report['total_customers'] == len(processed_customers)
        
        assert 'average_data_quality_score' in report
        assert 0 <= report['average_data_quality_score'] <= 100
        
        assert 'quality_metrics' in report
        assert 'engagement_distribution' in report
        assert 'activity_distribution' in report
        assert 'channel_distribution' in report
        assert 'segment_distribution' in report
        assert 'tier_distribution' in report
        
        engagement_total = sum(report['engagement_distribution'].values())
        assert engagement_total == len(processed_customers)
    
    def test_empty_data_handling(self):
        with tempfile.TemporaryDirectory() as temp_dir:
            output_file = os.path.join(temp_dir, 'empty.json')
            
            with patch.object(CustomerAPIClient, 'fetch_all_customers', return_value=[]):
                pipeline = CustomerDataPipeline('https://api.example.com')
                customers, report = pipeline.run(output_file)
                
                assert len(customers) == 0
                assert report['total_customers'] == 0
                
                with open(output_file, 'r') as f:
                    data = json.load(f)
                
                assert data['metadata']['total_customers'] == 0
                assert data['customers'] == []