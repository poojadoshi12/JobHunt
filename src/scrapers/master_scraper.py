from .linkedin_scraper import LinkedInScraper
from .indeed_scraper import IndeedScraper
import json
from datetime import datetime
from rich.console import Console
from rich.table import Table
import pandas as pd

console = Console()

class MasterScraper:
    def __init__(self, profile_path='config/profile.json'):
        """Initialize all scrapers"""
        self.linkedin = LinkedInScraper()
        self.indeed = IndeedScraper()
        
        # Load profile
        with open(profile_path, 'r') as f:
            self.profile = json.load(f)
            
        self.search_terms = self._generate_search_terms()
        
    def _generate_search_terms(self):
        """Generate search terms from profile"""
        terms = []
        
        # Add target roles
        terms.extend(self.profile['target_roles'])
        
        # Add combinations
        for role in self.profile['target_roles']:
            terms.append(f"junior {role}")
            terms.append(f"entry level {role}")
            
        # Add skill-based searches
        terms.append("Python developer")
        terms.append("Machine learning")
        
        return list(set(terms))  # Remove duplicates
    
    def scrape_all_sources(self):
        """Scrape from all sources"""
        all_jobs = []
        
        console.print("\n[bold yellow]🚀 Starting Master Job Scraper[/bold yellow]\n")
        
        # Scrape LinkedIn
        console.print("[bold]1. Scraping LinkedIn...[/bold]")
        linkedin_jobs = self.linkedin.scrape_jobs(
            self.search_terms[:3],  # Limit for speed
            location=self.profile['personal_info']['location']
        )
        all_jobs.extend(linkedin_jobs)
        console.print(f"[green]Found {len(linkedin_jobs)} LinkedIn jobs[/green]\n")
        
        # Scrape Indeed
        console.print("[bold]2. Scraping Indeed...[/bold]")
        indeed_jobs = self.indeed.scrape_jobs(
            self.search_terms[:3],
            location=self.profile['personal_info']['location']
        )
        all_jobs.extend(indeed_jobs)
        console.print(f"[blue]Found {len(indeed_jobs)} Indeed jobs[/blue]\n")
        
        # Save raw jobs
        self._save_jobs(all_jobs)
        
        # Display summary
        self._display_summary(all_jobs)
        
        return all_jobs
    
    def _save_jobs(self, jobs):
        """Save scraped jobs to file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        # Save as JSON
        with open(f'data/job_descriptions/raw_jobs_{timestamp}.json', 'w') as f:
            json.dump(jobs, f, indent=2)
            
        # Save as CSV for easy viewing
        df = pd.DataFrame(jobs)
        df.to_csv(f'data/job_descriptions/raw_jobs_{timestamp}.csv', index=False)
        
        console.print(f"\n[green]✓ Saved {len(jobs)} jobs to data/job_descriptions/[/green]")
    
    def _display_summary(self, jobs):
        """Display summary table"""
        table = Table(title="Scraping Summary")
        
        table.add_column("Source", style="cyan")
        table.add_column("Count", style="magenta")
        table.add_column("Companies", style="green")
        
        # Group by source
        by_source = {}
        for job in jobs:
            source = job.get('source', 'Unknown')
            if source not in by_source:
                by_source[source] = []
            by_source[source].append(job['company'])
        
        for source, companies in by_source.items():
            unique_companies = list(set(companies))[:3]  # Show first 3
            table.add_row(
                source,
                str(len(companies)),
                ", ".join(unique_companies) + "..."
            )
        
        console.print(table)