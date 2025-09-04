# Customer Data Pipeline

A robust Python data pipeline for fetching, processing, and exporting customer data from external APIs with comprehensive error handling and data quality management.

## Features

- **Resilient API Client**: Handles pagination, retries with exponential backoff, and simulated network failures
- **Data Transformation**: Converts raw API data to analytics-ready format with business logic enrichment
- **Data Quality Management**: Tracks and scores data quality, handles missing fields and duplicates
- **Comprehensive Reporting**: Generates detailed summary reports with distribution metrics
- **Production-Ready**: Includes logging, error handling, and extensive test coverage

## Project Structure

```
customer_data_pipeline/
├── src/
│   ├── api_client.py          # API client with retry logic
│   ├── data_processor.py      # Data transformation and enrichment
│   ├── exporter.py            # JSON export and reporting
│   ├── models.py              # Pydantic data models
│   └── main.py                # Main orchestration script
├── tests/
│   ├── test_api_client.py     # API client tests
│   ├── test_data_processor.py # Data processor tests
│   └── test_integration.py    # End-to-end integration tests
├── requirements.txt
└── README.md
```

## Installation

1. Clone the repository:
```bash
cd customer_data_pipeline
```

2. Create a virtual environment:
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. Install dependencies:
```bash
pip install -r requirements.txt
```

## Usage

### Basic Usage

Run the pipeline with default settings (uses reqres.in API):

```bash
python src/main.py
```

### Command Line Options

```bash
python src/main.py --api-url https://reqres.in/api \
                   --output output/customers.json \
                   --debug
```

Options:
- `--api-url`: Base URL of the API (default: https://reqres.in/api)
- `--api-key`: API key for authentication (optional)
- `--output`: Output file path (default: output/customers.json)
- `--debug`: Enable debug logging

### Example Output

The pipeline generates a JSON file with the following structure:

```json
{
  "metadata": {
    "total_customers": 12,
    "export_timestamp": "2024-01-20T15:30:00Z",
    "data_quality_summary": {
      "high_quality": 10,
      "medium_quality": 2,
      "low_quality": 0
    }
  },
  "customers": [
    {
      "customer_id": 1,
      "full_name": "George Bluth",
      "email_domain": "reqres.in",
      "engagement_level": "medium",
      "activity_status": "active",
      "acquisition_channel": "website",
      "market_segment": "US-West",
      "customer_tier": "premium",
      "data_quality_score": 100
    }
  ]
}
```

## Data Processing Features

### API Client
- Fetches paginated data from the API
- Implements retry logic with exponential backoff (1s, 2s, 4s)
- Handles rate limiting (429 responses) and server errors (500/503)
- Simulates 20% network failure rate for testing resilience
- Deduplicates customers by ID

### Data Transformation
- Extracts email domains from email addresses
- Generates engagement levels based on customer ID patterns
- Assigns market segments and customer tiers
- Calculates data quality scores (100 = perfect, -10 per missing field)
- Handles edge cases gracefully (missing emails, invalid data)

### Quality Management
- Tracks missing or invalid fields
- Keeps highest quality record for duplicate customers
- Provides detailed quality metrics in reports

## Testing

Run all tests:
```bash
pytest
```

Run with coverage:
```bash
pytest --cov=src --cov-report=html
```

Run specific test file:
```bash
pytest tests/test_api_client.py -v
```

## Test Coverage

The project includes comprehensive tests for:
- API retry logic and error handling
- Data transformation rules
- Duplicate customer handling
- Data quality scoring
- Edge cases and malformed data
- End-to-end integration scenarios

## Logging

The pipeline uses Python's logging module with both console and file output:
- Console: INFO level messages
- File: All messages saved to `pipeline.log`
- Debug mode: Enables DEBUG level logging

## Error Handling

The pipeline handles various error scenarios:
- Network failures with automatic retries
- Rate limiting with backoff strategies
- Malformed data with quality score reduction
- Missing fields with default values
- Duplicate records with quality-based selection

## Performance Considerations

- Processes data in memory (suitable for datasets up to ~100k records)
- Uses connection pooling via requests.Session()
- Implements exponential backoff to avoid overwhelming APIs
- Sorts output data efficiently using Python's Timsort

## Future Enhancements

Potential improvements for production deployment:
- Async implementation with aiohttp for concurrent API calls
- Redis caching for frequently accessed data
- Database storage for large datasets
- Prometheus metrics for monitoring
- Docker containerization
- CI/CD pipeline with GitHub Actions