# Sample Forms and Outputs

This directory contains sample forms and their corresponding JSON outputs for testing the OCR Form Processing Service.

## Sample Forms

To test the system, you can create sample forms with the following content:

### Sample Form 1: Application Form
Create a simple form image with the following fields:
```
APPLICATION FORM

Name: John Michael Smith
Email: john.smith@example.com
Phone: +1-555-123-4567
Date of Birth: 01/15/1990
Address: 123 Main Street, New York, NY 10001
ID Number: 123456789
Gender: Male
Nationality: American
Occupation: Software Engineer
```

### Sample Form 2: Registration Form
```
REGISTRATION FORM

Full Name: Jane Elizabeth Doe
Email Address: jane.doe@company.com
Contact Number: (555) 987-6543
Date: 12/25/2023
Street Address: 456 Oak Avenue, Apt 2B
City: Los Angeles
State: CA
Zip Code: 90001
```

### Sample Form 3: Survey Form
```
CUSTOMER SURVEY

Name: Robert Johnson
Email: robert.j@email.com
Phone: 555-1234
Date: 03/20/2024
Feedback: Excellent service!
Rating: 5/5
```

## Creating Test Images

You can create test form images using:
1. Microsoft Word/Google Docs - Type the form and save as PDF or export as image
2. Online form generators
3. Scan actual paper forms
4. Take photos of printed forms

## Expected Output Format

All processed forms will return JSON in the format shown in `sample_output_1.json`, including:
- Extracted fields with confidence scores
- Validation results
- Raw OCR text
- Table data (if applicable)
- Validation summary
- Metadata

## Testing

Place your test images in this directory and run:
```bash
python test_api.py
```

The test script will automatically process any images found here.
