import requests
from bs4 import BeautifulSoup
from datetime import datetime
from rich.console import Console
import time

console = Console()

class IndeedScraper:
    def __init__(self):
        self.base_url = "https://www.indeed.com/jobs"
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def scrape_jobs(self, search_terms, location="Berlin, Germany", num_pages=3):
        """Scrape Indeed jobs"""
        all_jobs = []
        
        for search_term in search_terms:
            console.print(f"[bold blue]Searching Indeed for: {search_term}[/bold blue]")
            
            for page in range(num_pages):
                params = {
                    'q': search_term,
                    'l': location,
                    'start': page * 10
                }
                
                try:
                    response = requests.get(self.base_url, params=params, headers=self.headers)
                    soup = BeautifulSoup(response.content, 'html.parser')
                    
                    # Find job cards
                    job_cards = soup.find_all('div', class_='job_seen_beacon')
                    
                    for card in job_cards:
                        job = self._extract_job_info(card)
                        if job:
                            job['search_term'] = search_term
                            job['scraped_date'] = datetime.now().isoformat()
                            all_jobs.append(job)
                            console.print(f"[blue]✓[/blue] Found: {job['title']} at {job['company']}")
                    
                    time.sleep(2)  # Be respectful to the server
                    
                except Exception as e:
                    console.print(f"[red]Error scraping Indeed: {e}[/red]")
                    
        return all_jobs
    
    def _extract_job_info(self, card):
        """Extract job information from Indeed card"""
        try:
            job = {}
            
            # Title
            title_elem = card.find('h2', class_='jobTitle')
            if title_elem:
                title_link = title_elem.find('span')
                job['title'] = title_link.text if title_link else 'N/A'
            
            # Company
            company_elem = card.find('span', {'data-testid': 'company-name'})
            job['company'] = company_elem.text.strip() if company_elem else 'N/A'
            
            # Location
            location_elem = card.find('div', {'data-testid': 'job-location'})
            job['location'] = location_elem.text.strip() if location_elem else 'N/A'
            
            # Salary
            salary_elem = card.find('div', class_='salary-snippet')
            job['salary'] = salary_elem.text.strip() if salary_elem else 'Not specified'
            
            # Description snippet
            desc_elem = card.find('div', class_='job-snippet')
            job['description'] = desc_elem.text.strip() if desc_elem else ''
            
            # Link
            link_elem = card.find('a', {'class': 'jcs-JobTitle'})
            if link_elem and 'href' in link_elem.attrs:
                job['url'] = 'https://www.indeed.com' + link_elem['href']
            else:
                job['url'] = 'N/A'
            
            job['source'] = 'Indeed'
            job['posted_date'] = datetime.now().isoformat()
            
            return job
            
        except Exception as e:
            return None