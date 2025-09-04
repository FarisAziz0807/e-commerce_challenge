import logging
from typing import List, Dict, Optional
from random import choice, randint
import re

logger = logging.getLogger(__name__)


class CustomerDataProcessor:
    def __init__(self):
        self.engagement_levels = ['high', 'medium', 'low']
        self.activity_statuses = ['active', 'inactive']
        self.acquisition_channels = ['website', 'mobile_app', 'email_campaign']
        self.market_segments = ['US-West', 'US-East', 'EU-Central', 'APAC']
        self.customer_tiers = ['basic', 'premium', 'enterprise']
        
    def process_customers(self, raw_customers: List[Dict]) -> List[Dict]:
        processed_customers = []
        seen_ids = {}
        
        for raw_customer in raw_customers:
            try:
                processed = self._transform_customer(raw_customer)
                customer_id = processed['customer_id']
                
                if customer_id in seen_ids:
                    existing = seen_ids[customer_id]
                    if processed['data_quality_score'] > existing['data_quality_score']:
                        logger.info(f"Replacing customer {customer_id} with higher quality record")
                        seen_ids[customer_id] = processed
                        idx = next(i for i, c in enumerate(processed_customers) 
                                 if c['customer_id'] == customer_id)
                        processed_customers[idx] = processed
                    else:
                        logger.info(f"Keeping existing customer {customer_id} with higher quality")
                else:
                    seen_ids[customer_id] = processed
                    processed_customers.append(processed)
                    
            except Exception as e:
                logger.error(f"Failed to process customer: {str(e)}")
                logger.debug(f"Raw customer data: {raw_customer}")
                
        logger.info(f"Processed {len(processed_customers)} unique customers")
        return processed_customers
    
    def _transform_customer(self, raw_customer: Dict) -> Dict:
        quality_score = 100
        missing_fields = 0
        
        customer_id = raw_customer.get('id')
        if not customer_id:
            quality_score -= 10
            missing_fields += 1
            customer_id = f"unknown_{randint(1000, 9999)}"
            
        first_name = raw_customer.get('first_name', '')
        last_name = raw_customer.get('last_name', '')
        if not first_name or not last_name:
            quality_score -= 10
            missing_fields += 1
            full_name = f"{first_name or 'Unknown'} {last_name or 'User'}".strip()
        else:
            full_name = f"{first_name} {last_name}"
            
        email = raw_customer.get('email', '')
        if email and '@' in email:
            email_domain = self._extract_email_domain(email)
        else:
            email_domain = 'unknown'
            quality_score -= 10
            missing_fields += 1
            
        if not raw_customer.get('avatar'):
            quality_score -= 10
            missing_fields += 1
            
        engagement_level = self._calculate_engagement_level(raw_customer)
        if engagement_level == 'unknown':
            quality_score -= 10
            
        activity_status = self._determine_activity_status(raw_customer)
        if activity_status == 'unknown':
            quality_score -= 10
            
        acquisition_channel = self._assign_acquisition_channel(customer_id)
        market_segment = self._assign_market_segment(customer_id)
        customer_tier = self._assign_customer_tier(customer_id, engagement_level)
        
        return {
            'customer_id': customer_id,
            'full_name': full_name,
            'email_domain': email_domain,
            'engagement_level': engagement_level,
            'activity_status': activity_status,
            'acquisition_channel': acquisition_channel,
            'market_segment': market_segment,
            'customer_tier': customer_tier,
            'data_quality_score': max(0, quality_score)
        }
    
    def _extract_email_domain(self, email: str) -> str:
        try:
            match = re.search(r'@([^\s]+)', email)
            if match:
                domain = match.group(1)
                domain = re.sub(r'[^\w.-]', '', domain)
                return domain.lower()
            return 'unknown'
        except Exception as e:
            logger.warning(f"Failed to extract email domain from {email}: {str(e)}")
            return 'unknown'
    
    def _calculate_engagement_level(self, customer: Dict) -> str:
        try:
            if not customer.get('id'):
                return 'unknown'
                
            id_value = int(customer['id'])
            
            if id_value % 3 == 0:
                return 'high'
            elif id_value % 3 == 1:
                return 'medium'
            else:
                return 'low'
        except (ValueError, TypeError):
            return choice(self.engagement_levels)
    
    def _determine_activity_status(self, customer: Dict) -> str:
        try:
            if not customer.get('id'):
                return 'unknown'
                
            id_value = int(customer['id'])
            
            if id_value <= 8:
                return 'active'
            else:
                return 'inactive'
        except (ValueError, TypeError):
            return choice(self.activity_statuses)
    
    def _assign_acquisition_channel(self, customer_id) -> str:
        try:
            if isinstance(customer_id, (int, str)) and str(customer_id).isdigit():
                id_val = int(customer_id)
                return self.acquisition_channels[id_val % len(self.acquisition_channels)]
            return choice(self.acquisition_channels)
        except:
            return choice(self.acquisition_channels)
    
    def _assign_market_segment(self, customer_id) -> str:
        try:
            if isinstance(customer_id, (int, str)) and str(customer_id).isdigit():
                id_val = int(customer_id)
                return self.market_segments[id_val % len(self.market_segments)]
            return choice(self.market_segments)
        except:
            return choice(self.market_segments)
    
    def _assign_customer_tier(self, customer_id, engagement_level: str) -> str:
        try:
            if engagement_level == 'high':
                return choice(['premium', 'enterprise'])
            elif engagement_level == 'medium':
                return choice(['basic', 'premium'])
            elif engagement_level == 'low':
                return 'basic'
            else:
                if isinstance(customer_id, (int, str)) and str(customer_id).isdigit():
                    id_val = int(customer_id)
                    return self.customer_tiers[id_val % len(self.customer_tiers)]
                return choice(self.customer_tiers)
        except:
            return choice(self.customer_tiers)