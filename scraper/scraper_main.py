import os
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

from .extractors.pdf_extractor import extract_pdf
from .extractors.docx_extractor import extract_docx
from .extractors.image_extractor import extract_image_text

BASE_DIR = os.path.dirname(__file__)
DOWNLOADS = os.path.join(BASE_DIR, "downloads")
OUTPUT_DIR = os.path.join(BASE_DIR, "output")
OUTPUT_FILE = os.path.join(OUTPUT_DIR, "extracted.json")

os.makedirs(DOWNLOADS, exist_ok=True)
os.makedirs(OUTPUT_DIR, exist_ok=True)

visited = set()


def save_json(data):
	existing = []
	if os.path.exists(OUTPUT_FILE):
		try:
			with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
				existing = json.load(f)
		except Exception:
			existing = []
	existing.append(data)
	with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
		json.dump(existing, f, indent=2, ensure_ascii=False)


def is_same_domain(u1, u2):
	return urlparse(u1).netloc == urlparse(u2).netloc


def scrape(url, max_pages=500):
	if url in visited or len(visited) >= max_pages:
		return
	visited.add(url)
	print(f"Scraping: {url}")

	try:
		r = requests.get(url, timeout=10)
		r.raise_for_status()
	except Exception as e:
		print(f"Error fetching {url}: {e}")
		return

	soup = BeautifulSoup(r.text, "html.parser")
	page_text = soup.get_text(separator=" ", strip=True)

	page_data = {
		"url": url,
		"title": soup.title.string if soup.title else "",
		"text": page_text,
		"documents": []
	}

	for link in soup.find_all("a", href=True):
		href = link.get("href")
		full = urljoin(url, href)
		try:
			if full.lower().endswith(".pdf"):
				pdf_text = extract_pdf(full, download_dir=DOWNLOADS)
				page_data["documents"].append({"type": "pdf", "url": full, "content": pdf_text})
			elif full.lower().endswith(".docx"):
				docx_text = extract_docx(full, download_dir=DOWNLOADS)
				page_data["documents"].append({"type": "docx", "url": full, "content": docx_text})
			elif any(full.lower().endswith(ext) for ext in [".png", ".jpg", ".jpeg", ".gif", ".tiff", ".bmp"]):
				img_text = extract_image_text(full, download_dir=DOWNLOADS)
				page_data["documents"].append({"type": "image", "url": full, "content": img_text})
			else:
				# only crawl same domain
				if is_same_domain(url, full):
					if full not in visited:
						scrape(full, max_pages=max_pages)
		except Exception as e:
			print(f"Link processing error ({full}): {e}")

	save_json(page_data)


if __name__ == "__main__":
    # Path to your JSON file (adjust if necessary based on where you run the command)
    json_path = os.path.join(BASE_DIR, "..", "source", "sites.json")
    
    try:
        with open(json_path, "r", encoding="utf-8") as f:
            sites = json.load(f)
        for site in sites:
            # Handle if the JSON is a list of strings or a list of dictionaries
            url = site if isinstance(site, str) else site.get("url")
            if url:
                scrape(url)
                
    except FileNotFoundError:
        print(f"Error: Could not find {json_path}")
    except json.JSONDecodeError:
        print(f"Error: Failed to decode JSON from {json_path}")

    print("Done.")

