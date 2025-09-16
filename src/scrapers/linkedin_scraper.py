from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from bs4 import BeautifulSoup
import time
import json
from datetime import datetime
from rich.console import Console

console = Console()

class LinkedInScraper:
    def __init__(self):
        # Setup Chrome options
        self.options = webdriver.ChromeOptions()
        self.options.add_argument('--headless')  # Run in background
        self.options.add_argument('--no-sandbox')
        self.options.add_argument('--disable-dev-shm-usage')
        self.options.add_argument('--disable-blink-features=AutomationControlled')
        self.options.add_experimental_option("excludeSwitches", ["enable-automation"])
        self.options.add_experimental_option('useAutomationExtension', False)
        
    def scrape_jobs(self, search_terms, location="Berlin, Germany", num_jobs=50):
        """
        Scrape LinkedIn jobs without login
        """
        driver = webdriver.Chrome(options=self.options)
        all_jobs = []
        
        try:
            for search_term in search_terms:
                console.print(f"[bold green]Searching LinkedIn for: {search_term}[/bold green]")
                
                # Build LinkedIn job search URL (no login required)
                url = f"https://www.linkedin.com/jobs/search/?keywords={search_term.replace(' ', '%20')}&location={location.replace(' ', '%20')}"
                
                driver.get(url)
                time.sleep(3)  # Wait for page load
                
                # Scroll to load more jobs
                for _ in range(3):
                    driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(2)
                
                # Parse the page
                soup = BeautifulSoup(driver.page_source, 'html.parser')
                
                # Find job cards
                job_cards = soup.find_all('div', class_='base-card')[:num_jobs]
                
                for card in job_cards:
                    try:
                        job = self._extract_job_info(card)
                        if job:
                            job['search_term'] = search_term
                            job['scraped_date'] = datetime.now().isoformat()
                            all_jobs.append(job)
                            console.print(f"[green]✓[/green] Found: {job['title']} at {job['company']}")
                    except Exception as e:
                        console.print(f"[red]Error extracting job: {e}[/red]")
                        continue
                
        finally:
            driver.quit()
            
        return all_jobs
    
    def _extract_job_info(self, card):
        """Extract job information from a card"""
        try:
            job = {}
            
            # Title
            title_elem = card.find('h3', class_='base-search-card__title')
            job['title'] = title_elem.text.strip() if title_elem else 'N/A'
            
            # Company
            company_elem = card.find('h4', class_='base-search-card__subtitle')
            job['company'] = company_elem.text.strip() if company_elem else 'N/A'
            
            # Location
            location_elem = card.find('span', class_='job-search-card__location')
            job['location'] = location_elem.text.strip() if location_elem else 'N/A'
            
            # Link
            link_elem = card.find('a', class_='base-card__full-link')
            job['url'] = link_elem['href'] if link_elem else 'N/A'
            
            # Posted date
            time_elem = card.find('time')
            job['posted_date'] = time_elem['datetime'] if time_elem else datetime.now().isoformat()
            
            # Initialize fields we'll fill later
            job['description'] = ''
            job['salary'] = 'Not specified'
            job['source'] = 'LinkedIn'
            
            return job
            
        except Exception as e:
            console.print(f"[yellow]Warning: Could not parse job card: {e}[/yellow]")
            return None

    def get_job_details(self, job_url):
        """Get detailed job description"""
        driver = webdriver.Chrome(options=self.options)
        
        try:
            driver.get(job_url)
            time.sleep(3)
            
            # Click "Show more" if available
            try:
                show_more = driver.find_element(By.CLASS_NAME, "show-more-less-html__button")
                show_more.click()
                time.sleep(1)
            except:
                pass
            
            soup = BeautifulSoup(driver.page_source, 'html.parser')
            
            # Get job description
            desc_elem = soup.find('div', class_='show-more-less-html__markup')
            description = desc_elem.text.strip() if desc_elem else ''
            
            return description
            
        finally:
            driver.quit()