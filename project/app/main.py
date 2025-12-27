from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import os
import time
import uuid
from datetime import datetime
from typing import Optional
import aiofiles

from app.ocr_processor import OCRProcessor
from app.validator import DataValidator
from app.database import db
from app.models import (
    FormUploadResponse,
    OCRResult,
    FormListResponse,
    HealthCheck,
    ErrorResponse
)
from app.config import get_settings

settings = get_settings()

app = FastAPI(
    title="OCR Form Processing Service",
    description="Real-time OCR-based form processing with validation",
    version="1.0.0"
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

ocr_processor = OCRProcessor()
validator = DataValidator()

os.makedirs(settings.upload_dir, exist_ok=True)
os.makedirs(settings.output_dir, exist_ok=True)


@app.get("/", tags=["Health"])
async def root():
    return {
        "message": "OCR Form Processing Service",
        "version": "1.0.0",
        "status": "active"
    }


@app.get("/health", response_model=HealthCheck, tags=["Health"])
async def health_check():
    try:
        import pytesseract
        pytesseract.get_tesseract_version()
        ocr_available = True
    except:
        ocr_available = False

    return HealthCheck(
        status="healthy",
        timestamp=datetime.utcnow().isoformat(),
        version="1.0.0",
        ocr_available=ocr_available
    )


@app.post("/api/upload", response_model=FormUploadResponse, tags=["Forms"])
async def upload_form(
    file: UploadFile = File(...),
    form_type: Optional[str] = Query(None, description="Type of form being uploaded")
):
    if not file.filename:
        raise HTTPException(status_code=400, detail="No file provided")

    allowed_extensions = {'.jpg', '.jpeg', '.png', '.tiff', '.bmp', '.pdf'}
    file_ext = os.path.splitext(file.filename)[1].lower()

    if file_ext not in allowed_extensions:
        raise HTTPException(
            status_code=400,
            detail=f"Invalid file type. Allowed: {', '.join(allowed_extensions)}"
        )

    form_id = str(uuid.uuid4())
    file_path = os.path.join(settings.upload_dir, f"{form_id}{file_ext}")

    try:
        async with aiofiles.open(file_path, 'wb') as f:
            content = await file.read()

            if len(content) > settings.max_file_size:
                raise HTTPException(
                    status_code=400,
                    detail=f"File too large. Max size: {settings.max_file_size / (1024*1024)}MB"
                )

            await f.write(content)

        start_time = time.time()

        ocr_result = ocr_processor.process_form(file_path, form_type)

        if ocr_result['status'] == 'success' and 'extracted_fields' in ocr_result:
            validation_results = validator.validate_all_fields(ocr_result['extracted_fields'])
            validation_summary = validator.get_validation_summary(validation_results)

            ocr_result['validation_results'] = validation_results
            ocr_result['validation_summary'] = validation_summary

        processing_time = time.time() - start_time

        ocr_result['form_id'] = form_id
        ocr_result['created_at'] = datetime.utcnow().isoformat()

        await db.save_form_result(form_id, ocr_result)

        return FormUploadResponse(
            form_id=form_id,
            status="success",
            message="Form processed successfully",
            processing_time=processing_time
        )

    except Exception as e:
        if os.path.exists(file_path):
            os.remove(file_path)

        raise HTTPException(status_code=500, detail=f"Processing error: {str(e)}")


@app.get("/api/forms/{form_id}", response_model=OCRResult, tags=["Forms"])
async def get_form_result(form_id: str):
    result = await db.get_form_result(form_id)

    if not result:
        raise HTTPException(status_code=404, detail="Form not found")

    return OCRResult(**result)


@app.get("/api/forms", response_model=FormListResponse, tags=["Forms"])
async def list_forms(
    page: int = Query(1, ge=1, description="Page number"),
    page_size: int = Query(10, ge=1, le=100, description="Items per page")
):
    forms = await db.list_form_results(page, page_size)
    total = await db.get_total_forms()

    return FormListResponse(
        forms=forms,
        total=total,
        page=page,
        page_size=page_size
    )


@app.post("/api/validate", tags=["Validation"])
async def validate_fields(fields: dict):
    try:
        validation_results = validator.validate_all_fields(fields)
        validation_summary = validator.get_validation_summary(validation_results)

        return {
            "validation_results": validation_results,
            "validation_summary": validation_summary
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Validation error: {str(e)}")


@app.get("/api/stats", tags=["Statistics"])
async def get_statistics():
    total_forms = await db.get_total_forms()

    return {
        "total_forms_processed": total_forms,
        "database_connected": db.is_connected(),
        "timestamp": datetime.utcnow().isoformat()
    }


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    return JSONResponse(
        status_code=500,
        content=ErrorResponse(
            error="Internal server error",
            detail=str(exc),
            timestamp=datetime.utcnow().isoformat()
        ).dict()
    )


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
