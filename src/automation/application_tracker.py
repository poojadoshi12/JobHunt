from sqlalchemy.orm import sessionmaker
from src.database.models import Job, Application, Interaction, engine
from datetime import datetime, timedelta
from rich.console import Console
from rich.table import Table
import json

console = Console()
Session = sessionmaker(bind=engine)

class ApplicationTracker:
    def __init__(self):
        """Initialize tracker with database session"""
        self.session = Session()
    
    def track_application(self, job_data, resume_file, cover_letter_file):
        """Track a new application"""
        # Create application record
        application = Application(
            job_id=job_data.get('id'),
            company=job_data['company'],
            position=job_data['title'],
            date_applied=datetime.utcnow(),
            status='applied',
            resume_version=resume_file,
            cover_letter_version=cover_letter_file,
            follow_up_dates=[
                (datetime.utcnow() + timedelta(days=3)).isoformat(),  # First follow-up
                (datetime.utcnow() + timedelta(days=7)).isoformat(),  # Second follow-up
                (datetime.utcnow() + timedelta(days=14)).isoformat()  # Final follow-up
            ]
        )
        
        self.session.add(application)
        self.session.commit()
        
        console.print(f"[green]✓ Application tracked: {application.position} at {application.company}[/green]")
        
        return application.id
    
    def update_status(self, application_id, new_status, notes=None):
        """Update application status"""
        application = self.session.query(Application).filter_by(id=application_id).first()
        
        if application:
            application.status = new_status
            if notes:
                application.interview_notes = notes
            
            self.session.commit()
            console.print(f"[blue]Updated {application.company} status to: {new_status}[/blue]")
    
    def log_interaction(self, application_id, person_name, interaction_type, notes):
        """Log an interaction"""
        application = self.session.query(Application).filter_by(id=application_id).first()
        
        if application:
            interaction = Interaction(
                application_id=application_id,
                company=application.company,
                person_name=person_name,
                interaction_date=datetime.utcnow(),
                interaction_type=interaction_type,
                notes=notes
            )
            
            self.session.add(interaction)
            self.session.commit()
            
            console.print(f"[green]✓ Logged {interaction_type} with {person_name}[/green]")
    
    def get_pending_followups(self):
        """Get applications needing follow-up"""
        applications = self.session.query(Application).filter_by(
            status='applied',
            response_received=False
        ).all()
        
        followups_needed = []
        
        for app in applications:
            if app.follow_up_dates:
                dates = json.loads(app.follow_up_dates) if isinstance(app.follow_up_dates, str) else app.follow_up_dates
                for date_str in dates:
                    follow_date = datetime.fromisoformat(date_str)
                    if follow_date <= datetime.utcnow():
                        followups_needed.append({
                            'company': app.company,
                            'position': app.position,
                            'applied': app.date_applied,
                            'days_ago': (datetime.utcnow() - app.date_applied).days
                        })
                        break
        
        return followups_needed
    
    def generate_analytics(self):
        """Generate application analytics"""
        total = self.session.query(Application).count()
        
        status_counts = {}
        for status in ['applied', 'interview', 'rejected', 'offer']:
            count = self.session.query(Application).filter_by(status=status).count()
            status_counts[status] = count
        
        # Response rate
        responses = self.session.query(Application).filter_by(response_received=True).count()
        response_rate = (responses / total * 100) if total > 0 else 0
        
        # Average time to response
        responded_apps = self.session.query(Application).filter_by(response_received=True).all()
        if responded_apps:
            response_times = []
            for app in responded_apps:
                # This would need actual response date tracking
                response_times.append(7)  # Placeholder
            avg_response_time = sum(response_times) / len(response_times)
        else:
            avg_response_time = 0
        
        return {
            'total_applications': total,
            'status_breakdown': status_counts,
            'response_rate': response_rate,
            'avg_response_time': avg_response_time
        }
    
    def display_dashboard(self):
        """Display application dashboard"""
        analytics = self.generate_analytics()
        
        console.print("\n[bold cyan]📊 Application Dashboard[/bold cyan]\n")
        
        # Summary table
        table = Table(title="Application Summary")
        table.add_column("Metric", style="cyan")
        table.add_column("Value", style="magenta")
        
        table.add_row("Total Applications", str(analytics['total_applications']))
        table.add_row("Response Rate", f"{analytics['response_rate']:.1f}%")
        table.add_row("Avg Response Time", f"{analytics['avg_response_time']:.1f} days")
        
        console.print(table)
        
        # Status breakdown
        status_table = Table(title="Status Breakdown")
        status_table.add_column("Status", style="cyan")
        status_table.add_column("Count", style="magenta")
        
        for status, count in analytics['status_breakdown'].items():
            status_table.add_row(status.title(), str(count))
        
        console.print(status_table)
        
        # Pending follow-ups
        followups = self.get_pending_followups()
        if followups:
            console.print("\n[bold yellow]⚠️ Pending Follow-ups:[/bold yellow]")
            for f in followups[:5]:
                console.print(f"  • {f['company']} - {f['position']} (applied {f['days_ago']} days ago)")