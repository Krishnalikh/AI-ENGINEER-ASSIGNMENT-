from pydantic import BaseModel, Field
from typing import Dict, List, Optional, Any
from datetime import datetime


class FormUploadResponse(BaseModel):
    form_id: str
    status: str
    message: str
    processing_time: float


class OCRResult(BaseModel):
    form_id: str
    status: str
    form_type: str
    extracted_fields: Dict[str, Any]
    raw_text: str
    detected_boxes: int
    table_data: List[List[str]]
    validation_results: Optional[Dict[str, Any]] = None
    validation_summary: Optional[Dict[str, Any]] = None
    metadata: Dict[str, Any]
    created_at: str


class ValidationResult(BaseModel):
    field_name: str
    value: str
    is_valid: bool
    validation_message: str
    confidence: float


class FormListResponse(BaseModel):
    forms: List[Dict[str, Any]]
    total: int
    page: int
    page_size: int


class HealthCheck(BaseModel):
    status: str
    timestamp: str
    version: str
    ocr_available: bool


class ErrorResponse(BaseModel):
    error: str
    detail: Optional[str] = None
    timestamp: str
