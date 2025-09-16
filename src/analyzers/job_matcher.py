from sentence_transformers import SentenceTransformer
from sklearn.metrics.pairwise import cosine_similarity
import numpy as np
import json
from rich.console import Console
from rich.progress import track
import re

console = Console()

class JobMatcher:
    def __init__(self, profile_path='config/profile.json'):
        """Initialize BERT model for semantic matching"""
        console.print("[yellow]Loading BERT model... (this may take a minute)[/yellow]")
        self.model = SentenceTransformer('all-MiniLM-L6-v2')
        
        with open(profile_path, 'r') as f:
            self.profile = json.load(f)
        
        # Pre-compute profile embeddings
        self.profile_text = self._create_profile_text()
        self.profile_embedding = self.model.encode([self.profile_text])
        
        console.print("[green]✓ NLP Analyzer ready![/green]")
    
    def _create_profile_text(self):
        """Convert profile to text for embedding"""
        text_parts = []
        
        # Add roles
        text_parts.append("Seeking roles: " + ", ".join(self.profile['target_roles']))
        
        # Add skills
        all_skills = []
        for category, skills in self.profile['skills'].items():
            all_skills.extend(skills)
        text_parts.append("Skills: " + ", ".join(all_skills))
        
        # Add keywords
        text_parts.append("Keywords: " + ", ".join(self.profile['keywords_to_match']))
        
        return " ".join(text_parts)
    
    def score_jobs(self, jobs):
        """Score all jobs against profile"""
        console.print("\n[bold cyan]🔍 Analyzing Jobs with NLP...[/bold cyan]\n")
        
        scored_jobs = []
        
        for job in track(jobs, description="Scoring jobs..."):
            score_data = self._score_single_job(job)
            job.update(score_data)
            scored_jobs.append(job)
        
        # Sort by score
        scored_jobs.sort(key=lambda x: x['match_score'], reverse=True)
        
        self._display_top_matches(scored_jobs[:10])
        
        return scored_jobs
    
    def _score_single_job(self, job):
        """Score a single job"""
        # Create job text
        job_text = f"{job['title']} {job['company']} {job.get('description', '')}"
        
        # Semantic similarity using BERT
        job_embedding = self.model.encode([job_text])
        semantic_score = cosine_similarity(self.profile_embedding, job_embedding)[0][0]
        
        # Keyword matching
        keyword_score = self._calculate_keyword_score(job_text)
        
        # Skills matching
        skills_data = self._match_skills(job_text)
        
        # Red flags check
        red_flags = self._check_red_flags(job_text)
        
        # Calculate final score
        final_score = (
            semantic_score * 0.4 +  # 40% weight to semantic similarity
            keyword_score * 0.3 +    # 30% to keywords
            skills_data['match_rate'] * 0.3  # 30% to skills
        )
        
        # Penalize for red flags
        if red_flags:
            final_score *= 0.7
        
        return {
            'match_score': round(final_score * 100, 2),
            'semantic_score': round(semantic_score * 100, 2),
            'keyword_score': round(keyword_score * 100, 2),
            'skills_matched': skills_data['matched'],
            'skills_missing': skills_data['missing'],
            'skills_match_rate': round(skills_data['match_rate'] * 100, 2),
            'red_flags': red_flags
        }
    
    def _calculate_keyword_score(self, text):
        """Calculate keyword matching score"""
        text_lower = text.lower()
        matches = 0
        
        for keyword in self.profile['keywords_to_match']:
            if keyword.lower() in text_lower:
                matches += 1
        
        return matches / len(self.profile['keywords_to_match']) if self.profile['keywords_to_match'] else 0
    
    def _match_skills(self, text):
        """Match skills from profile"""
        text_lower = text.lower()
        all_skills = []
        
        for category, skills in self.profile['skills'].items():
            all_skills.extend(skills)
        
        matched = []
        missing = []
        
        for skill in all_skills:
            if skill.lower() in text_lower:
                matched.append(skill)
            else:
                missing.append(skill)
        
        return {
            'matched': matched,
            'missing': missing,
            'match_rate': len(matched) / len(all_skills) if all_skills else 0
        }
    
    def _check_red_flags(self, text):
        """Check for keywords to avoid"""
        text_lower = text.lower()
        red_flags = []
        
        for flag in self.profile['keywords_to_avoid']:
            if flag.lower() in text_lower:
                red_flags.append(flag)
        
        # Additional red flags
        if "senior" in text_lower and "junior" not in text_lower:
            red_flags.append("Senior position")
        
        if re.search(r'\b\d{2,}\+?\s*years?\b', text_lower):
            red_flags.append("High experience requirement")
        
        return red_flags
    
    def _display_top_matches(self, jobs):
        """Display top matching jobs"""
        console.print("\n[bold green]🎯 Top Job Matches:[/bold green]\n")
        
        for i, job in enumerate(jobs[:5], 1):
            console.print(f"[bold]{i}. {job['title']} at {job['company']}[/bold]")
            console.print(f"   Match Score: [green]{job['match_score']}%[/green]")
            console.print(f"   Location: {job['location']}")
            console.print(f"   Skills Matched: {', '.join(job['skills_matched'][:5])}")
            if job['red_flags']:
                console.print(f"   ⚠️  Red Flags: [red]{', '.join(job['red_flags'])}[/red]")
            console.print()