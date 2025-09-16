import json
from datetime import datetime
import re
from rich.console import Console

console = Console()

class CoverLetterGenerator:
    def __init__(self, profile_path='config/profile.json'):
        """Initialize with profile"""
        with open(profile_path, 'r') as f:
            self.profile = json.load(f)
    
    def generate_cover_letter(self, job, requirements, company_research=None):
        """Generate personalized cover letter"""
        console.print(f"\n[bold magenta]✉️ Generating cover letter for {job['company']}[/bold magenta]")
        
        letter = self._build_letter_structure(job, requirements, company_research)
        
        # Format the letter
        formatted = self._format_letter(letter)
        
        # Save it
        filename = self._save_letter(formatted, job)
        
        console.print(f"[green]✓ Cover letter saved to {filename}[/green]")
        
        return {
            'filename': filename,
            'text': formatted
        }
    
    def _build_letter_structure(self, job, requirements, company_research):
        """Build cover letter structure"""
        
        # Determine matching skills
        matched_skills = job.get('skills_matched', [])
        
        return {
            'date': datetime.now().strftime("%B %d, %Y"),
            'recipient': {
                'company': job['company'],
                'title': job['title']
            },
            'opening': self._generate_opening(job, company_research),
            'body_paragraphs': [
                self._generate_qualification_paragraph(job, matched_skills),
                self._generate_experience_paragraph(job, requirements),
                self._generate_passion_paragraph(job, company_research)
            ],
            'closing': self._generate_closing(job)
        }
    
    def _generate_opening(self, job, company_research):
        """Generate opening paragraph"""
        opening = f"I am writing to express my strong interest in the {job['title']} position at {job['company']}. "
        
        if job['match_score'] > 80:
            opening += f"With my background in data science and machine learning, combined with hands-on experience "
            opening += f"in {', '.join(job['skills_matched'][:2])}, I am confident I would be a valuable addition to your team."
        else:
            opening += f"My technical expertise in data analytics and proven track record of delivering "
            opening += f"ML solutions align perfectly with your requirements."
        
        return opening
    
    def _generate_qualification_paragraph(self, job, matched_skills):
        """Generate qualifications paragraph"""
        para = f"My technical qualifications directly align with your needs:\n\n"
        
        # Highlight top 3 matched skills with examples
        skill_examples = {
            'python': "• Python: Developed production ML pipelines processing 50K+ daily transactions",
            'machine learning': "• Machine Learning: Built and deployed models achieving 92% accuracy in production",
            'sql': "• SQL: Optimized complex queries reducing runtime from hours to minutes",
            'nlp': "• NLP: Implemented chatbot handling 5000+ daily queries with human-like responses",
            'tensorflow': "• TensorFlow: Developed deep learning models for computer vision applications",
            'aws': "• AWS: Deployed scalable ML solutions using EC2, S3, and Lambda"
        }
        
        for skill in matched_skills[:3]:
            skill_lower = skill.lower()
            if skill_lower in skill_examples:
                para += skill_examples[skill_lower] + "\n"
            else:
                para += f"• {skill}: Extensive hands-on experience in professional projects\n"
        
        return para
    
    def _generate_experience_paragraph(self, job, requirements):
        """Generate experience paragraph"""
        para = "In my current role as Data Science Consultant at Gravitad Systems, I have "
        
        # Tailor based on job focus
        if 'ml' in job['title'].lower():
            para += "architected and deployed multiple ML systems that directly impact business outcomes. "
            para += "For instance, I reduced video processing latency by 40% through pipeline optimization, "
            para += "enabling real-time features for 10K+ daily users. "
        elif 'data' in job['title'].lower():
            para += "transformed raw data into actionable insights that drive strategic decisions. "
            para += "I've analyzed datasets with 50K+ records, built predictive models with 87% accuracy, "
            para += "and automated reporting workflows saving 15 hours weekly. "
        else:
            para += "delivered technical solutions that combine software engineering best practices with data science. "
            para += "I've built scalable APIs, optimized algorithms for performance, "
            para += "and created full-stack applications serving thousands of users. "
        
        para += f"These experiences have prepared me to contribute immediately to {job['company']}'s objectives."
        
        return para
    
    def _generate_passion_paragraph(self, job, company_research):
        """Generate passion/culture fit paragraph"""
        para = f"I am particularly drawn to {job['company']} because of "
        
        # Generic but customizable reasons
        if 'startup' in job.get('description', '').lower():
            para += "the opportunity to make a significant impact in a fast-paced startup environment. "
            para += "Your innovative approach to solving complex problems aligns perfectly with my "
            para += "entrepreneurial mindset and desire to build cutting-edge solutions."
        else:
            para += "your reputation for technical excellence and innovation. "
            para += "The opportunity to work on challenging problems at scale while contributing to "
            para += "meaningful products excites me."
        
        # Add JobHuntAI project mention
        para += f" I've even built an AI-powered job search assistant specifically to optimize my applications "
        para += f"for roles like this, demonstrating my commitment to joining your team."
        
        return para
    
    def _generate_closing(self, job):
        """Generate closing paragraph"""
        closing = f"I am excited about the possibility of bringing my technical skills and passion for innovation "
        closing += f"to {job['company']}. I would welcome the opportunity to discuss how my background in "
        closing += f"data science and ML can contribute to your team's success. "
        closing += f"Thank you for considering my application."
        
        return closing
    
    def _format_letter(self, letter):
        """Format cover letter as text"""
        lines = []
        
        # Header
        lines.append(self.profile['personal_info']['name'])
        lines.append(self.profile['personal_info']['email'])
        lines.append(self.profile['personal_info']['phone'])
        lines.append(self.profile['personal_info']['location'])
        lines.append("")
        lines.append(letter['date'])
        lines.append("")
        
        # Recipient
        lines.append(f"Hiring Manager")
        lines.append(letter['recipient']['company'])
        lines.append("")
        
        # Salutation
        lines.append(f"Dear Hiring Team,")
        lines.append("")
        
        # Opening
        lines.append(letter['opening'])
        lines.append("")
        
        # Body paragraphs
        for para in letter['body_paragraphs']:
            lines.append(para)
            lines.append("")
        
        # Closing
        lines.append(letter['closing'])
        lines.append("")
        lines.append("Sincerely,")
        lines.append(self.profile['personal_info']['name'])
        
        return "\n".join(lines)
    
    def _save_letter(self, letter_text, job):
        """Save cover letter"""
        safe_company = re.sub(r'[^\w\s-]', '', job['company'])[:20]
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        
        filename = f"data/applications/cover_letter_{safe_company}_{timestamp}.txt"
        
        with open(filename, 'w') as f:
            f.write(letter_text)
        
        return filename