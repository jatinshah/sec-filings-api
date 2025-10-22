import pytest
from datetime import date, datetime
from pydantic import ValidationError

from sec_filings.models.company import CompanyBasic, CompanyDetail
from sec_filings.models.filing import FilingDetail, FilingDocument, FilingFiles


class TestCompanyModels:
    """Test cases for company model validation."""

    def test_company_basic_valid(self):
        """Test valid CompanyBasic model creation."""
        company = CompanyBasic(
            cik=320193,
            ticker="AAPL",
            name="Apple Inc."
        )
        assert company.cik == 320193
        assert company.ticker == "AAPL"
        assert company.name == "Apple Inc."

    def test_company_basic_invalid_cik(self):
        """Test CompanyBasic with invalid CIK."""
        with pytest.raises(ValidationError):
            CompanyBasic(
                cik="invalid",  # Should be int
                ticker="AAPL",
                name="Apple Inc."
            )

    def test_company_detail_with_optional_fields(self):
        """Test CompanyDetail with optional fields."""
        company = CompanyDetail(
            cik=320193,
            ticker="AAPL",
            name="Apple Inc.",
            sic_code="3571",
            sic_description="Electronic Computers",
            business_address="One Apple Park Way, Cupertino, CA 95014",
            website="https://www.apple.com/",
            state_location="CA",
            fiscal_year_end="0930"
        )
        assert company.sic_code == "3571"
        assert str(company.website) == "https://www.apple.com/"
        assert company.state_location == "CA"

    def test_company_detail_invalid_website(self):
        """Test CompanyDetail with invalid website URL."""
        with pytest.raises(ValidationError):
            CompanyDetail(
                cik=320193,
                ticker="AAPL",
                name="Apple Inc.",
                website="not-a-valid-url"
            )


class TestFilingModels:
    """Test cases for filing model validation."""

    def test_filing_detail_valid(self):
        """Test valid FilingDetail model creation."""
        filing = FilingDetail(
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            filing_url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/0000320193-24-000123-index.htm",
            accession_number="0000320193-24-000123",
            description="Annual report"
        )
        assert filing.form_type == "10-K"
        assert filing.filing_date == date(2024, 1, 15)
        assert filing.accession_number == "0000320193-24-000123"

    def test_filing_detail_invalid_url(self):
        """Test FilingDetail with invalid URL."""
        with pytest.raises(ValidationError):
            FilingDetail(
                form_type="10-K",
                filing_date=date(2024, 1, 15),
                filing_url="not-a-valid-url",
                accession_number="0000320193-24-000123"
            )

    def test_filing_document_valid(self):
        """Test valid FilingDocument model creation."""
        doc = FilingDocument(
            form_description="10-K Filing",
            form_type="10-K",
            filing_date=date(2024, 1, 15),
            period_of_report=date(2023, 9, 30)
        )
        assert doc.form_description == "10-K Filing"
        assert doc.form_type == "10-K"
        assert doc.filing_date == date(2024, 1, 15)
        assert doc.period_of_report == date(2023, 9, 30)

    def test_filing_files_valid(self):
        """Test valid FilingFiles model creation."""
        file_info = FilingFiles(
            sequence=1,
            description="Annual Report",
            document_name="aapl-20240930.htm",
            document_type="10-K",
            file_size_bytes=1024000,
            url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm"
        )
        assert file_info.sequence == 1
        assert file_info.description == "Annual Report"
        assert file_info.document_name == "aapl-20240930.htm"
        assert file_info.file_size_bytes == 1024000

    def test_filing_files_optional_fields(self):
        """Test FilingFiles with only required fields."""
        file_info = FilingFiles(
            url="https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm"
        )
        assert file_info.sequence is None
        assert file_info.description is None
        assert file_info.document_name is None
        assert file_info.document_type is None
        assert file_info.file_size_bytes is None
        assert str(file_info.url) == "https://www.sec.gov/Archives/edgar/data/320193/000032019324000123/aapl-20240930.htm"

    def test_filing_files_invalid_url(self):
        """Test FilingFiles with invalid URL."""
        with pytest.raises(ValidationError):
            FilingFiles(url="not-a-valid-url")