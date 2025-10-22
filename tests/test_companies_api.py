import pytest
from unittest.mock import Mock, AsyncMock, patch
import httpx
from fastapi import HTTPException

from sec_filings.models.company import CompanyBasic
from sec_filings.api.v1.routes_companies import company_data_cache


class TestCompaniesAPI:
    """Test cases for the companies API endpoints."""

    def test_get_all_companies_success(self, client, mock_httpx_client, mock_sec_company_data):
        """Test successful retrieval of all companies."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        # Mock the httpx response - use Mock for response since json() is synchronous
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 3
        assert any(company["ticker"] == "AAPL" for company in data)
        assert any(company["ticker"] == "MSFT" for company in data)
        assert any(company["ticker"] == "AMZN" for company in data)

    def test_get_all_companies_sec_api_failure(self, client, mock_httpx_client):
        """Test handling of SEC API failure when getting all companies."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 500
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company")
        
        assert response.status_code == 503
        assert "Failed to fetch data from SEC" in response.json()["detail"]

    def test_search_companies_by_ticker(self, client, mock_httpx_client, mock_sec_company_data):
        """Test searching companies by ticker symbol."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/search?ticker=AAPL")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["ticker"] == "AAPL"
        assert data[0]["name"] == "Apple Inc."

    def test_search_companies_by_cik(self, client, mock_httpx_client, mock_sec_company_data):
        """Test searching companies by CIK number."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/search?cik=320193")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["cik"] == 320193
        assert data[0]["ticker"] == "AAPL"

    def test_search_companies_by_name(self, client, mock_httpx_client, mock_sec_company_data):
        """Test searching companies by partial name."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/search?name=Microsoft")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["ticker"] == "MSFT"
        assert "Microsoft" in data[0]["name"]

    def test_search_companies_no_results(self, client, mock_httpx_client, mock_sec_company_data):
        """Test searching companies with no matching results."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/search?ticker=NONEXISTENT")
        
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 0

    def test_get_company_by_ticker(self, client, mock_httpx_client, mock_sec_company_data):
        """Test getting a specific company by ticker."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/AAPL")
        
        assert response.status_code == 200
        data = response.json()
        assert data["ticker"] == "AAPL"
        assert data["name"] == "Apple Inc."
        assert data["cik"] == 320193

    def test_get_company_by_cik(self, client, mock_httpx_client, mock_sec_company_data):
        """Test getting a specific company by CIK."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/320193")
        
        assert response.status_code == 200
        data = response.json()
        assert data["cik"] == 320193
        assert data["ticker"] == "AAPL"

    def test_get_company_not_found(self, client, mock_httpx_client, mock_sec_company_data):
        """Test getting a company that doesn't exist."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        response = client.get("/v1/company/NONEXISTENT")
        
        assert response.status_code == 404
        assert "not found" in response.json()["detail"]

    def test_search_companies_case_insensitive(self, client, mock_httpx_client, mock_sec_company_data):
        """Test that company search is case insensitive."""
        # Clear cache to ensure clean test state
        company_data_cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.json.return_value = mock_sec_company_data
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        # Test lowercase ticker
        response = client.get("/v1/company/search?ticker=aapl")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["ticker"] == "AAPL"

        # Test mixed case name search
        response = client.get("/v1/company/search?name=apple")
        assert response.status_code == 200
        data = response.json()
        assert len(data) == 1
        assert data[0]["ticker"] == "AAPL"