from langchain.tools import tool
import requests
from bs4 import BeautifulSoup
from tavily import TavilyClient
import os
from dotenv import load_dotenv
from rich import print
load_dotenv()

tavily = TavilyClient(api_key=os.environ["TAVILY_API_KEY"])

@tool 
def web_search(query: str) -> str:
    """search the web for recent and reliable information on a topic . Returns Titles , Urls and snippets."""
    results = tavily.search(query = query , max_results=5)
    out = []

    for r in results['results']:
        out.append(f"Title: {r['title']}\nURL: {r['url']}\nSnippet: {r['content'][:300]}\n")

    return "\n-----\n".join(out)

@tool
def scrape_url(url:str) -> str:
    """scrape and return clean text content from a given url for deeper reading"""
    try:
        resp = requests.get(url,timeout =8 , headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/129.0.0.0 Safari/537.36"})
        soup = BeautifulSoup(resp.text, "html.parser")
        for s in soup(["script", "style", "nav", "meta", "link", "footer"]):
            s.decompose()
        return soup.get_text(separator="\n", strip=True)[:3000]
    except Exception as e:
        print(f"Error scraping URL: {e}")
        return "Error scraping URL"

tools = [web_search, scrape_url]




