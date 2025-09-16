import requests
from bs4 import BeautifulSoup
import json
from rich.console import Console

console = Console()

class CompanyResearcher:
    def __init__(self):
        """Initialize researcher"""
        self.headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
        }
    
    def research_company(self, company_name):
        """Research company information"""
        console.print(f"\n[bold yellow]🔍 Researching {company_name}...[/bold yellow]")
        
        research = {
            'company': company_name,
            'website': self._find_website(company_name),
            'industry': self._guess_industry(company_name),
            'size': self._estimate_size(company_name),
            'tech_stack': self._find_tech_stack(company_name),
            'recent_news': self._find_recent_news(company_name),
            'interview_questions': self._find_interview_questions(company_name)
        }
        
        self._save_research(research)
        
        return research
    
    def _find_website(self, company):
        """Find company website"""
        # Simple Google search simulation
        search_url = f"https://www.google.com/search?q={company.replace(' ', '+')}+official+website"
        
        try:
            # In reality, you'd parse Google results or use an API
            # For now, return a placeholder
            return f"https://www.{company.lower().replace(' ', '')}.com"
        except:
            return "Not found"
    
    def _guess_industry(self, company):
        """Guess company industry based on name/description"""
        tech_keywords = ['tech', 'software', 'ai', 'data', 'cloud', 'digital']
        fintech_keywords = ['bank', 'finance', 'pay', 'capital', 'invest']
        
        company_lower = company.lower()
        
        for keyword in tech_keywords:
            if keyword in company_lower:
                return "Technology"
        
        for keyword in fintech_keywords:
            if keyword in company_lower:
                return "Fintech"
        
        return "General"
    
    def _estimate_size(self, company):
        """Estimate company size"""
        # In reality, you'd scrape LinkedIn or use an API
        # Placeholder logic
        if any(word in company.lower() for word in ['corp', 'international', 'global']):
            return "Enterprise (1000+)"
        elif any(word in company.lower() for word in ['labs', 'studio', 'ventures']):
            return "Startup (1-50)"
        else:
            return "Mid-size (50-1000)"
    
    def _find_tech_stack(self, company):
        """Find company tech stack"""
        # Placeholder - in reality use BuiltWith API or similar
        common_stacks = {
            'default': ['Python', 'JavaScript', 'React', 'AWS', 'PostgreSQL'],
            'enterprise': ['Java', 'Spring', 'Oracle', 'Azure'],
            'startup': ['Node.js', 'React', 'MongoDB', 'Docker', 'Kubernetes']
        }
        
        size = self._estimate_size(company)
        if 'Enterprise' in size:
            return common_stacks['enterprise']
        elif 'Startup' in size:
            return common_stacks['startup']
        else:
            return common_stacks['default']
    
    def _find_recent_news(self, company):
        """Find recent company news"""
        # Placeholder - in reality scrape news sites
        return [
            f"{company} announces new product launch",
            f"{company} raises funding round",
            f"{company} expands to new markets"
        ]
    
    def _find_interview_questions(self, company):
        """Find common interview questions"""
        # Common questions for tech companies
        return [
            "Tell me about yourself and why you want to work here",
            "Describe a challenging technical problem you solved",
            "How do you stay updated with new technologies?",
            "Where do you see yourself in 5 years?",
            f"Why do you want to work at {company}?"
        ]
    
    def _save_research(self, research):
        """Save research to file"""
        filename = f"data/applications/research_{research['company'].replace(' ', '_')}.json"
        
        with open(filename, 'w') as f:
            json.dump(research, f, indent=2)
        
        console.print(f"[green]✓ Research saved to {filename}[/green]")