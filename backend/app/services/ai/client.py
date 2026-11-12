# backend/app/services/ai/client.py
import httpx
from typing import Optional
from ...core.config import settings


class QwenAPIClient:
    def __init__(self):
        self.api_key = settings.QWEN_API_KEY
        self.api_endpoint = settings.QWEN_API_ENDPOINT

    async def generate_question(self, prompt: str) -> Optional[str]:
        """Call Qwen API to generate a question (OpenAI compatible mode)"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': 'qwen3.6-plus',
            'messages': [
                {
                    'role': 'system',
                    'content': 'Anda adalah ahli pendidikan Indonesia yang menghasilkan soal esai berkualitas tinggi sesuai Taksonomi Bloom. Jawab hanya dengan teks soal saja tanpa penjelasan tambahan.'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.70,
            'top_p': 0.70,
            'max_tokens': 500,
            'enable_thinking': False,
        }
        try:
            async with httpx.AsyncClient(timeout=120.0) as client:
                response = await client.post(
                    self.api_endpoint,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                if data.get('choices') and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content'].strip()
                    if not content:
                        print('Qwen API Error: Empty response content')
                        return None
                    lines = [l.strip() for l in content.split('\n') if l.strip()]
                    return lines[0] if lines else content
                print(f'Qwen API Error: Unexpected response structure: {data}')
                return None
        except httpx.HTTPStatusError as e:
            print(f'Qwen API HTTP Error: {e.response.status_code} - {e.response.text}')
            return None
        except httpx.TimeoutException:
            print('Qwen API Error: Request timeout')
            return None
        except Exception as e:
            print(f'Qwen API Error: {e}')
            return None

    async def review_item(self, prompt: str) -> Optional[str]:
        """Call Qwen API to review soal guru — return full JSON response"""
        headers = {
            'Authorization': f'Bearer {self.api_key}',
            'Content-Type': 'application/json'
        }
        payload = {
            'model': 'qwen3.6-plus',
            'messages': [
                {
                    'role': 'system',
                    'content': 'Anda adalah reviewer soal bersertifikat Puspendik Kemendikbud. Jawab HANYA dalam format JSON valid tanpa teks tambahan apapun. Pastikan JSON lengkap dan tidak terpotong.'
                },
                {
                    'role': 'user',
                    'content': prompt
                }
            ],
            'temperature': 0.2,
            'top_p': 0.9,
            'max_tokens': 4000,
            'enable_thinking': False,
        }
        try:
            async with httpx.AsyncClient(timeout=180.0) as client:
                response = await client.post(
                    self.api_endpoint,
                    headers=headers,
                    json=payload
                )
                response.raise_for_status()
                data = response.json()
                if data.get('choices') and len(data['choices']) > 0:
                    content = data['choices'][0]['message']['content'].strip()
                    if not content:
                        print('Qwen Review Error: Empty response content')
                        return None
                    return content
                print(f'Qwen Review Error: Unexpected response structure: {data}')
                return None
        except httpx.HTTPStatusError as e:
            print(f'Qwen Review HTTP Error: {e.response.status_code} - {e.response.text}')
            return None
        except httpx.TimeoutException:
            print('Qwen Review Error: Request timeout')
            return None
        except Exception as e:
            print(f'Qwen Review Error: {e}')
            return None


qwen_client = QwenAPIClient()