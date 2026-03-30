import os
import sys
import json
import urllib.parse
import urllib.request
import re
from pathlib import Path
import ssl

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    print("Installing requirements...")
    import subprocess
    subprocess.check_call([sys.executable, "-m", "pip", "install", "requests", "beautifulsoup4"])
    import requests
    from bs4 import BeautifulSoup

BASE_URL = "https://anbex.com"
OUTPUT_DIR = Path("/Users/prakashtupe/anbex/scraped_data")
CONTENT_FILE = OUTPUT_DIR / "content.md"
IMAGES_DIR = OUTPUT_DIR / "images"

# Ignore SSL certificate errors just in case
ctx = ssl.create_default_context()
ctx.check_hostname = False
ctx.verify_mode = ssl.CERT_NONE

def setup():
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    IMAGES_DIR.mkdir(parents=True, exist_ok=True)

def get_links(soup, base_url):
    links = set()
    for a in soup.find_all('a', href=True):
        href = a['href']
        full_url = urllib.parse.urljoin(base_url, href)
        # Only keep links to the same domain
        if full_url.startswith(base_url) and '#' not in full_url:
            links.add(full_url)
    return links

def download_image(img_url):
    try:
        parsed_url = urllib.parse.urlparse(img_url)
        filename = os.path.basename(parsed_url.path)
        if not filename:
            filename = "image_" + str(hash(img_url)) + ".jpg"
            
        filepath = IMAGES_DIR / filename
        
        # Avoid re-downloading
        if filepath.exists():
            return filename
            
        print(f"Downloading image: {img_url}")
        
        # Use requests to get the image
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'}
        response = requests.get(img_url, stream=True, verify=False, timeout=10, headers=headers)
        if response.status_code == 200:
            with open(filepath, 'wb') as f:
                for chunk in response.iter_content(1024):
                    f.write(chunk)
            return filename
    except Exception as e:
        print(f"Error downloading {img_url}: {e}")
    return None

def extract_content(url, visited=None):
    if visited is None:
        visited = set()
        
    if url in visited:
        return ""
        
    visited.add(url)
    print(f"Scraping {url}...")
    
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'}
        response = requests.get(url, verify=False, timeout=15, headers=headers)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        
        # Clean up script and style elements
        for script in soup(["script", "style", "nav", "footer", "header"]):
            script.decompose()
            
        markdown = f"\\n\\n# Content from {url}\\n\\n"
        
        # Extract title
        title = soup.title.string if soup.title else "No Title"
        markdown += f"## Page Title: {title}\\n\\n"
        
        # Extract headings and paragraphs
        for element in soup.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'li']):
            text = element.get_text(strip=True)
            if not text:
                continue
                
            if element.name.startswith('h'):
                level = int(element.name[1])
                markdown += f"{'#' * level} {text}\\n\\n"
            elif element.name == 'li':
                markdown += f"- {text}\\n"
            else:
                markdown += f"{text}\\n\\n"
                
        # Handle images
        images = []
        for img in soup.find_all('img', src=True):
            img_url = urllib.parse.urljoin(url, img['src'])
            filename = download_image(img_url)
            if filename:
                alt_text = img.get('alt', 'Image')
                images.append(f"![{alt_text}](images/{filename})")
                
        if images:
            markdown += "\\n### Images on this page:\\n"
            for img in set(images):
                markdown += f"{img}\\n"
                
        return markdown
        
    except Exception as e:
        print(f"Error scraping {url}: {e}")
        return f"\\n\\n# Error scraping {url}\\n{e}\\n"

def main():
    setup()
    
    # Try getting the main page to find links
    try:
        headers = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36', 'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,*/*;q=0.8'}
        response = requests.get(BASE_URL, verify=False, timeout=15, headers=headers)
        soup = BeautifulSoup(response.text, 'html.parser')
        links = get_links(soup, BASE_URL)
        links.add(BASE_URL)
    except Exception as e:
        print(f"Error fetching base URL: {e}")
        links = {BASE_URL}
        
    print(f"Found {len(links)} pages to scrape.")
    
    all_content = ""
    visited = set()
    
    for link in list(links)[:15]:  # Limit to 15 pages to avoid taking too long
        # Skip PDFs and other non-HTML extensions
        if any(link.lower().endswith(ext) for ext in ['.pdf', '.zip', '.doc', '.xlsx']):
            continue
            
        content = extract_content(link, visited)
        all_content += content
        
    with open(CONTENT_FILE, 'w', encoding='utf-8') as f:
        f.write(all_content)
        
    print(f"\\nScraping complete. Content saved to {CONTENT_FILE}")
    print(f"Images saved to {IMAGES_DIR}")

if __name__ == '__main__':
    # Disable insecure request warnings
    import urllib3
    urllib3.disable_warnings(urllib3.exceptions.InsecureRequestWarning)
    main()
