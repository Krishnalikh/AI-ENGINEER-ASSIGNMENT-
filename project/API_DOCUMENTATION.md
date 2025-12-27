# OCR Form Processing API Documentation

## Base URL
```
http://localhost:8000
```

## Authentication
Currently, the API is open for testing. In production, implement JWT-based authentication.

## Endpoints

### 1. Health Check
**GET** `/health`

Check if the service is running and OCR is available.

**Response:**
```json
{
  "status": "healthy",
  "timestamp": "2024-01-15T10:30:45.123456",
  "version": "1.0.0",
  "ocr_available": true
}
```

### 2. Upload Form
**POST** `/api/upload`

Upload a form image for OCR processing and validation.

**Parameters:**
- `file` (required): Form image file (JPEG, PNG, TIFF, BMP, PDF)
- `form_type` (optional): Type of form (e.g., "application", "invoice")

**Request:**
```bash
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@form.jpg" \
  -F "form_type=application"
```

**Response:**
```json
{
  "form_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "success",
  "message": "Form processed successfully",
  "processing_time": 2.45
}
```

### 3. Get Form Result
**GET** `/api/forms/{form_id}`

Retrieve the OCR and validation results for a specific form.

**Request:**
```bash
curl "http://localhost:8000/api/forms/a1b2c3d4-e5f6-7890-abcd-ef1234567890"
```

**Response:**
```json
{
  "form_id": "a1b2c3d4-e5f6-7890-abcd-ef1234567890",
  "status": "success",
  "form_type": "application",
  "extracted_fields": {
    "name": {
      "value": "John Smith",
      "confidence": "high"
    }
  },
  "validation_results": { ... },
  "validation_summary": {
    "total_fields": 9,
    "valid_fields": 9,
    "validation_rate": 1.0
  }
}
```

### 4. List Forms
**GET** `/api/forms`

List all processed forms with pagination.

**Parameters:**
- `page` (optional, default: 1): Page number
- `page_size` (optional, default: 10): Items per page

**Request:**
```bash
curl "http://localhost:8000/api/forms?page=1&page_size=10"
```

**Response:**
```json
{
  "forms": [ ... ],
  "total": 25,
  "page": 1,
  "page_size": 10
}
```

### 5. Validate Fields
**POST** `/api/validate`

Validate field values without processing an entire form.

**Request:**
```bash
curl -X POST "http://localhost:8000/api/validate" \
  -H "Content-Type: application/json" \
  -d '{
    "name": {"value": "John Smith"},
    "email": {"value": "john@example.com"}
  }'
```

**Response:**
```json
{
  "validation_results": {
    "name": {
      "value": "John Smith",
      "is_valid": true,
      "confidence": 0.95
    }
  },
  "validation_summary": {
    "total_fields": 2,
    "valid_fields": 2,
    "validation_rate": 1.0
  }
}
```

### 6. Get Statistics
**GET** `/api/stats`

Get processing statistics.

**Response:**
```json
{
  "total_forms_processed": 150,
  "database_connected": true,
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

## Error Responses

All endpoints return error responses in this format:

```json
{
  "error": "Error type",
  "detail": "Detailed error message",
  "timestamp": "2024-01-15T10:30:45.123456"
}
```

### Common HTTP Status Codes
- `200`: Success
- `400`: Bad Request (invalid input)
- `404`: Not Found
- `500`: Internal Server Error

## Field Types

The OCR processor can detect and validate the following field types:

- **name**: Person's full name
- **email**: Email address
- **phone**: Phone number (various formats)
- **date**: Date (MM/DD/YYYY, DD/MM/YYYY, YYYY-MM-DD)
- **address**: Street address
- **id_number**: ID/identification number
- **gender**: Gender (Male/Female/Other)
- **nationality**: Nationality/citizenship
- **occupation**: Job title/profession
- **marital_status**: Marital status

## Validation Confidence Levels

- `0.9 - 1.0`: High confidence (green)
- `0.7 - 0.9`: Medium confidence (yellow)
- `0.0 - 0.7`: Low confidence (red)

## Rate Limits

Currently no rate limits for testing. In production, implement:
- 100 requests per minute per IP
- 1000 requests per day per API key

## Interactive Documentation

Visit `http://localhost:8000/docs` for interactive Swagger UI documentation.
