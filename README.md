# SEC Filings API

A FastAPI-based REST API for accessing and searching SEC (Securities and Exchange Commission) filings and company information. This API provides structured access to SEC EDGAR data with intelligent parsing using DSPy for enhanced data extraction.

## Features

- **Company Search**: Search and retrieve company information by ticker, CIK, or name
- **SEC Filings**: Access detailed filing information for any company
- **Filing Documents**: Retrieve specific documents and files from SEC filings
- **Rate Limiting**: Built-in rate limiting to comply with SEC API guidelines
- **Caching**: Intelligent caching for improved performance
- **AI-Powered Parsing**: Uses DSPy for intelligent extraction of structured data from SEC feeds

## API Endpoints

### Companies

#### Get All Companies
```
GET /v1/company
```
Returns a list of all companies with their CIK, ticker, and name information.

#### Search Companies
```
GET /v1/company/search?ticker={ticker}&cik={cik}&name={name}
```
Search for companies using optional query parameters:
- `ticker` (optional): Stock ticker symbol
- `cik` (optional): Central Index Key
- `name` (optional): Company name (partial match)

#### Get Company by Identifier
```
GET /v1/company/{identifier}
```
Retrieve a specific company by ticker symbol or CIK number.

### Filings

#### Get Company Filings
```
GET /v1/filings?cik={cik}&count={count}&type={form_type}&dateb={date}
```
Retrieve SEC filings for a specific company:
- `cik` (required): Company CIK number
- `count` (optional): Maximum number of filings to return (1-100, default: 100)
- `type` (optional): SEC form type filter (e.g., "10-K", "8-K")
- `dateb` (optional): Only filings before this date (YYYYMMDD format)

#### Get Filing Documents
```
GET /v1/filings/{cik}/{accession_number}/
```
Retrieve detailed document information for a specific filing:
- `cik`: Company CIK number
- `accession_number`: SEC accession number for the filing

## Installation & Setup

### Prerequisites

- Python 3.13 or higher
- UV package manager (recommended) or pip

### 1. Clone the Repository

```bash
git clone <repository-url>
cd sec-filings-api
```

### 2. Install Dependencies

Using UV (recommended):
```bash
uv sync
```

Using pip:
```bash
pip install -e .
```

### 3. Environment Configuration

Create a `.env` file in the project root:

```env
DSPY_MODEL=your_dspy_model_name
GEMINI_API_KEY=your_gemini_api_key
```

Required environment variables:
- `DSPY_MODEL`: The DSPy model to use for data extraction
- `GEMINI_API_KEY`: Your Google Gemini API key for AI-powered parsing

### 4. Run the Application

#### Development Server
```bash
python -m sec_filings.main
```

#### Using Uvicorn directly
```bash
uvicorn sec_filings.main:app --host 0.0.0.0 --port 8000 --reload
```

The API will be available at `http://localhost:8000`

## Usage Examples

### Get Company Information
```bash
# Search for Apple Inc.
curl "http://localhost:8000/v1/company/search?ticker=AAPL"

# Get company by CIK
curl "http://localhost:8000/v1/company/320193"
```

### Get SEC Filings
```bash
# Get recent 10-K filings for Apple
curl "http://localhost:8000/v1/filings?cik=320193&type=10-K&count=5"

# Get all filings before a specific date
curl "http://localhost:8000/v1/filings?cik=320193&dateb=20240101"
```

### Get Filing Documents
```bash
# Get documents for a specific filing
curl "http://localhost:8000/v1/filings/320193/0000320193-24-000123/"
```

## API Documentation

Once the server is running, you can access:
- **Interactive API Documentation**: `http://localhost:8000/docs`
- **ReDoc Documentation**: `http://localhost:8000/redoc`
- **OpenAPI Schema**: `http://localhost:8000/openapi.json`

## Data Models

### CompanyBasic
- `cik`: Central Index Key (CIK) number
- `ticker`: Stock ticker symbol
- `name`: Company name/title

### CompanyDetail
Extends CompanyBasic with additional fields:
- `sic_code`: Standard Industrial Classification code
- `business_address`: Company's business address
- `state_location`: State where company is located
- `fiscal_year_end`: Fiscal year end date
- And more...

### FilingDetail
- `form_type`: SEC form type (e.g., "10-K", "8-K")
- `filing_date`: Date the filing was accepted by the SEC
- `filing_url`: URL to the SEC filing page
- `accession_number`: SEC accession number
- `description`: Filing description

### FilingDocument & FilingFiles
Detailed information about specific documents within a filing, including file sizes, types, and download URLs.

## Rate Limiting

The API implements rate limiting to comply with SEC guidelines:
- Maximum 30 requests per 60-second window per IP address
- Rate limits are enforced on filing endpoints that access SEC data

## Caching

- Company data is cached in memory for improved performance
- Filing data is cached for 5 minutes (300 seconds) to balance freshness and performance
- Cache is automatically refreshed when expired

## Development

### Project Structure
```
sec_filings/
├── api/v1/           # API route definitions
├── core/             # Core configuration
├── models/           # Pydantic data models
├── services/         # Business logic services
└── main.py          # FastAPI application entry point
```

### Running Tests
```bash
# Run tests (when available)
python -m pytest tests/
```

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests if applicable
5. Submit a pull request

## License

MIT License

Copyright (c) 2025

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## Disclaimer

This API is for educational and research purposes. Users are responsible for complying with SEC terms of service and rate limiting guidelines when accessing SEC data. The authors are not responsible for any misuse of this software or violations of SEC policies.

## Support

For questions, issues, or contributions, please open an issue on the project repository.