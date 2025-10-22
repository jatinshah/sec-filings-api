import pytest
from unittest.mock import AsyncMock, patch, MagicMock, Mock
from datetime import date, datetime
import httpx

from sec_filings.models.company import CompanyDetail
from sec_filings.models.filing import FilingDetail, FilingDocument, FilingFiles


class TestFilingsAPI:
    """Test cases for the filings API endpoints."""

    @pytest.mark.asyncio
    async def test_get_filings_success(self, client, mock_httpx_client, mock_sec_filings_response, mock_dspy):
        """Test successful retrieval of company filings."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        # Mock httpx response
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_sec_filings_response
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        # Mock DSPy extraction result
        mock_company = CompanyDetail(
            cik=320193,
            ticker="AAPL",
            name="Apple Inc."
        )
        mock_filing = FilingDetail(
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            filing_url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/0000320193-24-000123-index.htm",
            accession_number="0000320193-24-000123",
            description="Annual report"
        )
        
        mock_result = MagicMock()
        mock_result.company = mock_company
        mock_result.filings = [mock_filing]
        
        mock_predict_instance = MagicMock()
        mock_predict_instance.return_value = mock_result
        mock_dspy.return_value = mock_predict_instance

        # Mock environment variables
        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings?cik=320193&count=10")
        
        assert response.status_code == 200
        data = response.json()
        assert "company" in data
        assert "filings" in data
        assert data["company"]["ticker"] == "AAPL"
        assert len(data["filings"]) == 1
        assert data["filings"][0]["form_type"] == "10-K"

    @pytest.mark.asyncio
    async def test_get_filings_with_filters(self, client, mock_httpx_client, mock_sec_filings_response, mock_dspy):
        """Test getting filings with type and date filters."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_sec_filings_response
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        mock_company = CompanyDetail(cik=320193, ticker="AAPL", name="Apple Inc.")
        mock_filing = FilingDetail(
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            filing_url="https://www.sec.gov/test",
            accession_number="0000320193-24-000123"
        )
        
        mock_result = MagicMock()
        mock_result.company = mock_company
        mock_result.filings = [mock_filing]
        
        mock_predict_instance = MagicMock()
        mock_predict_instance.return_value = mock_result
        mock_dspy.return_value = mock_predict_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings?cik=320193&count=50&type=10-K&dateb=20241231")
        
        assert response.status_code == 200
        # Verify the URL was constructed with filters
        mock_client_instance.get.assert_called_once()
        called_url = mock_client_instance.get.call_args[0][0]
        assert "type=10-K" in called_url
        assert "dateb=20241231" in called_url

    @pytest.mark.asyncio
    async def test_get_filings_rate_limit(self, client):
        """Test rate limiting on filings endpoint."""
        # Make multiple requests to trigger rate limit
        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            # Patch the rate limit to be very low for testing
            with patch('sec_filings.api.v1.routes_filings.RATE_LIMIT_MAX', 1):
                # First request should succeed (mocked)
                with patch('httpx.AsyncClient') as mock_client:
                    mock_response = Mock()
                    mock_response.status_code = 200
                    mock_response.text = "test"
                    
                    mock_client_instance = AsyncMock()
                    mock_client_instance.get.return_value = mock_response
                    mock_client.return_value.__aenter__.return_value = mock_client_instance
                    
                    with patch('dspy.Predict') as mock_predict:
                        mock_result = MagicMock()
                        mock_result.company = CompanyDetail(cik=320193, ticker="AAPL", name="Apple Inc.")
                        mock_result.filings = []
                        mock_predict.return_value.return_value = mock_result
                        
                        client.get("/v1/filings?cik=320193")
                        
                        # Second request should be rate limited
                        response = client.get("/v1/filings?cik=320193")
                        assert response.status_code == 429
                        assert "Rate limit exceeded" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_filings_sec_api_error(self, client, mock_httpx_client):
        """Test handling of SEC API errors."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        mock_response = Mock()
        mock_response.status_code = 500
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings?cik=320193")
        
        assert response.status_code == 502
        assert "SEC returned 500" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_filings_missing_config(self, client):
        """Test handling of missing DSPy configuration."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        # Reset DSPy configuration state
        import sec_filings.api.v1.routes_filings as filings_module
        filings_module._dspy_configured = False
        filings_module.filings_extractor = None
        filings_module.filings_documents_extractor = None
        
        # Mock settings to return None for DSPY_MODEL to trigger the error
        with patch('sec_filings.api.v1.routes_filings.settings') as mock_settings:
            mock_settings.DSPY_MODEL = None
            mock_settings.GEMINI_API_KEY = "fake_key"  # This can be set since we check DSPY_MODEL first
            response = client.get("/v1/filings?cik=320193")
        
        assert response.status_code == 500
        assert "DSPy configuration missing" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_filing_documents_success(self, client, mock_httpx_client, mock_sec_filing_documents_response, mock_dspy):
        """Test successful retrieval of filing documents."""
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_sec_filing_documents_response
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        # Mock DSPy extraction result
        mock_filing_doc = FilingDocument(
            form_description="10-K Filing",
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            period_of_report=date(2023, 9, 30)
        )
        mock_filing_file = FilingFiles(
            sequence=1,
            description="Annual Report",
            document_name="aapl-20240930.htm",
            document_type="10-K",
            file_size_bytes=1024000,
            url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm"
        )
        
        mock_result = MagicMock()
        mock_result.filing_document = mock_filing_doc
        mock_result.filing_files = [mock_filing_file]
        
        mock_predict_instance = MagicMock()
        mock_predict_instance.return_value = mock_result
        mock_dspy.return_value = mock_predict_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings/320193/0000320193-24-000123/")
        
        assert response.status_code == 200
        data = response.json()
        assert "filing_document" in data
        assert "filing_files" in data
        assert data["filing_document"]["form_type"] == "10-K"
        assert len(data["filing_files"]) == 1
        assert data["filing_files"][0]["document_type"] == "10-K"
        assert data["filing_files"][0]["document_type"] == "10-K"

    @pytest.mark.asyncio
    async def test_get_filing_documents_not_found(self, client, mock_httpx_client):
        """Test handling of filing documents not found."""
        mock_response = Mock()
        mock_response.status_code = 404
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings/320193/nonexistent-filing/")
        
        assert response.status_code == 502
        assert "SEC returned 404" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_filing_documents_extraction_error(self, client, mock_httpx_client, mock_dspy):
        """Test handling of DSPy extraction errors."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        # Reset DSPy configuration state to ensure fresh setup
        import sec_filings.api.v1.routes_filings as filings_module
        filings_module._dspy_configured = False
        filings_module.filings_extractor = None
        filings_module.filings_documents_extractor = None
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = "invalid html"
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        # Mock the DSPy Predict class to return a mock that raises an exception
        mock_predict_instance = MagicMock()
        mock_predict_instance.side_effect = Exception("Extraction failed")
        mock_dspy.return_value = mock_predict_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            response = client.get("/v1/filings/320193/0000320193-24-000123/")
        
        assert response.status_code == 500
        assert "Document extraction failed" in response.json()["detail"]

    @pytest.mark.asyncio
    async def test_get_filings_caching(self, client, mock_httpx_client, mock_sec_filings_response, mock_dspy):
        """Test that filings are cached properly."""
        # Clear cache for test isolation
        from sec_filings.api.v1.routes_filings import _cache
        _cache.clear()
        
        # Reset DSPy configuration state to ensure fresh setup
        import sec_filings.api.v1.routes_filings as filings_module
        filings_module._dspy_configured = False
        filings_module.filings_extractor = None
        filings_module.filings_documents_extractor = None
        
        mock_response = Mock()
        mock_response.status_code = 200
        mock_response.text = mock_sec_filings_response
        
        mock_client_instance = AsyncMock()
        mock_client_instance.get.return_value = mock_response
        mock_httpx_client.return_value.__aenter__.return_value = mock_client_instance

        mock_company = CompanyDetail(cik=320193, ticker="AAPL", name="Apple Inc.")
        mock_filing = FilingDetail(
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            filing_url="https://www.sec.gov/test",
            accession_number="0000320193-24-000123"
        )
        
        mock_result = MagicMock()
        mock_result.company = mock_company
        mock_result.filings = [mock_filing]
        
        mock_predict_instance = MagicMock()
        mock_predict_instance.return_value = mock_result
        mock_dspy.return_value = mock_predict_instance

        with patch.dict('os.environ', {'DSPY_MODEL': 'gemini/gemini-2.5-flash', 'GEMINI_API_KEY': 'test-key'}):
            # First request
            response1 = client.get("/v1/filings?cik=320193&count=10")
            assert response1.status_code == 200
            
            # Second identical request should use cache
            response2 = client.get("/v1/filings?cik=320193&count=10")
            assert response2.status_code == 200
            
            # Should only have made one HTTP request due to caching
            assert mock_client_instance.get.call_count == 1

    @pytest.mark.asyncio
    async def test_get_filings_parameter_validation(self, client):
        """Test parameter validation for filings endpoint."""
        # Test missing CIK
        response = client.get("/v1/filings")
        assert response.status_code == 422  # Validation error
        
        # Test invalid count (too high)
        response = client.get("/v1/filings?cik=320193&count=200")
        assert response.status_code == 422
        
        # Test invalid count (too low)
        response = client.get("/v1/filings?cik=320193&count=0")
        assert response.status_code == 422