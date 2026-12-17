import os

from config import GEMINI_MODEL
import json
from typing import Dict, Any

try:
    from PIL import Image
    import google.generativeai as genai
except ImportError:
    Image = None
    genai = None

def process_ocr(file_path: str) -> Dict[str, Any]:
    if Image is None or genai is None:
        return {"text": "", "lines": [], "error": "google-generativeai is not installed"}

    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        return {"text": "", "lines": [], "error": "Bill scanning needs a Gemini API key. Add GEMINI_API_KEY to backend/.env and restart the backend."}

    try:
        genai.configure(api_key=api_key)
        model = genai.GenerativeModel(GEMINI_MODEL)
        
        image = Image.open(file_path)
        
        prompt = """
        Extract the customer name, date, total amount, and all line items from this bill. This might be a messy Indian handwritten bill.
        Respond ONLY in valid JSON format matching exactly this schema, without any markdown formatting blocks or extra text:
        {
          "customer": "Customer Name",
          "date": "YYYY-MM-DD",
          "amount": 1000.0,
          "items": [
            {
              "description": "Item Name",
              "qty": 1,
              "price": 100.0
            }
          ]
        }
        """
        
        response = model.generate_content([image, prompt])
        
        # Clean up any potential markdown formatting the model might still add
        text = response.text.strip()
        if text.startswith("```json"):
            text = text[7:]
        if text.startswith("```"):
            text = text[3:]
        if text.endswith("```"):
            text = text[:-3]
        text = text.strip()
        
        data = json.loads(text)
        
        return {
            "text": "Gemini Vision Extraction Successful",
            "lines": ["Parsed via AI"],
            "customer": data.get("customer", ""),
            "date": data.get("date", ""),
            "amount": data.get("amount", 0.0),
            "items": data.get("items", [])
        }
    except json.JSONDecodeError as exc:
        return {"text": response.text, "lines": [], "error": f"Failed to parse AI response as JSON: {exc}"}
    except Exception as exc:
        return {"text": "", "lines": [], "error": f"Bill scanning failed: {str(exc).splitlines()[0][:200]}"}
