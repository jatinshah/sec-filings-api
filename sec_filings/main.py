import uvicorn

from fastapi import FastAPI 
from sec_filings.core.config import settings
from sec_filings.api.v1.routes_companies import router as companies_router
from sec_filings.api.v1.routes_filings import router as filings_router

app = FastAPI(title=settings.PROJECT_NAME)

# Include the filings router
app.include_router(companies_router, prefix="/v1", tags=["companies"])
app.include_router(filings_router, prefix="/v1", tags=["filings"])

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8000)
