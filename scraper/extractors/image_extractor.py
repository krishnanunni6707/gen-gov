import os
import requests
from io import BytesIO
from PIL import Image
import pytesseract

def extract_image_text(url, download_dir=None, timeout=30, tesseract_cmd=None):
	"""Download an image and run OCR via pytesseract. Returns extracted text or error string."""
	if download_dir is None:
		download_dir = os.path.join(os.path.dirname(__file__), "..", "downloads")
	os.makedirs(download_dir, exist_ok=True)

	try:
		resp = requests.get(url, timeout=timeout)
		resp.raise_for_status()
		img = Image.open(BytesIO(resp.content)).convert("RGB")
	except Exception as e:
		return f"Image download/open error: {e}"

	if tesseract_cmd:
		pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

	try:
		text = pytesseract.image_to_string(img)
		return text
	except Exception as e:
		return f"OCR error: {e}"

