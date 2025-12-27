import requests
import json
import os


API_BASE_URL = "http://localhost:8000"


def test_health_check():
    print("Testing health check endpoint...")
    response = requests.get(f"{API_BASE_URL}/health")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_upload_form(file_path: str):
    print(f"Testing form upload with file: {file_path}")

    if not os.path.exists(file_path):
        print(f"Error: File not found at {file_path}")
        return None

    with open(file_path, 'rb') as f:
        files = {'file': (os.path.basename(file_path), f, 'image/jpeg')}
        response = requests.post(f"{API_BASE_URL}/api/upload", files=files)

    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()

    if response.status_code == 200:
        return response.json().get('form_id')
    return None


def test_get_form_result(form_id: str):
    print(f"Testing get form result for ID: {form_id}")
    response = requests.get(f"{API_BASE_URL}/api/forms/{form_id}")
    print(f"Status: {response.status_code}")

    if response.status_code == 200:
        result = response.json()
        print("Extracted Fields:")
        print(json.dumps(result.get('extracted_fields'), indent=2))
        print("\nValidation Summary:")
        print(json.dumps(result.get('validation_summary'), indent=2))
    else:
        print(f"Response: {response.text}")
    print()


def test_list_forms():
    print("Testing list forms endpoint...")
    response = requests.get(f"{API_BASE_URL}/api/forms?page=1&page_size=5")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_validate_fields():
    print("Testing validate fields endpoint...")

    test_data = {
        "name": {"value": "John Smith"},
        "email": {"value": "john@example.com"},
        "phone": {"value": "+1-555-123-4567"},
        "date": {"value": "01/15/1990"}
    }

    response = requests.post(
        f"{API_BASE_URL}/api/validate",
        json=test_data
    )

    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


def test_statistics():
    print("Testing statistics endpoint...")
    response = requests.get(f"{API_BASE_URL}/api/stats")
    print(f"Status: {response.status_code}")
    print(f"Response: {json.dumps(response.json(), indent=2)}")
    print()


if __name__ == "__main__":
    print("=" * 50)
    print("OCR Form Processing API Test Suite")
    print("=" * 50)
    print()

    test_health_check()

    test_validate_fields()

    test_statistics()

    sample_form_path = "samples/sample_form_1.jpg"
    if os.path.exists(sample_form_path):
        form_id = test_upload_form(sample_form_path)

        if form_id:
            import time
            time.sleep(1)
            test_get_form_result(form_id)

        test_list_forms()
    else:
        print(f"⚠️  Sample form not found at {sample_form_path}")
        print("Place a sample form image in the samples directory to test upload")

    print("=" * 50)
    print("Test suite complete!")
    print("=" * 50)
