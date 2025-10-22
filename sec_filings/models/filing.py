# FilingDocumentLink and related models
from typing import Optional, List
from datetime import date, datetime
from pydantic import BaseModel, Field, HttpUrl


class FilingDocument(BaseModel):
    form_description: str = Field(..., description="Description of the SEC form type, e.g., '10-K Filing'")
    form_type: str = Field(..., description="SEC form type, e.g., '10-K', '8-K'")
    filing_date: date = Field(..., description="Date the filing was accepted by the SEC")
    period_of_report: date = Field(..., description="Date the filing was filed, typically the end of the reporting period")


class FilingFiles(BaseModel):
    sequence: Optional[int] = Field(None, description="Row sequence number shown on the Documents page")
    description: Optional[str] = Field(None, description="Document description from the Documents table")
    document_name: Optional[str] = Field(None, description="File name shown in the Documents table")
    document_type: Optional[str] = Field(None, description="EDGAR document type, e.g., '10-K', 'EX-99', 'GRAPHIC'")
    file_size_bytes: Optional[int] = Field(None, description="File size in bytes parsed from the table")
    url: HttpUrl = Field(..., description="Primary link to the document resource")


class FilingDetail(BaseModel):
    form_type: str = Field(..., description="SEC form type, e.g., '10-K', '8-K'")
    filing_date: date = Field(..., description="Date the filing was accepted by the SEC")
    filing_url: HttpUrl = Field(..., description="URL to the SEC 'Documents' page for this filing, if available")
    accession_number: Optional[str] = Field(None, description="SEC accession number, e.g., '0000320193-24-000123'")
    description: Optional[str] = Field(None, description="Short description of the filing")
    last_updated: Optional[datetime] = Field(None, description="Date and time the filing was last updated on the SEC website")
