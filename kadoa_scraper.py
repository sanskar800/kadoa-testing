import os
import time
import json
from dotenv import load_dotenv
from kadoa_sdk import KadoaClient, KadoaClientConfig
from kadoa_sdk.extraction.services.extraction_builder_service import ExtractOptions
from kadoa_sdk.extraction import RunWorkflowOptions
from kadoa_sdk.schemas import FieldOptions

load_dotenv()

api_key = os.getenv("KADOA_API_KEY")
if not api_key:
    raise ValueError("KADOA_API_KEY not found in .env file")

client = KadoaClient(config=KadoaClientConfig(api_key=api_key))

urls = [
    "https://jobs.workable.com/search?location=Mumbai%2C+Maharashtra%2C+India",
    "https://dynamitejobs.com/remote-jobs",
    "https://remotive.com/remote-jobs",
    "https://work.mercor.com/explore",
    "https://remote.co/remote-jobs/developer",
    "https://remote.co/remote-jobs/design",
    "https://remote.co/remote-jobs/marketing"
]

output_file = "jobs_data.json"
all_jobs = []

def scrape_url(url):
    print(f"Scraping: {url}")
    
    try:
        workflow = (
            client.extract(
                ExtractOptions(
                    urls=[url],
                    name=f"Job Scraper - {url.split('//')[1].split('/')[0]}",
                    navigation_mode="paginated-page",
                    max_wait_time=600000,
                    extraction=lambda builder: builder.entity("Job Posting")
                        .field("jobTitle", "Job title", "STRING", FieldOptions(example="Senior Software Engineer"))
                        .field("location", "Job location", "STRING", FieldOptions(example="Remote, USA"))
                        .field("jobType", "Job type", "STRING", FieldOptions(example="Full-time"))
                        .field("companyName", "Company name", "STRING", FieldOptions(example="Google"))
                        .field("url", "Job posting link", "LINK", FieldOptions(example="https://example.com/jobs/123"))
                        .field("applyUrl", "Application link", "LINK", FieldOptions(example="https://example.com/apply/123")),
                )
            )
            .create()
        )
        
        print(f"  Workflow ID: {workflow.workflow_id}")
        
        result = workflow.run(RunWorkflowOptions(limit=20))
        print(f"  Job ID: {result.job_id}")
        
        response = result.fetch_data({})
        
        if response.data:
            print(f"  Extracted: {len(response.data)} jobs")
            for job in response.data:
                job['source_url'] = url
                all_jobs.append(job)
        else:
            print(f"  No data extracted")
            
    except Exception as e:
        print(f"  Error: {e}")

def main():
    print(f"Starting extraction from {len(urls)} URLs (limit: 20 jobs each)\n")
    
    for url in urls:
        scrape_url(url)
        time.sleep(2)
    
    with open(output_file, 'w', encoding='utf-8') as f:
        json.dump(all_jobs, f, indent=2)
    
    print(f"\nCompleted: {len(all_jobs)} jobs saved to {output_file}")

if __name__ == "__main__":
    main()
