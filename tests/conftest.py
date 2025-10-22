import pytest
from fastapi.testclient import TestClient
from unittest.mock import AsyncMock, patch
import httpx

from sec_filings.main import app


@pytest.fixture
def client():
    """Create a test client for the FastAPI app."""
    return TestClient(app)


@pytest.fixture
def mock_sec_company_data():
    """Mock SEC company data response."""
    return {
        "0": {
            "cik_str": "320193",
            "ticker": "AAPL",
            "title": "Apple Inc."
        },
        "1": {
            "cik_str": "789019",
            "ticker": "MSFT", 
            "title": "Microsoft Corporation"
        },
        "2": {
            "cik_str": "1018724",
            "ticker": "AMZN",
            "title": "Amazon.com Inc"
        }
    }


@pytest.fixture
def mock_sec_filings_response():
    """Mock SEC EDGAR Atom Feed response for filings."""
    return """<?xml version="1.0" encoding="UTF-8"?>
<feed xmlns="http://www.w3.org/2005/Atom">
    <title>EDGAR Filings for Apple Inc.</title>
    <entry>
        <title>10-K - Annual report</title>
        <link href="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/0000320193-24-000123-index.htm"/>
        <updated>2024-01-15T00:00:00Z</updated>
        <summary>Annual report for fiscal year ended September 30, 2024</summary>
    </entry>
</feed>"""


@pytest.fixture
def mock_sec_filing_documents_response():
    """Mock SEC filing documents index page response."""
    return """
    <html>
    <head><title>Filing Documents</title></head>
    <body>
        <div class="formGrouping">
            <div class="formName">10-K Filing</div>
            <div class="formType">10-K</div>
            <div class="filingDate">2024-01-15</div>
            <div class="periodOfReport">2023-09-30</div>
        </div>
        <table class="tableFile">
            <tr>
                <td>1</td>
                <td>10-K</td>
                <td><a href="/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm">aapl-20240930.htm</a></td>
                <td>Annual Report</td>
                <td>1024000</td>
            </tr>
        </table>
    </body>
    </html>
    """


@pytest.fixture
def mock_httpx_client():
    """Mock httpx.AsyncClient for external API calls."""
    with patch('httpx.AsyncClient') as mock_client:
        yield mock_client


@pytest.fixture
def mock_dspy():
    """Mock DSPy components."""
    with patch('dspy.configure'), \
         patch('dspy.LM'), \
         patch('dspy.Predict') as mock_predict:
        yield mock_predict