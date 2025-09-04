import pytest
import requests
from unittest.mock import Mock, patch, MagicMock
import sys
import os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'src'))

from api_client import CustomerAPIClient


class TestCustomerAPIClient:
    
    @pytest.fixture
    def client(self):
        return CustomerAPIClient('https://api.example.com', 'test-key')
    
    @pytest.fixture
    def mock_response_page1(self):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            'page': 1,
            'total_pages': 2,
            'data': [
                {'id': 1, 'email': 'user1@example.com', 'first_name': 'John', 'last_name': 'Doe'},
                {'id': 2, 'email': 'user2@example.com', 'first_name': 'Jane', 'last_name': 'Smith'}
            ]
        }
        return response
    
    @pytest.fixture
    def mock_response_page2(self):
        response = Mock()
        response.status_code = 200
        response.json.return_value = {
            'page': 2,
            'total_pages': 2,
            'data': [
                {'id': 3, 'email': 'user3@example.com', 'first_name': 'Bob', 'last_name': 'Johnson'}
            ]
        }
        return response
    
    def test_initialization(self):
        client = CustomerAPIClient('https://api.example.com', 'test-key')
        assert client.base_url == 'https://api.example.com'
        assert client.api_key == 'test-key'
        assert 'Authorization' in client.session.headers
        assert client.session.headers['Authorization'] == 'Bearer test-key'
    
    def test_fetch_all_customers_success(self, client, mock_response_page1, mock_response_page2):
        with patch.object(client.session, 'get') as mock_get:
            mock_get.side_effect = [mock_response_page1, mock_response_page2]
            
            customers = client.fetch_all_customers()
            
            assert len(customers) == 3
            assert customers[0]['id'] == 1
            assert customers[1]['id'] == 2
            assert customers[2]['id'] == 3
            assert mock_get.call_count == 2
    
    def test_duplicate_customer_handling(self, client):
        with patch.object(client, '_fetch_page') as mock_fetch:
            mock_fetch.side_effect = [
                {
                    'total_pages': 2,
                    'data': [
                        {'id': 1, 'email': 'user1@example.com'},
                        {'id': 2, 'email': 'user2@example.com'}
                    ]
                },
                {
                    'total_pages': 2,
                    'data': [
                        {'id': 2, 'email': 'user2_updated@example.com'},
                        {'id': 3, 'email': 'user3@example.com'}
                    ]
                }
            ]
            
            customers = client.fetch_all_customers()
            
            assert len(customers) == 3
            customer_ids = [c['id'] for c in customers]
            assert customer_ids == [1, 2, 3]
            assert len(set(customer_ids)) == 3
    
    def test_retry_on_server_error(self, client):
        with patch.object(client.session, 'get') as mock_get:
            mock_response_fail = Mock()
            mock_response_fail.raise_for_status.side_effect = requests.HTTPError("500 Internal Server Error")
            
            mock_response_success = Mock()
            mock_response_success.status_code = 200
            mock_response_success.json.return_value = {
                'page': 1,
                'total_pages': 1,
                'data': [{'id': 1, 'email': 'user@example.com'}]
            }
            mock_response_success.raise_for_status.return_value = None
            
            mock_get.side_effect = [mock_response_fail, mock_response_success]
            
            with patch('time.sleep'):
                result = client._fetch_page(1)
                
            assert result['data'][0]['id'] == 1
            assert mock_get.call_count == 2
    
    def test_max_retries_exceeded(self, client):
        with patch.object(client.session, 'get') as mock_get:
            mock_response_fail = Mock()
            mock_response_fail.raise_for_status.side_effect = requests.HTTPError("500 Internal Server Error")
            mock_get.return_value = mock_response_fail
            
            with patch('time.sleep'):
                with pytest.raises(Exception) as exc_info:
                    client._fetch_page(1)
                
            assert "Max retries" in str(exc_info.value)
            assert mock_get.call_count == 3
    
    def test_rate_limit_handling(self, client):
        with patch.object(client.session, 'get') as mock_get:
            mock_response_rate_limit = Mock()
            mock_response_rate_limit.raise_for_status.side_effect = requests.HTTPError("429 Too Many Requests")
            
            mock_response_success = Mock()
            mock_response_success.status_code = 200
            mock_response_success.json.return_value = {
                'page': 1,
                'total_pages': 1,
                'data': [{'id': 1}]
            }
            mock_response_success.raise_for_status.return_value = None
            
            mock_get.side_effect = [mock_response_rate_limit, mock_response_success]
            
            with patch('time.sleep'):
                result = client._fetch_page(1)
                
            assert result['data'][0]['id'] == 1
            assert mock_get.call_count == 2
    
    def test_network_error_handling(self, client):
        with patch.object(client.session, 'get') as mock_get:
            mock_get.side_effect = [
                requests.RequestException("Network error"),
                Mock(status_code=200, json=Mock(return_value={'data': [{'id': 1}]}))
            ]
            mock_get.return_value.raise_for_status = Mock()
            
            with patch('time.sleep'):
                with patch('random.random', return_value=1.0):
                    result = client._fetch_page(1)
                
            assert result['data'][0]['id'] == 1