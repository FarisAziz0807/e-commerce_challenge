#!/usr/bin/env python3
import sys
import logging
import argparse
from pathlib import Path
from typing import Optional
import json

from api_client import CustomerAPIClient
from data_processor import CustomerDataProcessor
from exporter import DataExporter

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.StreamHandler(sys.stdout),
        logging.FileHandler('pipeline.log')
    ]
)

logger = logging.getLogger(__name__)


class CustomerDataPipeline:
    def __init__(self, base_url: str, api_key: Optional[str] = None, test_mode: bool = False):
        self.api_client = CustomerAPIClient(base_url, api_key, test_mode=test_mode)
        self.processor = CustomerDataProcessor()
        self.exporter = DataExporter()
        
    def run(self, output_file: str = 'output/customers.json'):
        try:
            logger.info("="*60)
            logger.info("Starting Customer Data Pipeline")
            logger.info("="*60)
            
            logger.info("Step 1: Fetching customers from API...")
            raw_customers = self.api_client.fetch_all_customers()
            logger.info(f"Fetched {len(raw_customers)} raw customer records")
            
            logger.info("Step 2: Processing and transforming customer data...")
            processed_customers = self.processor.process_customers(raw_customers)
            logger.info(f"Processed {len(processed_customers)} customer records")
            
            logger.info("Step 3: Generating summary report...")
            report = self.exporter.generate_summary_report(processed_customers)
            self._print_report(report)
            
            logger.info(f"Step 4: Exporting data to {output_file}...")
            self.exporter.export_customers(processed_customers, output_file)
            
            logger.info("="*60)
            logger.info("Pipeline completed successfully!")
            logger.info(f"Output saved to: {output_file}")
            logger.info("="*60)
            
            return processed_customers, report
            
        except Exception as e:
            logger.error(f"Pipeline failed: {str(e)}")
            logger.exception("Full error details:")
            raise
    
    def _print_report(self, report: dict):
        print("\n" + "="*60)
        print("CUSTOMER DATA SUMMARY REPORT")
        print("="*60)
        print(f"Total Customers: {report['total_customers']}")
        print(f"Average Data Quality Score: {report.get('average_data_quality_score', 0):.1f}")
        print(f"Perfect Quality Records: {report.get('customers_with_perfect_quality', 0)}")
        print(f"Unknown Email Domains: {report.get('customers_with_unknown_email', 0)}")
        
        print("\nData Quality Distribution:")
        for quality, count in report.get('quality_metrics', {}).items():
            print(f"  - {quality}: {count}")
            
        print("\nEngagement Level Distribution:")
        for level, count in report.get('engagement_distribution', {}).items():
            print(f"  - {level}: {count}")
            
        print("\nActivity Status Distribution:")
        for status, count in report.get('activity_distribution', {}).items():
            print(f"  - {status}: {count}")
            
        print("\nAcquisition Channel Distribution:")
        for channel, count in report.get('channel_distribution', {}).items():
            print(f"  - {channel}: {count}")
            
        print("\nMarket Segment Distribution:")
        for segment, count in report.get('segment_distribution', {}).items():
            print(f"  - {segment}: {count}")
            
        print("\nCustomer Tier Distribution:")
        for tier, count in report.get('tier_distribution', {}).items():
            print(f"  - {tier}: {count}")
        print("="*60 + "\n")


def main():
    parser = argparse.ArgumentParser(description='Customer Data Pipeline - Fetch, Process, and Export Customer Data')
    parser.add_argument(
        '--api-url',
        default='https://reqres.in/api',
        help='Base URL of the API (default: https://reqres.in/api)'
    )
    parser.add_argument(
        '--api-key',
        default=None,
        help='API key for authentication (optional)'
    )
    parser.add_argument(
        '--output',
        default='output/customers.json',
        help='Output file path (default: output/customers.json)'
    )
    parser.add_argument(
        '--debug',
        action='store_true',
        help='Enable debug logging'
    )
    parser.add_argument(
        '--test-mode',
        action='store_true',
        help='Use test mode with mock data'
    )
    
    args = parser.parse_args()
    
    if args.debug:
        logging.getLogger().setLevel(logging.DEBUG)
    
    try:
        pipeline = CustomerDataPipeline(args.api_url, args.api_key, test_mode=args.test_mode)
        pipeline.run(args.output)
        sys.exit(0)
    except Exception as e:
        logger.error(f"Pipeline execution failed: {str(e)}")
        sys.exit(1)


if __name__ == '__main__':
    main()