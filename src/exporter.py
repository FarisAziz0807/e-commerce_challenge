import json
import logging
from typing import List, Dict
from datetime import datetime
from pathlib import Path

logger = logging.getLogger(__name__)


class DataExporter:
    def __init__(self):
        self.quality_thresholds = {
            'high': 90,
            'medium': 70,
            'low': 0
        }
        
    def export_customers(self, customers: List[Dict], output_file: str) -> None:
        try:
            output_path = Path(output_file)
            output_path.parent.mkdir(parents=True, exist_ok=True)
            
            sorted_customers = sorted(customers, key=lambda x: x.get('full_name', ''))
            
            quality_summary = self._calculate_quality_summary(customers)
            
            export_data = {
                'metadata': {
                    'total_customers': len(customers),
                    'export_timestamp': datetime.utcnow().strftime('%Y-%m-%dT%H:%M:%SZ'),
                    'data_quality_summary': quality_summary
                },
                'customers': sorted_customers
            }
            
            with open(output_file, 'w') as f:
                json.dump(export_data, f, indent=2)
                
            logger.info(f"Successfully exported {len(customers)} customers to {output_file}")
            
        except Exception as e:
            logger.error(f"Failed to export customers: {str(e)}")
            raise
    
    def generate_summary_report(self, customers: List[Dict]) -> Dict:
        if not customers:
            return {
                'total_customers': 0,
                'quality_metrics': {},
                'engagement_distribution': {},
                'activity_distribution': {},
                'channel_distribution': {},
                'segment_distribution': {},
                'tier_distribution': {}
            }
            
        quality_summary = self._calculate_quality_summary(customers)
        
        engagement_dist = self._calculate_distribution(customers, 'engagement_level')
        activity_dist = self._calculate_distribution(customers, 'activity_status')
        channel_dist = self._calculate_distribution(customers, 'acquisition_channel')
        segment_dist = self._calculate_distribution(customers, 'market_segment')
        tier_dist = self._calculate_distribution(customers, 'customer_tier')
        
        avg_quality_score = sum(c.get('data_quality_score', 0) for c in customers) / len(customers)
        
        report = {
            'total_customers': len(customers),
            'average_data_quality_score': round(avg_quality_score, 2),
            'quality_metrics': quality_summary,
            'engagement_distribution': engagement_dist,
            'activity_distribution': activity_dist,
            'channel_distribution': channel_dist,
            'segment_distribution': segment_dist,
            'tier_distribution': tier_dist,
            'customers_with_unknown_email': sum(1 for c in customers if c.get('email_domain') == 'unknown'),
            'customers_with_perfect_quality': sum(1 for c in customers if c.get('data_quality_score', 0) == 100)
        }
        
        logger.info("Summary report generated successfully")
        return report
    
    def _calculate_quality_summary(self, customers: List[Dict]) -> Dict:
        quality_counts = {
            'high_quality': 0,
            'medium_quality': 0,
            'low_quality': 0
        }
        
        for customer in customers:
            score = customer.get('data_quality_score', 0)
            if score >= self.quality_thresholds['high']:
                quality_counts['high_quality'] += 1
            elif score >= self.quality_thresholds['medium']:
                quality_counts['medium_quality'] += 1
            else:
                quality_counts['low_quality'] += 1
                
        return quality_counts
    
    def _calculate_distribution(self, customers: List[Dict], field: str) -> Dict:
        distribution = {}
        for customer in customers:
            value = customer.get(field, 'unknown')
            distribution[value] = distribution.get(value, 0) + 1
        return distribution