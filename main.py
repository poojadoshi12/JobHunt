#!/usr/bin/env python3
"""
JobHunt - Intelligent Job Search Assistant
Built by: Puja Doshi
Purpose: Automate and optimize job search with AI
"""

import click
from rich.console import Console
from rich.panel import Panel
from rich.prompt import Prompt, Confirm
import json
import sys
import os

# Add src to path
sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from src.scrapers.master_scraper import MasterScraper
from src.analyzers.job_matcher import JobMatcher
from src.analyzers.requirements_extractor import RequirementsExtractor
from src.generators.resume_customizer import ResumeCustomizer
from src.generators.cover_letter_generator import CoverLetterGenerator
from src.automation.application_tracker import ApplicationTracker
from src.automation.company_researcher import CompanyResearcher

console = Console()

class JobHunt:
    def __init__(self):
        """Initialize JobHunt system"""
        console.print(Panel.fit(
            "[bold cyan]JobHunt - Intelligent Job Search Assistant[/bold cyan]\n"
            "[yellow]Automating your path to the perfect role[/yellow]",
            border_style="cyan"
        ))
        
        self.scraper = MasterScraper()
        self.matcher = JobMatcher()
        self.extractor = RequirementsExtractor()
        self.resume_gen = ResumeCustomizer()
        self.letter_gen = CoverLetterGenerator()
        self.tracker = ApplicationTracker()
        self.researcher = CompanyResearcher()
        
    def run_full_pipeline(self):
        """Run complete job search pipeline"""
        console.print("\n[bold green]Starting Full Job Search Pipeline...[/bold green]\n")
        
        # Step 1: Scrape jobs
        console.print("[bold]Step 1: Scraping Jobs[/bold]")
        jobs = self.scraper.scrape_all_sources()
        
        if not jobs:
            console.print("[red]No jobs found. Try adjusting search terms.[/red]")
            return
        
        # Step 2: Score and rank jobs
        console.print("\n[bold]Step 2: Analyzing & Scoring Jobs[/bold]")
        scored_jobs = self.matcher.score_jobs(jobs)
        
        # Step 3: Process top matches
        console.print("\n[bold]Step 3: Processing Top Matches[/bold]")
        top_jobs = scored_jobs[:5]  # Top 5 matches
        
        for i, job in enumerate(top_jobs, 1):
            console.print(f"\n[cyan]Processing #{i}: {job['title']} at {job['company']}[/cyan]")
            
            # Extract requirements
            requirements = self.extractor.extract_requirements(job.get('description', ''))
            
            # Research company
            company_research = self.researcher.research_company(job['company'])
            
            # Generate customized resume
            resume_result = self.resume_gen.customize_for_job(job, requirements)
            
            # Generate cover letter
            letter_result = self.letter_gen.generate_cover_letter(job, requirements, company_research)
            
            # Track application
            app_id = self.tracker.track_application(job, resume_result['filename'], letter_result['filename'])
            
            console.print(f"[green]✓ Application package ready for {job['company']}![/green]")
        
        # Step 4: Show dashboard
        console.print("\n[bold]Step 4: Application Summary[/bold]")
        self.tracker.display_dashboard()
        
        console.print("\n[bold green]✨ Pipeline Complete! Check 'data/' folder for your customized applications.[/bold green]")
    
    def quick_analyze(self, job_url=None):
        """Quick analysis of a specific job"""
        if not job_url:
            job_url = Prompt.ask("Enter job URL to analyze")
        
        console.print(f"\n[yellow]Analyzing job from: {job_url}[/yellow]")
        
        # Scrape the specific job
        # For demo, create a mock job
        job = {
            'title': 'Data Scientist',
            'company': 'TechCorp',
            'url': job_url,
            'description': 'Looking for a Data Scientist with Python and ML experience...',
            'location': 'Berlin, Germany'
        }
        
        # Score it
        scored = self.matcher.score_jobs([job])[0]
        
        # Show analysis
        console.print(f"\n[bold]Match Score: {scored['match_score']}%[/bold]")
        console.print(f"Skills Matched: {', '.join(scored['skills_matched'])}")
        console.print(f"Skills Missing: {', '.join(scored['skills_missing'][:5])}")
        
        if scored['red_flags']:
            console.print(f"[red]Red Flags: {', '.join(scored['red_flags'])}[/red]")
        
        if Confirm.ask("\nGenerate application materials?"):
            requirements = self.extractor.extract_requirements(job.get('description', ''))
            resume = self.resume_gen.customize_for_job(job, requirements)
            letter = self.letter_gen.generate_cover_letter(job, requirements)
            console.print("[green]✓ Application materials generated![/green]")
    
    def track_followups(self):
        """Check and display pending follow-ups"""
        followups = self.tracker.get_pending_followups()
        
        if followups:
            console.print("\n[bold yellow]📬 Follow-ups Needed:[/bold yellow]\n")
            for f in followups:
                console.print(f"• {f['company']} - {f['position']}")
                console.print(f"  Applied {f['days_ago']} days ago")
                console.print()
        else:
            console.print("[green]✓ No follow-ups needed right now[/green]")

@click.command()
@click.option('--full', is_flag=True, help='Run full pipeline')
@click.option('--analyze', type=str, help='Analyze specific job URL')
@click.option('--followups', is_flag=True, help='Check pending follow-ups')
@click.option('--dashboard', is_flag=True, help='Show application dashboard')
def main(full, analyze, followups, dashboard):
    """JobHunt - Your intelligent job search assistant"""
    
    app = JobHunt()
    
    if full:
        app.run_full_pipeline()
    elif analyze:
        app.quick_analyze(analyze)
    elif followups:
        app.track_followups()
    elif dashboard:
        app.tracker.display_dashboard()
    else:
        # Interactive mode
        console.print("\n[bold]Choose an option:[/bold]")
        console.print("1. Run full job search pipeline")
        console.print("2. Analyze specific job")
        console.print("3. Check follow-ups")
        console.print("4. View dashboard")
        
        choice = Prompt.ask("Enter your choice", choices=['1', '2', '3', '4'])
        
        if choice == '1':
            app.run_full_pipeline()
        elif choice == '2':
            app.quick_analyze()
        elif choice == '3':
            app.track_followups()
        elif choice == '4':
            app.tracker.display_dashboard()

if __name__ == "__main__":
    main()