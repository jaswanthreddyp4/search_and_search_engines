import requests,sys,time,string
from bs4 import BeautifulSoup 
from  conf.config import URL_LIST
from pprint import pprint
from typing import Dict

def scrape_page_data(url):
    """
    Scrapes a single URL and returns its title and main text content as a dictionary.
    Returns None if scraping fails.
    """
    print(f"Scraping: {url}")
    try:
        response = requests.get(url, timeout=10)
        response.raise_for_status()
    except requests.exceptions.RequestException as e:
        print(f"  -> Error fetching page: {e}", file=sys.stderr)
        return None

    soup = BeautifulSoup(response.content, 'html.parser')

    page_title = soup.find('title')
    title_text = page_title.get_text(strip=True) if page_title else "No Title Found"


    content_body = soup.find("article") or soup.find("div", role="main")

    if content_body:
        
        return {
            "title": title_text,
            "text": content_body.get_text(separator=' ', strip=True)
        }
    else:
        print(f"  -> Error: Could not find main content for {url}", file=sys.stderr)
        return None

def formatted_documents_for_inverted_indexing(url_list)->Dict:
    documents = []

    for i, url in enumerate(url_list):
        scraped_data = scrape_page_data(url)
        if scraped_data:
            doc = {
                "id": i,
                "url": url,
                "title": scraped_data["title"],
                "text": scraped_data["text"]
            }
            documents.append(doc)
            print(f"  -> Successfully processed and added document ID: {i}")
    return documents

def search(search_item:str,documents:list[Dict])->list[Dict]:
    """
    Searches for the given search_item in the documents and returns a list of matching documents.
    """
    results = []
    search_item=search_item.lower()
    for doc in documents:
        text_to_search = doc["text"].lower()
        
        translator = str.maketrans('', '', string.punctuation)
        cleaned_text = text_to_search.translate(translator)
        words = cleaned_text.split()

        if search_item in words:
            results.append(doc)
        
    return results

start_time=time.time()
result_docs=search("search",formatted_documents_for_inverted_indexing(URL_LIST))
end_time=time.time()
# for doc in result_docs:
#     print(f"Document ID: {doc['id']}, Title: {doc['title']}, URL: {doc['url']}")
#     print(f"Text Snippet: {doc['text'][:100]}...")
print(f"Search completed in {end_time - start_time} seconds.")