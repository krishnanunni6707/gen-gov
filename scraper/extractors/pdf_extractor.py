import os
import requests
from urllib.parse import urlparse
from io import BytesIO
import pdfplumber

def extract_pdf(url, download_dir=None, timeout=30):
	"""Download a PDF and extract text using pdfplumber.

	Returns extracted text or an error string on failure.
	"""
	if download_dir is None:
		download_dir = os.path.join(os.path.dirname(__file__), "..", "downloads")
	os.makedirs(download_dir, exist_ok=True)

	# derive a filename from URL
	parsed = urlparse(url)
	base = os.path.basename(parsed.path) or "temp.pdf"
	if not base.lower().endswith(".pdf"):
		base = base + ".pdf"
	out_path = os.path.join(download_dir, base)

	try:
		resp = requests.get(url, timeout=timeout)
		resp.raise_for_status()
		with open(out_path, "wb") as f:
			f.write(resp.content)
	except Exception as e:
		return f"PDF download error: {e}"

	try:
		texts = []
		with pdfplumber.open(out_path) as pdf:
			for page in pdf.pages:
				ptxt = page.extract_text()
				if ptxt:
					texts.append(ptxt)
		return "\n".join(texts)
	except Exception as e:
		return f"PDF extraction error: {e}"

