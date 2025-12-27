# System Architecture

## Overview

The OCR Form Processing Service is built using a modular, microservices-inspired architecture with clear separation of concerns.

## Architecture Diagram

```
┌─────────────────┐
│   Client App    │
│  (Web/Mobile)   │
└────────┬────────┘
         │
         ▼
┌─────────────────┐
│   FastAPI       │
│   Endpoints     │
└────────┬────────┘
         │
    ┌────┴────┐
    │         │
    ▼         ▼
┌──────┐  ┌──────────┐
│ OCR  │  │Validator │
│Module│  │  Module  │
└──┬───┘  └────┬─────┘
   │           │
   └─────┬─────┘
         ▼
   ┌──────────┐
   │ Database │
   │(Supabase)│
   └──────────┘
```

## Core Components

### 1. API Layer (`app/main.py`)

**Responsibilities:**
- HTTP request handling
- Request validation
- Response formatting
- Error handling
- CORS management

**Key Endpoints:**
- `POST /api/upload` - Form upload and processing
- `GET /api/forms/{id}` - Retrieve results
- `GET /api/forms` - List all forms
- `POST /api/validate` - Field validation
- `GET /health` - Health check
- `GET /api/stats` - Statistics

**Technologies:**
- FastAPI framework
- Pydantic for validation
- Async I/O operations

### 2. OCR Processing Module (`app/ocr_processor.py`)

**Responsibilities:**
- Image preprocessing
- Text extraction
- Field detection
- Table recognition
- Bounding box analysis

**Processing Pipeline:**

```
Input Image
    ↓
Preprocessing
├─ Grayscale conversion
├─ Noise reduction
├─ Contrast enhancement
└─ Binarization
    ↓
OCR Extraction
├─ Text extraction
├─ Confidence scoring
└─ Bounding box detection
    ↓
Field Detection
├─ Pattern matching
├─ Regex identification
└─ Position analysis
    ↓
Table Extraction
├─ Line detection
├─ Cell identification
└─ Data structuring
    ↓
Output
```

**Technologies:**
- Tesseract OCR
- OpenCV
- NumPy
- Pillow

### 3. Validation Module (`app/validator.py`)

**Responsibilities:**
- Field format validation
- Data type verification
- ML-based classification
- Confidence scoring

**Validation Layers:**

```
Input Field
    ↓
Regex Validation
├─ Pattern matching
├─ Format verification
└─ Basic validation
    ↓
ML Classification
├─ TF-IDF vectorization
├─ Naive Bayes classification
└─ Confidence calculation
    ↓
Business Rules
├─ Range checking
├─ Cross-field validation
└─ Domain-specific rules
    ↓
Validation Result
```

**Technologies:**
- scikit-learn
- Regular expressions
- Custom validation rules

### 4. Database Layer (`app/database.py`)

**Responsibilities:**
- Data persistence
- Query operations
- Result caching
- Transaction management

**Schema:**

```sql
form_results
├─ id (uuid, PK)
├─ form_id (text, unique)
├─ status (text)
├─ form_type (text)
├─ extracted_fields (jsonb)
├─ raw_text (text)
├─ detected_boxes (integer)
├─ table_data (jsonb)
├─ validation_results (jsonb)
├─ validation_summary (jsonb)
├─ metadata (jsonb)
├─ created_at (timestamptz)
└─ updated_at (timestamptz)
```

**Technologies:**
- Supabase (PostgreSQL)
- Row Level Security
- JSON/JSONB storage

## Data Flow

### Upload and Processing Flow

```
1. Client uploads form image
   ↓
2. FastAPI receives and validates file
   ↓
3. File saved to disk with unique ID
   ↓
4. OCR Processor extracts text and fields
   ↓
5. Validator checks each field
   ↓
6. Results saved to database
   ↓
7. Response returned to client
   ↓
8. Client can retrieve full results
```

### Validation Flow

