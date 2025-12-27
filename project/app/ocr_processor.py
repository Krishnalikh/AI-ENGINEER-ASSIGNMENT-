import cv2
import numpy as np
import pytesseract
from PIL import Image
from typing import Dict, List, Tuple, Optional
import re


class OCRProcessor:
    def __init__(self):
        self.tesseract_config = r'--oem 3 --psm 6'

    def preprocess_image(self, image_path: str) -> np.ndarray:
        img = cv2.imread(image_path)
        if img is None:
            raise ValueError(f"Could not read image from {image_path}")

        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        denoised = cv2.fastNlMeansDenoising(gray, None, 10, 7, 21)

        clahe = cv2.createCLAHE(clipLimit=2.0, tileGridSize=(8, 8))
        enhanced = clahe.apply(denoised)

        _, binary = cv2.threshold(enhanced, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)

        kernel = np.ones((1, 1), np.uint8)
        processed = cv2.morphologyEx(binary, cv2.MORPH_CLOSE, kernel)

        return processed

    def extract_text(self, image_path: str) -> str:
        processed_img = self.preprocess_image(image_path)

        pil_img = Image.fromarray(processed_img)
        text = pytesseract.image_to_string(pil_img, config=self.tesseract_config)

        return text.strip()

    def extract_with_boxes(self, image_path: str) -> List[Dict]:
        processed_img = self.preprocess_image(image_path)
        pil_img = Image.fromarray(processed_img)

        data = pytesseract.image_to_data(pil_img, config=self.tesseract_config, output_type=pytesseract.Output.DICT)

        boxes = []
        n_boxes = len(data['text'])

        for i in range(n_boxes):
            if int(data['conf'][i]) > 30:
                text = data['text'][i].strip()
                if text:
                    boxes.append({
                        'text': text,
                        'confidence': data['conf'][i],
                        'left': data['left'][i],
                        'top': data['top'][i],
                        'width': data['width'][i],
                        'height': data['height'][i]
                    })

        return boxes

    def detect_form_fields(self, image_path: str) -> Dict[str, any]:
        text = self.extract_text(image_path)
        boxes = self.extract_with_boxes(image_path)

        fields = {
            'raw_text': text,
            'detected_boxes': len(boxes),
            'fields': self._identify_fields(text, boxes)
        }

        return fields

    def _identify_fields(self, text: str, boxes: List[Dict]) -> Dict[str, any]:
        fields = {}
        lines = text.split('\n')

        field_patterns = {
            'name': r'(?:name|nama|full\s*name)[:\s]*([A-Za-z\s]+)',
            'email': r'(?:email|e-mail)[:\s]*([a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,})',
            'phone': r'(?:phone|tel|mobile|contact)[:\s]*([+]?[\d\s\-()]{10,})',
            'date': r'(?:date|dob|birth)[:\s]*(\d{1,2}[/-]\d{1,2}[/-]\d{2,4})',
            'address': r'(?:address|alamat)[:\s]*([A-Za-z0-9\s,.-]+)',
            'id_number': r'(?:id|identity|nik|ktp)[:\s]*(\d+)',
            'gender': r'(?:gender|sex|jenis\s*kelamin)[:\s]*(male|female|m|f|laki|perempuan)',
            'nationality': r'(?:nationality|citizen|kewarganegaraan)[:\s]*([A-Za-z\s]+)',
            'occupation': r'(?:occupation|profession|pekerjaan)[:\s]*([A-Za-z\s]+)',
            'marital_status': r'(?:marital|status)[:\s]*(single|married|divorced|widowed)',
        }

        for field_name, pattern in field_patterns.items():
            match = re.search(pattern, text, re.IGNORECASE | re.MULTILINE)
            if match:
                fields[field_name] = {
                    'value': match.group(1).strip(),
                    'confidence': 'high',
                    'matched_pattern': field_name
                }

        for box in boxes:
            box_text = box['text'].lower()
            if any(keyword in box_text for keyword in ['checkbox', 'check', '☐', '☑', '✓']):
                fields.setdefault('checkboxes', []).append({
                    'text': box['text'],
                    'position': (box['left'], box['top']),
                    'confidence': box['confidence']
                })

        return fields

    def extract_table_data(self, image_path: str) -> List[List[str]]:
        img = cv2.imread(image_path)
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)

        edges = cv2.Canny(gray, 50, 150, apertureSize=3)

        lines = cv2.HoughLinesP(edges, 1, np.pi/180, threshold=100, minLineLength=100, maxLineGap=10)

        if lines is not None:
            horizontal_lines = []
            vertical_lines = []

            for line in lines:
                x1, y1, x2, y2 = line[0]
                if abs(y2 - y1) < 10:
                    horizontal_lines.append((y1, x1, x2))
                elif abs(x2 - x1) < 10:
                    vertical_lines.append((x1, y1, y2))

            horizontal_lines.sort()
            vertical_lines.sort()

        boxes = self.extract_with_boxes(image_path)

        table_data = []
        if boxes:
            boxes_sorted = sorted(boxes, key=lambda x: (x['top'], x['left']))

            current_row = []
            last_top = boxes_sorted[0]['top'] if boxes_sorted else 0

            for box in boxes_sorted:
                if abs(box['top'] - last_top) > 20:
                    if current_row:
                        table_data.append(current_row)
                    current_row = [box['text']]
                    last_top = box['top']
                else:
                    current_row.append(box['text'])

            if current_row:
                table_data.append(current_row)

        return table_data

    def process_form(self, image_path: str, form_type: Optional[str] = None) -> Dict:
        try:
            fields = self.detect_form_fields(image_path)
            table_data = self.extract_table_data(image_path)

            result = {
                'status': 'success',
                'form_type': form_type or 'generic',
                'extracted_fields': fields['fields'],
                'raw_text': fields['raw_text'],
                'detected_boxes': fields['detected_boxes'],
                'table_data': table_data,
                'metadata': {
                    'processor': 'Tesseract OCR',
                    'preprocessing': 'Applied'
                }
            }

            return result

        except Exception as e:
            return {
                'status': 'error',
                'error': str(e),
                'form_type': form_type
            }
