import re
from typing import Dict, List, Tuple, Optional
from datetime import datetime
import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.naive_bayes import MultinomialNB
import pickle
import os


class DataValidator:
    def __init__(self):
        self.validation_patterns = {
            'email': r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$',
            'phone': r'^[+]?[\d\s\-()]{10,}$',
            'date': r'^\d{1,2}[/-]\d{1,2}[/-]\d{2,4}$',
            'id_number': r'^\d{10,}$',
            'postal_code': r'^\d{5,6}$',
            'ssn': r'^\d{3}-\d{2}-\d{4}$',
            'url': r'^https?://[^\s]+$',
            'credit_card': r'^\d{4}[\s-]?\d{4}[\s-]?\d{4}[\s-]?\d{4}$',
        }

        self.ml_classifier = None
        self.vectorizer = None
        self._init_ml_classifier()

    def _init_ml_classifier(self):
        training_data = [
            ("John Smith", "name"),
            ("Jane Doe", "name"),
            ("Robert Johnson", "name"),
            ("john@example.com", "email"),
            ("jane.doe@company.org", "email"),
            ("contact@website.com", "email"),
            ("+1-555-123-4567", "phone"),
            ("(555) 987-6543", "phone"),
            ("555-1234", "phone"),
            ("123 Main Street", "address"),
            ("456 Oak Avenue, Apt 2B", "address"),
            ("789 Pine Road, City, State 12345", "address"),
            ("01/15/1990", "date"),
            ("2023-12-25", "date"),
            ("15-03-1985", "date"),
            ("123456789", "id_number"),
            ("987654321012", "id_number"),
        ]

        texts = [item[0] for item in training_data]
        labels = [item[1] for item in training_data]

        self.vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=100)
        X = self.vectorizer.fit_transform(texts)

        self.ml_classifier = MultinomialNB()
        self.ml_classifier.fit(X, labels)

    def validate_field(self, field_name: str, value: str) -> Tuple[bool, str, float]:
        if not value or not isinstance(value, str):
            return False, "Empty or invalid value", 0.0

        value = value.strip()

        if field_name in self.validation_patterns:
            pattern = self.validation_patterns[field_name]
            if re.match(pattern, value):
                confidence = self._calculate_confidence(field_name, value)
                return True, "Valid format", confidence
            else:
                return False, f"Invalid {field_name} format", 0.0

        if field_name == "name":
            return self._validate_name(value)
        elif field_name == "date":
            return self._validate_date(value)
        elif field_name == "gender":
            return self._validate_gender(value)
        elif field_name == "nationality":
            return self._validate_nationality(value)

        return True, "No specific validation", 0.5

    def _validate_name(self, name: str) -> Tuple[bool, str, float]:
        if len(name) < 2:
            return False, "Name too short", 0.0

        if not re.match(r'^[A-Za-z\s\'-]+$', name):
            return False, "Name contains invalid characters", 0.2

        words = name.split()
        if len(words) < 2:
            return True, "Valid single name", 0.7

        return True, "Valid full name", 0.95

    def _validate_date(self, date_str: str) -> Tuple[bool, str, float]:
        date_formats = ['%d/%m/%Y', '%m/%d/%Y', '%Y-%m-%d', '%d-%m-%Y', '%m-%d-%Y']

        for fmt in date_formats:
            try:
                parsed_date = datetime.strptime(date_str, fmt)

                if parsed_date.year < 1900 or parsed_date.year > 2100:
                    return False, "Year out of reasonable range", 0.3

                return True, "Valid date", 0.9
            except ValueError:
                continue

        return False, "Invalid date format", 0.0

    def _validate_gender(self, gender: str) -> Tuple[bool, str, float]:
        valid_genders = ['male', 'female', 'm', 'f', 'laki', 'perempuan', 'laki-laki', 'other']

        gender_lower = gender.lower().strip()
        if gender_lower in valid_genders:
            return True, "Valid gender", 0.95

        return False, "Invalid gender value", 0.0

    def _validate_nationality(self, nationality: str) -> Tuple[bool, str, float]:
        if len(nationality) < 3:
            return False, "Nationality too short", 0.0

        if not re.match(r'^[A-Za-z\s]+$', nationality):
            return False, "Invalid nationality format", 0.2

        return True, "Valid nationality", 0.8

    def _calculate_confidence(self, field_name: str, value: str) -> float:
        base_confidence = 0.8

        if field_name == "email" and "@" in value and "." in value.split("@")[1]:
            base_confidence = 0.95
        elif field_name == "phone":
            digits = re.sub(r'\D', '', value)
            if 10 <= len(digits) <= 15:
                base_confidence = 0.9
            else:
                base_confidence = 0.7

        return base_confidence

    def classify_field_type(self, value: str) -> Tuple[str, float]:
        if not self.ml_classifier or not self.vectorizer:
            return "unknown", 0.0

        try:
            X = self.vectorizer.transform([value])
            predicted_class = self.ml_classifier.predict(X)[0]
            probabilities = self.ml_classifier.predict_proba(X)[0]
            confidence = max(probabilities)

            return predicted_class, confidence
        except:
            return "unknown", 0.0

    def validate_all_fields(self, fields: Dict[str, any]) -> Dict[str, any]:
        validation_results = {}

        for field_name, field_data in fields.items():
            if isinstance(field_data, dict) and 'value' in field_data:
                value = field_data['value']
                is_valid, message, confidence = self.validate_field(field_name, value)

                validation_results[field_name] = {
                    'value': value,
                    'is_valid': is_valid,
                    'validation_message': message,
                    'confidence': confidence,
                    'original_confidence': field_data.get('confidence', 'unknown')
                }

                if not is_valid:
                    predicted_type, ml_confidence = self.classify_field_type(value)
                    validation_results[field_name]['suggested_type'] = predicted_type
                    validation_results[field_name]['ml_confidence'] = ml_confidence

        return validation_results

    def get_validation_summary(self, validation_results: Dict[str, any]) -> Dict[str, any]:
        total_fields = len(validation_results)
        valid_fields = sum(1 for v in validation_results.values() if v.get('is_valid', False))
        invalid_fields = total_fields - valid_fields

        avg_confidence = np.mean([v.get('confidence', 0) for v in validation_results.values()])

        return {
            'total_fields': total_fields,
            'valid_fields': valid_fields,
            'invalid_fields': invalid_fields,
            'validation_rate': valid_fields / total_fields if total_fields > 0 else 0,
            'average_confidence': float(avg_confidence),
            'status': 'passed' if invalid_fields == 0 else 'failed'
        }
