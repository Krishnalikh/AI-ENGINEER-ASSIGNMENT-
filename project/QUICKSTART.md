# Quick Start Guide

Get up and running in 5 minutes!

## Prerequisites

- Docker and Docker Compose installed
- OR Python 3.11+ and Tesseract OCR

## Method 1: Docker (Fastest)

```bash
# 1. Copy environment file
cp .env.example .env

# 2. Deploy
chmod +x deploy.sh
./deploy.sh

# 3. Open your browser
# http://localhost:8000/docs
```

That's it! The API is now running.

## Method 2: Local Python

```bash
# 1. Run setup
chmod +x local_setup.sh
./local_setup.sh

# 2. Activate environment
source venv/bin/activate

# 3. Start server
uvicorn app.main:app --reload

# 4. Open your browser
# http://localhost:8000/docs
```

## Test the API

### Using cURL

```bash
# Health check
curl http://localhost:8000/health

# Upload a form (replace with your image path)
curl -X POST "http://localhost:8000/api/upload" \
  -F "file=@your_form.jpg"

# Get results (use form_id from upload response)
curl http://localhost:8000/api/forms/YOUR_FORM_ID
```

### Using the Test Script

```bash
python test_api.py
```

### Using the Interactive Docs

1. Go to http://localhost:8000/docs
2. Click on any endpoint
3. Click "Try it out"
4. Fill in parameters
5. Click "Execute"

## Sample API Call

```python
import requests

# Upload form
files = {'file': open('form.jpg', 'rb')}
response = requests.post('http://localhost:8000/api/upload', files=files)
form_id = response.json()['form_id']

# Get results
result = requests.get(f'http://localhost:8000/api/forms/{form_id}')
print(result.json())
```

## What to Try

1. **Upload a form** - Try uploading an image with text
2. **Check results** - See extracted fields and validation
3. **Test validation** - Use the `/api/validate` endpoint
4. **View statistics** - Check `/api/stats`

## Create a Test Form

Create a simple text file or image with:

```
Name: John Smith
Email: john@example.com
Phone: +1-555-123-4567
Date: 01/15/1990
```

Convert to image using any tool and upload!

## Troubleshooting

**Port already in use:**
```bash
# Change port in docker-compose.yml
ports:
  - "8001:8000"  # Change first number
```

**Tesseract not found:**
```bash
# Ubuntu/Debian
sudo apt-get install tesseract-ocr

# macOS
brew install tesseract
```

**Permission denied:**
```bash
chmod +x deploy.sh local_setup.sh
```

## Next Steps

- Read [README.md](README.md) for full documentation
- Check [API_DOCUMENTATION.md](API_DOCUMENTATION.md) for API reference
- Review [ARCHITECTURE.md](ARCHITECTURE.md) for system design
- See [SUBMISSION_GUIDE.md](SUBMISSION_GUIDE.md) for job submission tips

## Need Help?

- Check `/health` endpoint to verify service status
- Check logs: `docker-compose logs -f`
- Review documentation files
- Ensure all prerequisites are installed

Happy testing!
