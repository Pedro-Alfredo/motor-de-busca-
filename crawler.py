
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin, urlparse

def crawl_site(start_url, max_pages=10):
    visited = set()
    to_visit = [start_url]
    pages = {}

    while to_visit and len(visited) < max_pages:
        url = to_visit.pop(0)
        if url in visited:
            continue
        try:
            html = requests.get(url, timeout=5).text
            soup = BeautifulSoup(html, "html.parser")
            text = soup.get_text()
            pages[url] = text
            visited.add(url)

            for link in soup.find_all("a", href=True):
                abs_link = urljoin(url, link['href'])
                if urlparse(abs_link).netloc == urlparse(start_url).netloc:
                    to_visit.append(abs_link)
        except:
            continue
    return pages
