
import requests
import xml.etree.ElementTree as ET
import time

def search_papers(topic: str, limit: int = 10):

    url = "https://export.arxiv.org/api/query"

    params = {
        "search_query": f"all:{topic}",
        "start": 0,
        "max_results": limit
    }

    for attempt in range(3):

        response = requests.get(
            url,
            params=params,
            timeout=30
        )

        if response.status_code == 429:

            if attempt < 2:
                time.sleep(10 * (attempt + 1))
                continue

            raise Exception(
                "arXiv rate limit exceeded. Please try again later."
            )

        response.raise_for_status()
        break

    root = ET.fromstring(response.content)

    namespace = {
        "atom": "http://www.w3.org/2005/Atom"
    }

    papers = []

    for entry in root.findall("atom:entry", namespace):

        authors = [
            author.find("atom:name", namespace).text
            for author in entry.findall("atom:author", namespace)
        ]

        pdf_link = None

        for link in entry.findall("atom:link", namespace):
            if link.get("title") == "pdf":
                pdf_link = link.get("href")
                break

        paper = {
            "id": entry.find("atom:id", namespace).text.strip().split("/")[-1],
            "title": entry.find("atom:title", namespace).text.strip(),
            "authors": authors,
            "abstract": entry.find("atom:summary", namespace).text.strip(),
            "published": entry.find("atom:published", namespace).text,
            "pdf_url": pdf_link
        }

        papers.append(paper)

    return papers
