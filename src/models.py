from typing import Optional
from pydantic import BaseModel, Field, validator


class RawCustomer(BaseModel):
    id: Optional[int] = None
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    avatar: Optional[str] = None
    
    class Config:
        extra = 'allow'


class ProcessedCustomer(BaseModel):
    customer_id: int
    full_name: str
    email_domain: str
    engagement_level: str = Field(..., regex='^(high|medium|low|unknown)$')
    activity_status: str = Field(..., regex='^(active|inactive|unknown)$')
    acquisition_channel: str
    market_segment: str
    customer_tier: str = Field(..., regex='^(basic|premium|enterprise)$')
    data_quality_score: int = Field(..., ge=0, le=100)
    
    @validator('email_domain')
    def validate_email_domain(cls, v):
        if not v:
            return 'unknown'
        return v.lower()
    
    @validator('full_name')
    def validate_full_name(cls, v):
        if not v or v.strip() == '':
            return 'Unknown User'
        return v.strip()
    
    class Config:
        json_encoders = {
            int: str
        }