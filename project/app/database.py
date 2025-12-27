from supabase import create_client, Client
from typing import Optional, Dict, List
from datetime import datetime
import json
from app.config import get_settings


class Database:
    def __init__(self):
        settings = get_settings()
        self.client: Optional[Client] = None

        if settings.supabase_url and settings.supabase_key:
            try:
                self.client = create_client(settings.supabase_url, settings.supabase_key)
            except Exception as e:
                print(f"Warning: Could not initialize Supabase client: {e}")

    def is_connected(self) -> bool:
        return self.client is not None

    async def save_form_result(self, form_id: str, result: Dict) -> bool:
        if not self.is_connected():
            return False

        try:
            data = {
                'form_id': form_id,
                'status': result.get('status'),
                'form_type': result.get('form_type'),
                'extracted_fields': json.dumps(result.get('extracted_fields', {})),
                'raw_text': result.get('raw_text', ''),
                'detected_boxes': result.get('detected_boxes', 0),
                'table_data': json.dumps(result.get('table_data', [])),
                'validation_results': json.dumps(result.get('validation_results', {})),
                'validation_summary': json.dumps(result.get('validation_summary', {})),
                'metadata': json.dumps(result.get('metadata', {})),
                'created_at': datetime.utcnow().isoformat()
            }

            response = self.client.table('form_results').insert(data).execute()
            return True
        except Exception as e:
            print(f"Error saving to database: {e}")
            return False

    async def get_form_result(self, form_id: str) -> Optional[Dict]:
        if not self.is_connected():
            return None

        try:
            response = self.client.table('form_results').select('*').eq('form_id', form_id).maybeSingle().execute()

            if response.data:
                data = response.data
                data['extracted_fields'] = json.loads(data.get('extracted_fields', '{}'))
                data['table_data'] = json.loads(data.get('table_data', '[]'))
                data['validation_results'] = json.loads(data.get('validation_results', '{}'))
                data['validation_summary'] = json.loads(data.get('validation_summary', '{}'))
                data['metadata'] = json.loads(data.get('metadata', '{}'))
                return data

            return None
        except Exception as e:
            print(f"Error retrieving from database: {e}")
            return None

    async def list_form_results(self, page: int = 1, page_size: int = 10) -> List[Dict]:
        if not self.is_connected():
            return []

        try:
            offset = (page - 1) * page_size

            response = self.client.table('form_results').select('*').order('created_at', desc=True).range(offset, offset + page_size - 1).execute()

            forms = []
            for item in response.data:
                item['extracted_fields'] = json.loads(item.get('extracted_fields', '{}'))
                item['validation_summary'] = json.loads(item.get('validation_summary', '{}'))
                forms.append(item)

            return forms
        except Exception as e:
            print(f"Error listing forms: {e}")
            return []

    async def get_total_forms(self) -> int:
        if not self.is_connected():
            return 0

        try:
            response = self.client.table('form_results').select('count', count='exact').execute()
            return response.count if hasattr(response, 'count') else 0
        except Exception as e:
            print(f"Error counting forms: {e}")
            return 0


db = Database()