```
Extracted Field
    ↓
Field Type Detection
    ↓
├─ Known Type?
│   ├─ Yes → Apply specific validation
│   └─ No → ML classification
    ↓
Apply Validation Rules
    ↓
Calculate Confidence
    ↓
Return Result
```

## Design Patterns

### 1. Dependency Injection
- Configuration management via `get_settings()`
- Database client as singleton
- Processor instances injected at startup

### 2. Repository Pattern
- Database operations abstracted in `database.py`
- Clean separation between business logic and data access

### 3. Strategy Pattern
- Multiple validation strategies (regex, ML, custom)
- Pluggable OCR engines

### 4. Factory Pattern
- Dynamic validator selection based on field type

## Security Architecture

### Input Security
```
User Input
    ↓
File Type Validation
    ↓
File Size Check
    ↓
Virus Scanning (optional)
    ↓
Sanitization
    ↓
Processing
```

### Data Security
- Row Level Security (RLS) on database
- No sensitive data in logs
- Secure file storage
- HTTPS in production

### API Security
- Rate limiting (production)
- JWT authentication (production)
- CORS configuration
- Input validation

## Scalability Considerations

### Horizontal Scaling
```
Load Balancer
    ├─ API Instance 1
    ├─ API Instance 2
    └─ API Instance N
         ↓
    Shared Database
```

### Performance Optimization
- Async I/O for non-blocking operations
- Image preprocessing optimization
- Database query optimization
- Result caching
- CDN for static assets

### Resource Management
- File cleanup after processing
- Memory-efficient image processing
- Connection pooling
- Request timeout handling

## Deployment Architecture

### Docker Deployment
```
Docker Host
├─ OCR API Container
│  ├─ FastAPI Application
│  ├─ Tesseract OCR
│  └─ Python Dependencies
│
├─ Volume Mounts
│  ├─ uploads/
│  └─ outputs/
│
└─ External Services
   └─ Supabase Database
```

### Cloud Deployment Options

**AWS:**
- Lambda for serverless
- ECS for containers
- S3 for file storage
- RDS for database (or Supabase)

**Azure:**
- Azure Functions
- Container Instances
- Blob Storage
- Azure Database

**GCP:**
- Cloud Run
- Cloud Storage
- Cloud SQL

## Monitoring and Observability

### Metrics
- Request count
- Processing time
- Error rate
- OCR accuracy
- Validation pass rate

### Logging
- Structured logging
- Error tracking
- Performance metrics
- Audit trail

### Health Checks
- OCR engine availability
- Database connectivity
- Disk space
- Memory usage

## Error Handling Strategy

```
Error Occurs
    ↓
Error Classification
├─ User Error (4xx)
├─ Server Error (5xx)
└─ External Service Error
    ↓
Error Logging
    ↓
User-Friendly Response
    ↓
Optional: Retry Logic
```

## Future Enhancements

### Planned Features
1. Asynchronous processing with job queue
2. Real-time processing with WebSockets
3. Distributed processing
4. Advanced caching layer
5. GraphQL API
6. gRPC for internal services

### Technology Additions
- Redis for caching
- RabbitMQ/Celery for job queue
- Elasticsearch for full-text search
- Prometheus for metrics
- Grafana for dashboards

## Code Organization Best Practices

### Module Responsibilities
- `main.py` - API endpoints only
- `ocr_processor.py` - OCR logic only
- `validator.py` - Validation logic only
- `database.py` - Database operations only
- `models.py` - Data models only
- `config.py` - Configuration only

### Testing Strategy
- Unit tests for each module
- Integration tests for API endpoints
- End-to-end tests for complete flows
- Performance tests for scalability

## Conclusion

This architecture provides:
- **Modularity**: Easy to maintain and extend
- **Scalability**: Horizontal and vertical scaling
- **Reliability**: Error handling and recovery
- **Performance**: Optimized processing pipeline
- **Security**: Multiple security layers
- **Maintainability**: Clear code organization
