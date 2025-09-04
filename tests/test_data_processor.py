import pytest
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from data_processor import CustomerDataProcessor


class TestCustomerDataProcessor:
    
    @pytest.fixture
    def processor(self):
        return CustomerDataProcessor()
    
    @pytest.fixture
    def sample_raw_customers(self):
        return [
            {
                'id': 1,
                'email': 'john.doe@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'avatar': 'https://example.com/avatar1.jpg'
            },
            {
                'id': 2,
                'email': 'jane.smith@test.org',
                'first_name': 'Jane',
                'last_name': 'Smith',
                'avatar': 'https://example.com/avatar2.jpg'
            },
            {
                'id': 3,
                'email': 'invalid-email',
                'first_name': 'Bob',
                'last_name': '',
                'avatar': None
            }
        ]
    
    def test_basic_transformation(self, processor):
        raw_customer = {
            'id': 1,
            'email': 'user@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        processed = processor._transform_customer(raw_customer)
        
        assert processed['customer_id'] == 1
        assert processed['full_name'] == 'John Doe'
        assert processed['email_domain'] == 'example.com'
        assert processed['engagement_level'] in ['high', 'medium', 'low']
        assert processed['activity_status'] in ['active', 'inactive']
        assert processed['acquisition_channel'] in processor.acquisition_channels
        assert processed['market_segment'] in processor.market_segments
        assert processed['customer_tier'] in processor.customer_tiers
        assert processed['data_quality_score'] == 100
    
    def test_missing_email_handling(self, processor):
        raw_customer = {
            'id': 1,
            'first_name': 'John',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        processed = processor._transform_customer(raw_customer)
        
        assert processed['email_domain'] == 'unknown'
        assert processed['data_quality_score'] == 90
    
    def test_invalid_email_handling(self, processor):
        raw_customer = {
            'id': 1,
            'email': 'not-an-email',
            'first_name': 'John',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        processed = processor._transform_customer(raw_customer)
        
        assert processed['email_domain'] == 'unknown'
        assert processed['data_quality_score'] == 90
    
    def test_missing_name_handling(self, processor):
        raw_customer = {
            'id': 1,
            'email': 'user@example.com',
            'first_name': '',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        processed = processor._transform_customer(raw_customer)
        
        assert processed['full_name'] == 'Unknown Doe'
        assert processed['data_quality_score'] == 90
    
    def test_missing_id_handling(self, processor):
        raw_customer = {
            'email': 'user@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        processed = processor._transform_customer(raw_customer)
        
        assert 'unknown_' in str(processed['customer_id'])
        assert processed['data_quality_score'] == 90
    
    def test_duplicate_handling_higher_quality(self, processor):
        raw_customers = [
            {
                'id': 1,
                'email': 'user@example.com',
                'first_name': 'John',
                'last_name': 'Doe',
                'avatar': 'https://example.com/avatar.jpg'
            },
            {
                'id': 1,
                'email': 'invalid',
                'first_name': 'John',
                'last_name': '',
                'avatar': None
            }
        ]
        
        processed = processor.process_customers(raw_customers)
        
        assert len(processed) == 1
        assert processed[0]['customer_id'] == 1
        assert processed[0]['email_domain'] == 'example.com'
        assert processed[0]['data_quality_score'] == 100
    
    def test_email_domain_extraction(self, processor):
        test_cases = [
            ('user@example.com', 'example.com'),
            ('test.user@sub.domain.org', 'sub.domain.org'),
            ('user+tag@gmail.com', 'gmail.com'),
            ('invalid-email', 'unknown'),
            ('', 'unknown'),
            (None, 'unknown')
        ]
        
        for email, expected_domain in test_cases:
            result = processor._extract_email_domain(email or '')
            assert result == expected_domain
    
    def test_engagement_level_calculation(self, processor):
        customers = [
            {'id': 3},
            {'id': 4},
            {'id': 5}
        ]
        
        levels = [processor._calculate_engagement_level(c) for c in customers]
        
        assert levels[0] == 'high'
        assert levels[1] == 'medium'
        assert levels[2] == 'low'
    
    def test_activity_status_determination(self, processor):
        active_customer = {'id': 5}
        inactive_customer = {'id': 10}
        
        assert processor._determine_activity_status(active_customer) == 'active'
        assert processor._determine_activity_status(inactive_customer) == 'inactive'
    
    def test_data_quality_scoring(self, processor):
        perfect_customer = {
            'id': 1,
            'email': 'user@example.com',
            'first_name': 'John',
            'last_name': 'Doe',
            'avatar': 'https://example.com/avatar.jpg'
        }
        
        poor_customer = {
            'email': 'invalid',
            'first_name': '',
            'last_name': ''
        }
        
        perfect_processed = processor._transform_customer(perfect_customer)
        poor_processed = processor._transform_customer(poor_customer)
        
        assert perfect_processed['data_quality_score'] == 100
        assert poor_processed['data_quality_score'] < 70
    
    def test_process_multiple_customers(self, processor, sample_raw_customers):
        processed = processor.process_customers(sample_raw_customers)
        
        assert len(processed) == 3
        assert all('customer_id' in c for c in processed)
        assert all('full_name' in c for c in processed)
        assert all('email_domain' in c for c in processed)
        assert all('data_quality_score' in c for c in processed)