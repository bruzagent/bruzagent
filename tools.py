import requests
from config import SEARXNG_URL

def search(query):
    try:
        r = requests.get(SEARXNG_URL, params={
            "q": query,
            "format": "json"
        }, timeout=5)

        results = r.json().get("results", [])[:3]

        return "\n".join([
            f"{r['title']} - {r['url']}"
            for r in results
        ])
    except:
        return "Search failed"
