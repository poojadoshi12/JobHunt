import json
from datetime import datetime
import re
from rich.console import Console

console = Console()

class ResumeCustomizer:
    def __init__(self, profile_path='config/profile.json'):
        """Initialize with your profile"""
        with open(profile_path, 'r') as f:
            self.profile = json.load(f)
        
        # Load base resume template
        self.base_resume = self._load_base_resume()
        
    def _load_base_resume(self):
        """Load your base resume structure"""
        return {
            "contact": self.profile['personal_info'],
            "summary": "Data Science professional with MSc in Data Analytics and proven track record in ML/AI solutions.",
            "experience": [
                {
                    "title": "Data Science Consultant",
                    "company": "Gravitad Systems",
                    "date": "July 2025 - Present",
                    "bullets": [
                        "Reduced video processing latency by 40% through ML pipeline optimization",
                        "Built NLP-powered chatbot handling 5000+ queries daily with 92% accuracy",
                        "Architected personalized gaming AI system increasing retention by 25%"
                    ]
                },
                {
                    "title": "Product Development Coordinator",
                    "company": "Bio-Corn",
                    "date": "March 2022 - Present",
                    "bullets": [
                        "Analyzed 50K+ data points using Python/R for product-market fit",
                        "Built predictive model with 87% accuracy for market forecasting",
                        "Automated workflows saving 15 hours/week"
                    ]
                }
            ],
            "projects": [
                {
                    "name": "JobHuntAI - Intelligent Job Search Assistant",
                    "description": "AI-powered platform using BERT/NLP for job matching",
                    "bullets": [
                        "Achieved 40% higher ATS match scores through intelligent customization",
                        "Processed 1000+ job listings daily with automated scoring algorithm",
                        "Built with Python, Transformers, PostgreSQL, and Flask"
                    ]
                }
            ],
            "skills": self.profile['skills'],
            "education": [
                {
                    "degree": "MSc Data Analytics",
                    "school": "Berlin School of Business",
                    "date": "2023-2024"
                }
            ]
        }
    
    def customize_for_job(self, job, requirements):
        """Customize resume for specific job"""
        console.print(f"\n[bold cyan]📝 Customizing resume for {job['title']} at {job['company']}[/bold cyan]")
        
        customized = self.base_resume.copy()
        
        # Customize summary
        customized['summary'] = self._customize_summary(job, requirements)
        
        # Reorder and customize experience bullets
        customized['experience'] = self._customize_experience(job, requirements)
        
        # Add relevant projects
        customized['projects'] = self._customize_projects(job, requirements)
        
        # Prioritize relevant skills
        customized['skills'] = self._prioritize_skills(requirements)
        
        # Generate the formatted resume
        resume_text = self._format_resume(customized)
        
        # Save it
        filename = self._save_resume(resume_text, job)
        
        console.print(f"[green]✓ Resume customized and saved to {filename}[/green]")
        
        return {
            'filename': filename,
            'customized_resume': customized,
            'text': resume_text
        }
    
    def _customize_summary(self, job, requirements):
        """Create targeted summary"""
        title = job['title']
        company = job['company']
        
        # Extract key skills from requirements
        key_skills = []
        if requirements and 'technical_skills' in requirements:
            for category, skills in requirements['technical_skills'].items():
                key_skills.extend(skills[:2])  # Top 2 from each category
        
        summary = f"Passionate {title} candidate with strong foundation in {', '.join(key_skills[:3])}. "
        summary += f"Proven ability to deliver data-driven solutions and optimize ML pipelines. "
        summary += f"Seeking to leverage technical expertise to drive innovation at {company}."
        
        return summary
    
    def _customize_experience(self, job, requirements):
        """Reorder experience bullets based on relevance"""
        customized_exp = []
        
        for exp in self.base_resume['experience']:
            new_exp = exp.copy()
            
            # Score each bullet point for relevance
            scored_bullets = []
            for bullet in exp['bullets']:
                score = self._score_bullet_relevance(bullet, job, requirements)
                scored_bullets.append((score, bullet))
            
            # Sort by relevance
            scored_bullets.sort(reverse=True)
            new_exp['bullets'] = [b[1] for b in scored_bullets]
            
            # Add job-specific bullet if highly relevant
            if 'ml' in job['title'].lower() or 'data' in job['title'].lower():
                new_exp['bullets'].insert(0, 
                    f"Developed production-ready ML models aligned with {job['company']} tech stack"
                )
            
            customized_exp.append(new_exp)
        
        return customized_exp
    
    def _score_bullet_relevance(self, bullet, job, requirements):
        """Score how relevant a bullet point is"""
        score = 0
        bullet_lower = bullet.lower()
        
        # Check for keyword matches
        job_text = f"{job['title']} {job.get('description', '')}".lower()
        
        keywords = ['python', 'ml', 'machine learning', 'data', 'pipeline', 
                   'optimization', 'model', 'nlp', 'api', 'automation']
        
        for keyword in keywords:
            if keyword in bullet_lower and keyword in job_text:
                score += 1
        
        return score
    
    def _customize_projects(self, job, requirements):
        """Add most relevant projects"""
        projects = self.base_resume['projects'].copy()
        
        # Always include JobHuntAI as it shows initiative
        jobhunt_project = {
            "name": "JobHuntAI - Intelligent Job Search Assistant",
            "description": f"Built specifically to optimize applications for {job['title']} roles",
            "bullets": [
                f"Implemented NLP pipeline achieving 85% match rate for {job['company']} requirements",
                "Automated resume customization reducing application time by 75%",
                f"Used {', '.join(job['skills_matched'][:3])} matching company tech stack"
            ]
        }
        
        projects[0] = jobhunt_project
        
        return projects
    
    def _prioritize_skills(self, requirements):
        """Reorder skills based on job requirements"""
        if not requirements or 'technical_skills' not in requirements:
            return self.profile['skills']
        
        prioritized = {}
        
        # First add matched skills
        for category, skills in requirements['technical_skills'].items():
            if category in self.profile['skills']:
                matched = [s for s in self.profile['skills'][category] if s.lower() in [rs.lower() for rs in skills]]
                if matched:
                    prioritized[category] = matched
        
        # Then add remaining skills
        for category, skills in self.profile['skills'].items():
            if category not in prioritized:
                prioritized[category] = skills
        
        return prioritized
    
    def _format_resume(self, resume_data):
        """Format resume as text"""
        lines = []
        
        # Header
        lines.append(f"{resume_data['contact']['name']}")
        lines.append(f"{resume_data['contact']['location']} | {resume_data['contact']['email']} | {resume_data['contact']['phone']}")
        lines.append(f"LinkedIn: {resume_data['contact']['linkedin']} | GitHub: {resume_data['contact']['github']}")
        lines.append("")
        
        # Summary
        lines.append("SUMMARY")
        lines.append("-" * 50)
        lines.append(resume_data['summary'])
        lines.append("")
        
        # Experience
        lines.append("EXPERIENCE")
        lines.append("-" * 50)
        for exp in resume_data['experience']:
            lines.append(f"{exp['title']} | {exp['company']} | {exp['date']}")
            for bullet in exp['bullets'][:3]:  # Top 3 bullets
                lines.append(f"• {bullet}")
            lines.append("")
        
        # Projects
        lines.append("PROJECTS")
        lines.append("-" * 50)
        for project in resume_data['projects']:
            lines.append(f"{project['name']}")
            lines.append(project['description'])
            for bullet in project['bullets']:
                lines.append(f"• {bullet}")
            lines.append("")
        
        # Skills
        lines.append("TECHNICAL SKILLS")
        lines.append("-" * 50)
        for category, skills in resume_data['skills'].items():
            lines.append(f"{category.title()}: {', '.join(skills)}")
        lines.append("")
        
        # Education
        lines.append("EDUCATION")
        lines.append("-" * 50)
        for edu in resume_data['education']:
            lines.append(f"{edu['degree']} | {edu['school']} | {edu['date']}")
        
        return "\n".join(lines)
    
    def _save_resume(self, resume_text, job):
        """Save customized resume"""
        # Create safe filename
        safe_company = re.sub(r'[^\w\s-]', '', job['company'])[:20]
        safe_title = re.sub(r'[^\w\s-]', '', job['title'])[:20]
        
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"data/resumes/resume_{safe_company}_{safe_title}_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write(resume_text)
        
        return filename