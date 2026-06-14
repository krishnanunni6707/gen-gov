import os
import requests
from urllib.parse import urlparse
from docx import Document

def extract_docx(url, download_dir=None, timeout=30):
	"""Download a DOCX file and extract paragraph text."""
	if download_dir is None:
		download_dir = os.path.join(os.path.dirname(__file__), "..", "downloads")
	os.makedirs(download_dir, exist_ok=True)

	parsed = urlparse(url)
	base = os.path.basename(parsed.path) or "temp.docx"
	if not base.lower().endswith(".docx"):
		base = base + ".docx"
	out_path = os.path.join(download_dir, base)

	try:
		resp = requests.get(url, timeout=timeout)
		resp.raise_for_status()
		with open(out_path, "wb") as f:
			f.write(resp.content)
	except Exception as e:
		return f"DOCX download error: {e}"

	try:
		doc = Document(out_path)
		paragraphs = [p.text for p in doc.paragraphs if p.text]
		return "\n".join(paragraphs)
	except Exception as e:
		return f"DOCX extraction error: {e}"

