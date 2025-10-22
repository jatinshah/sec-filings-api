# module: filings router — add documents endpoint and ensure model imports
from typing import List, Optional, Dict, Tuple
import time
import httpx
from fastapi import APIRouter, HTTPException, Request, Query
from pydantic import BaseModel
import dspy

from ...core.config import settings
from ...models.company import  CompanyDetail
from ...models.filing import FilingDetail, FilingDocument, FilingFiles

router = APIRouter()

# DSPy signature that defines the extraction task: given SEC EDGAR Atom Feed text,
# parse out structured company information and a list of filings.
class FilingExtraction(dspy.Signature):
    """Extract company information and filings from the SEC EDGAR Atom Feed."""
    text: str = dspy.InputField(desc="The SEC EDGAR Atom Feed text.")
    company: CompanyDetail = dspy.OutputField(desc="The extracted company information.")
    filings: List[FilingDetail] = dspy.OutputField(desc="The extracted filings.")

class FilingDocumentsExtraction(dspy.Signature):
    """Extract filing document information from the SEC EDGAR Atom Feed."""
    text: str = dspy.InputField(desc="The SEC EDGAR Atom Feed text.")
    filing_document: FilingDocument = dspy.OutputField(desc="The extracted filing document information.")
    filing_files: List[FilingFiles] = dspy.OutputField(desc="The extracted filing files information.")


# Simple in-memory rate limit and cache
RATE_LIMIT_MAX = 30
RATE_LIMIT_WINDOW_SEC = 60
_rate_buckets: Dict[str, List[float]] = {}

_CACHE_TTL_SEC = 300
_cache: Dict[str, Tuple[float, CompanyDetail, List[FilingDetail]]] = {}


def _check_rate_limit(key: str):
    now = time.time()
    bucket = _rate_buckets.setdefault(key, [])
    cutoff = now - RATE_LIMIT_WINDOW_SEC
    while bucket and bucket[0] < cutoff:
        bucket.pop(0)
    if len(bucket) >= RATE_LIMIT_MAX:
        raise HTTPException(status_code=429, detail="Rate limit exceeded")
    bucket.append(now)


# Lazy DSPy config to avoid hardcoded secrets
_dspy_configured = False
filings_extractor = None
filings_documents_extractor = None


def _ensure_dspy():
    global _dspy_configured, filings_extractor, filings_documents_extractor
    if _dspy_configured:
        return
    model_name = settings.DSPY_MODEL
    api_key = settings.GEMINI_API_KEY
    if not model_name:
        raise HTTPException(status_code=500, detail="DSPy configuration missing")
    if not api_key:
        raise HTTPException(status_code=500, detail="GEMINI_API_KEY missing")
    lm = dspy.LM(model=model_name, api_key=api_key, max_tokens=16000)
    dspy.configure(lm=lm, track_usage=True, adapter=dspy.JSONAdapter())
    filings_extractor = dspy.Predict(FilingExtraction, adapter=dspy.JSONAdapter())
    filings_documents_extractor = dspy.Predict(FilingDocumentsExtraction, adapter=dspy.JSONAdapter())
    _dspy_configured = True


# get_filings — new endpoint signature: /v1/filings?cik=&count=&type=&dateb=
@router.get("/filings")
async def get_filings(
    request: Request,
    cik: str = Query(..., description="Company CIK"),
    count: int = Query(100, ge=1, le=100, description="Max filings to return"),
    form_type: Optional[str] = Query(None, alias="type", description="SEC form type filter (e.g., 10-K)"),
    dateb: Optional[str] = Query(None, alias="dateb", description="Only filings before YYYYMMDD")
):
    """
    Retrieve company filings from the SEC EDGAR browse-edgar endpoint.

    Parameters:
        request (Request): Current request object used for rate limiting.
        cik (str): Company Central Index Key (CIK).
        count (int): Max filings to return (1–100).
        form_type (Optional[str]): Filter by SEC form type (e.g., "10-K").
        dateb (Optional[str]): Return only filings before the date in YYYYMMDD format.

    Returns:
        dict: JSON with keys:
            - "company": CompanyDetail extracted from the page.
            - "filings": List[FilingDetail] limited by `count`.

    Raises:
        HTTPException(429): When rate limit is exceeded.
        HTTPException(500): When DSPy configuration is missing or extraction fails.
        HTTPException(502): When SEC page fetch fails or returns non-200.
    """
    _check_rate_limit(f"{request.client.host if request.client else 'unknown'}:filings")
    _ensure_dspy()

    # Build SEC browse-edgar URL
    base = "https://www.sec.gov/cgi-bin/browse-edgar"
    params = {
        "action": "getcompany",
        "CIK": cik,
        "owner": "include",
        "count": str(count),
        "output": "atom",
    }
    if form_type:
        params["type"] = form_type
    if dateb:
        params["dateb"] = dateb

    # Cache key is the fully qualified URL
    query = "&".join(f"{k}={v}" for k, v in params.items())
    url_str = f"{base}?{query}"

    now = time.time()
    cached = _cache.get(url_str)
    if cached and (now - cached[0]) < _CACHE_TTL_SEC:
        return {"company": cached[1], "filings": cached[2]}

    headers = {
        "User-Agent": "Filing Radar admin@filingradar.com",
        "Accept-Encoding": "gzip, deflate",
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url_str, headers=headers)
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail=f"SEC returned {resp.status_code}")
            text = resp.text
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch SEC page: {str(e)}")

    try:
        result = filings_extractor(text=text)
        company = result.company
        filings = result.filings[:count] if result.filings else []
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Extraction failed: {str(e)}")

    _cache[url_str] = (now, company, filings)
    return {"company": company, "filings": filings}


@router.get("/filings/{cik}/{accession_number}/")
async def get_filing_documents(
    request: Request,
    cik: str,
    accession_number: str,
):
    """
    Retrieve document metadata for a specific SEC filing.

    Parameters:
        request (Request): Current request object used for rate limiting.
        cik (str): Company Central Index Key (CIK).
        accession_number (str): SEC filing accession number (e.g., 0001234567-24-000001).

    Returns:
        dict: JSON with keys:
            - "filing_document": FilingDocument containing metadata about the main filing.
            - "filing_files": List[FilingFiles] listing all associated documents/attachments.

    Raises:
        HTTPException(429): When rate limit is exceeded.
        HTTPException(500): When DSPy configuration missing or extraction fails.
        HTTPException(502): When SEC index page fetch fails or returns non-200.
    """
    _check_rate_limit(f"{request.client.host if request.client else 'unknown'}:filing_docs")
    _ensure_dspy()

    # Normalize CIK and construct the SEC index URL
    try:
        cik_norm = str(int(cik))
    except ValueError:
        cik_norm = cik
    folder = accession_number.replace("-", "")
    url_str = f"https://www.sec.gov/Archives/edgar/data/{cik_norm}/{folder}/{accession_number}-index.htm"

    headers = {
        "User-Agent": "Filing Radar admin@filingradar.com",
        "Accept-Encoding": "gzip, deflate",
    }

    try:
        async with httpx.AsyncClient(timeout=30) as client:
            resp = await client.get(url_str, headers=headers)
            if resp.status_code != 200:
                raise HTTPException(status_code=502, detail=f"SEC returned {resp.status_code}")
            text = resp.text
    except httpx.HTTPError as e:
        raise HTTPException(status_code=502, detail=f"Failed to fetch SEC index page: {str(e)}")

    try:
        result = filings_documents_extractor(text=text)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Document extraction failed: {str(e)}")

    return {"filing_document": result.filing_document, "filing_files": result.filing_files}

