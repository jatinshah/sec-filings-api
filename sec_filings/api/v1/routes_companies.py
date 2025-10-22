import json
import httpx

from typing import Dict, List, Optional
from fastapi import APIRouter, HTTPException

from sec_filings.models.company import CompanyBasic

router = APIRouter()

# Cache for company data
company_data_cache: Dict[str, CompanyBasic] = {}

async def load_company_data():
    """Load company data from SEC website and cache it"""
    if not company_data_cache:
        headers = { 
            "User-Agent": 'Filing Radar admin@filingradar.com', 
            "Accept-Encoding": "gzip, deflate", 
        }
        async with httpx.AsyncClient() as client:
            response = await client.get("https://www.sec.gov/files/company_tickers.json", headers=headers)
            if response.status_code != 200:
                raise HTTPException(status_code=503, detail="Failed to fetch data from SEC")
            
            data = response.json()
            for _, company_data in data.items():
                # Map the SEC API fields to our model fields
                company_obj = CompanyBasic(
                    cik=company_data["cik_str"],
                    ticker=company_data["ticker"],
                    name=company_data["title"]
                )
                # Cache by ticker (uppercase)
                company_data_cache[company_obj.ticker.upper()] = company_obj
                # Also cache by CIK
                company_data_cache[str(company_obj.cik)] = company_obj

@router.get("/company", response_model=List[CompanyBasic])
async def get_all_companies():
    """
    Retrieve all companies from SEC data.
    
    Returns:
        List[CompanyBasic]: A list of all companies with their CIK, ticker, and title information.
        
    Raises:
        HTTPException: If there's an error fetching data from the SEC API.
    """
    await load_company_data()
    # Return unique companies (avoid duplicates from CIK and ticker caching)
    unique_companies = {}
    for company in company_data_cache.values():
        unique_companies[company.cik] = company
    return list(unique_companies.values())

@router.get("/company/search")
async def search_companies(
    ticker: Optional[str] = None,
    cik: Optional[str] = None,
    name: Optional[str] = None
):
    """
    Search companies by ticker, CIK, or name.
    
    Parameters:
        ticker (Optional[str]): Company ticker symbol (case-insensitive).
        cik (Optional[str]): Company CIK (Central Index Key) number.
        name (Optional[str]): Partial or full company name (case-insensitive).
        
    Returns:
        List[CompanyBasic]: A list of matching companies based on the provided search criteria.
        
    Raises:
        HTTPException: If there's an error fetching data from the SEC API.
        
    Note:
        At least one search parameter should be provided. If multiple parameters are provided,
        they are combined with OR logic (a company matching any criterion will be included).
    """
    await load_company_data()
    
    results = []
    unique_ciks = set()
    
    # Process all companies
    for company in company_data_cache.values():
        # Skip if we've already added this company (avoid duplicates)
        if company.cik in unique_ciks:
            continue
            
        # Apply filters
        if ticker and ticker.upper() == company.ticker.upper():
            results.append(company)
            unique_ciks.add(company.cik)
        elif cik and str(company.cik) == cik:
            results.append(company)
            unique_ciks.add(company.cik)
        elif name and name.lower() in company.name.lower():  # Fixed: title -> name
            results.append(company)
            unique_ciks.add(company.cik)
    
    return results

@router.get("/company/{identifier}")
async def get_company(identifier: str):
    """
    Get company details by ticker symbol or CIK number.
    
    Parameters:
        identifier (str): Company ticker symbol (case-insensitive) or CIK number.
        
    Returns:
        CompanyBasic: The company information including CIK, ticker, and title.
        
    Raises:
        HTTPException(404): If no company is found with the provided identifier.
        HTTPException(503): If there's an error fetching data from the SEC API.
    """
    await load_company_data()
    
    # Try to find by ticker (uppercase) or CIK
    company = company_data_cache.get(identifier.upper()) or company_data_cache.get(identifier)
    
    if not company:
        raise HTTPException(status_code=404, detail=f"Company with identifier {identifier} not found")
    
    return company