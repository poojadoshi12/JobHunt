import spacy
import re
from collections import Counter
from rich.console import Console

console = Console()

class RequirementsExtractor:
    def __init__(self):
        """Initialize spaCy for NER and text processing"""
        console.print("[yellow]Loading spaCy model...[/yellow]")
        self.nlp = spacy.load("en_core_web_lg")
        
        # Common requirement patterns
        self.requirement_patterns = [
            r"required:?\s*(.*?)(?:\.|$)",
            r"must have:?\s*(.*?)(?:\.|$)",
            r"requirements:?\s*(.*?)(?:\.|$)",
            r"qualifications:?\s*(.*?)(?:\.|$)",
            r"you['']ll need:?\s*(.*?)(?:\.|$)",
            r"we['']re looking for:?\s*(.*?)(?:\.|$)"
        ]
        
        # Skills database
        self.tech_skills = {
            'programming': ['python', 'java', 'javascript', 'typescript', 'c++', 'c#', 'ruby', 'go', 'rust', 'scala', 'kotlin'],
            'ml_frameworks': ['tensorflow', 'pytorch', 'keras', 'scikit-learn', 'xgboost', 'lightgbm'],
            'data_tools': ['pandas', 'numpy', 'spark', 'hadoop', 'airflow', 'kafka'],
            'databases': ['sql', 'postgresql', 'mysql', 'mongodb', 'redis', 'cassandra'],
            'cloud': ['aws', 'gcp', 'azure', 'docker', 'kubernetes'],
            'web': ['react', 'angular', 'vue', 'django', 'flask', 'fastapi', 'node.js']
        }
        
    def extract_requirements(self, job_description):
        """Extract structured requirements from job description"""
        if not job_description:
            return {}
            
        doc = self.nlp(job_description.lower())
        
        requirements = {
            'technical_skills': self._extract_technical_skills(doc),
            'soft_skills': self._extract_soft_skills(doc),
            'experience_years': self._extract_experience_years(job_description),
            'education': self._extract_education(doc),
            'certifications': self._extract_certifications(doc),
            'responsibilities': self._extract_responsibilities(doc),
            'nice_to_have': self._extract_nice_to_have(job_description)
        }
        
        return requirements
    
    def _extract_technical_skills(self, doc):
        """Extract technical skills mentioned"""
        found_skills = {}
        
        for category, skills in self.tech_skills.items():
            found = []
            for skill in skills:
                if skill in doc.text:
                    found.append(skill)
            if found:
                found_skills[category] = found
        
        return found_skills
    
    def _extract_soft_skills(self, doc):
        """Extract soft skills"""
        soft_skills_keywords = [
            'communication', 'teamwork', 'leadership', 'problem-solving',
            'analytical', 'creative', 'organized', 'detail-oriented',
            'self-motivated', 'collaborative', 'agile', 'adaptable'
        ]
        
        found = []
        for skill in soft_skills_keywords:
            if skill in doc.text:
                found.append(skill)
        
        return found
    
    def _extract_experience_years(self, text):
        """Extract years of experience required"""
        patterns = [
            r'(\d+)\+?\s*years?\s*(?:of\s*)?experience',
            r'(\d+)\+?\s*years?\s*(?:of\s*)?professional',
            r'(\d+)\+?\s*years?\s*in'
        ]
        
        for pattern in patterns:
            match = re.search(pattern, text.lower())
            if match:
                return int(match.group(1))
        
        return 0
    
    def _extract_education(self, doc):
        """Extract education requirements"""
        education_keywords = {
            'phd': ['phd', 'doctorate', 'doctoral'],
            'masters': ['master', 'msc', 'ms', 'ma', 'mba'],
            'bachelors': ['bachelor', 'bsc', 'bs', 'ba', 'undergraduate'],
            'degree': ['degree', 'diploma']
        }
        
        found = []
        for level, keywords in education_keywords.items():
            for keyword in keywords:
                if keyword in doc.text:
                    found.append(level)
                    break
        
        return list(set(found))
    
    def _extract_certifications(self, doc):
        """Extract certification requirements"""
        cert_patterns = [
            'aws certified', 'google certified', 'azure certified',
            'pmp', 'scrum master', 'cisco', 'comptia', 'certified'
        ]
        
        found = []
        for cert in cert_patterns:
            if cert in doc.text:
                found.append(cert)
        
        return found
    
    def _extract_responsibilities(self, doc):
        """Extract key responsibilities"""
        resp_keywords = ['will', 'responsible for', 'duties include', 'you\'ll']
        responsibilities = []
        
        for sent in doc.sents:
            for keyword in resp_keywords:
                if keyword in sent.text:
                    responsibilities.append(sent.text.strip())
                    break
        
        return responsibilities[:5]  # Top 5 responsibilities
    
    def _extract_nice_to_have(self, text):
        """Extract nice-to-have requirements"""
        nice_patterns = [
            r"nice to have:?\s*(.*?)(?:\.|$)",
            r"bonus:?\s*(.*?)(?:\.|$)",
            r"preferred:?\s*(.*?)(?:\.|$)",
            r"plus:?\s*(.*?)(?:\.|$)"
        ]
        
        nice_to_have = []
        for pattern in nice_patterns:
            matches = re.findall(pattern, text.lower(), re.IGNORECASE)
            nice_to_have.extend(matches)
        
        return nice_to_have