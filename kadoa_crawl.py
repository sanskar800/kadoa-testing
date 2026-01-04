import os
import time
import json
from dotenv import load_dotenv
from kadoa_sdk import KadoaClient, KadoaClientConfig

load_dotenv()

api_key = os.getenv("KADOA_API_KEY")
if not api_key:
    raise ValueError("KADOA_API_KEY not found in .env file")

client = KadoaClient(config=KadoaClientConfig(api_key=api_key))

urls = [
    "https://work.mercor.com/explore",
    "https://remote.co/remote-jobs/accounting"
]

output_file = "jobs_crawl.json"
all_crawled_data = []

def crawl_url(url):
    print(f"Crawling: {url}")
    
    try:
        result = client.crawler.session.start({
            "url": url,
            "maxPages": 2,
            "maxDepth": 10
        })
        
        session_id = result.session_id
        print(f"  Session ID: {session_id}")
        
        is_finished = False
        max_wait_iterations = 60
        iterations = 0
        
        while not is_finished and iterations < max_wait_iterations:
            status = client.crawler.session.get_session_status(session_id)
            crawled_pages = status.payload['crawledPages']
            finished = status.payload['finished']
            
            if iterations % 4 == 0:
                print(f"  Progress: {crawled_pages} pages")
            
            if finished:
                is_finished = True
            else:
                time.sleep(5)
                iterations += 1
        
        if not finished:
            print(f"  Timeout: crawled {crawled_pages} pages")
        
        print(f"  Completed: {crawled_pages} pages")
        print(f"  Waiting for processing...")
        time.sleep(10)
        
        try:
            pages = client.crawler.session.get_pages(session_id, {
                "currentPage": 1,
                "pageSize": 100
            })
            
            pages_retrieved = 0
            for page in pages.payload:
                if hasattr(page, 'status') and page.status == "DONE" and hasattr(page, 'id') and page.id:
                    try:
                        content = client.crawler.session.get_page(session_id, page.id, {
                            "format": "markdown"
                        })
                        
                        all_crawled_data.append({
                            "url": page.url,
                            "source_url": url,
                            "page_id": page.id,
                            "content": content.payload
                        })
                        pages_retrieved += 1
                    except Exception as e:
                        print(f"  Warning: Could not retrieve {page.url}")
            
            print(f"  Retrieved: {pages_retrieved} pages")
            
        except Exception as e:
            print(f"  Error fetching pages: {e}")
        
    except Exception as e:
        print(f"  Error: {e}")

def main():
    print(f"Starting crawl of {len(urls)} URLs (maxPages: 2)\n")
    
    for url in urls:
        crawl_url(url)
        time.sleep(2)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_crawled_data, f, indent=2)
    
    print(f"\nCompleted: {len(all_crawled_data)} pages saved to {output_file}")

if __name__ == "__main__":
    main()
