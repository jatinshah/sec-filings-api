from typing import Optional
from datetime import date
from pydantic import BaseModel, Field, HttpUrl

# Base model for basic company data from SEC's company_tickers.json
class CompanyBasic(BaseModel):
    cik: int = Field(..., description="Central Index Key (CIK) number assigned by the SEC")
    ticker: str = Field(..., description="Stock ticker symbol")
    name: str = Field(..., description="Company name/title")


# Extended company model that inherits from CompanyBasic
class CompanyDetail(CompanyBasic):
    # Industry classification
    sic_code: Optional[str] = Field(None, description="Standard Industrial Classification code")
    sic_description: Optional[str] = Field(None, description="Description of SIC code")
    
    # Contact information
    business_address: Optional[str] = Field(None, description="Company's business address")
    mailing_address: Optional[str] = Field(None, description="Company's mailing address")
    phone_number: Optional[str] = Field(None, description="Company's contact phone number")
    website: Optional[HttpUrl] = Field(None, description="Company's official website URL")
    email: Optional[str] = Field(None, description="Company's contact email")
    
    # Location information
    state_location: Optional[str] = Field(None, description="State where company is located")
    state_incorporated: Optional[str] = Field(None, description="State where company is incorporated")
    
    # Financial information
    fiscal_year_end: Optional[str] = Field(None, description="Fiscal year end date in MMDD format")
    
    # SEC filing information
    last_filing_date: Optional[date] = Field(None, description="Date of the company's most recent SEC filing")    
    