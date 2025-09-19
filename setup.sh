### **Step 6.3: Create Setup Script**

Create `setup.sh`:
```bash
#!/bin/bash

echo "🚀 Setting up JobHuntAI..."

# Create virtual environment
python -m venv venv
source venv/bin/activate

# Install requirements
pip install -r requirements.txt

# Download spaCy model
python -m spacy download en_core_web_lg

# Create necessary directories
mkdir -p data/resumes
mkdir -p data/job_descriptions  
mkdir -p data/applications
mkdir -p config

# Create sample profile if doesn't exist
if [ ! -f config/profile.json ]; then
    cp config/profile.example.json config/profile.json
    echo "✓ Created profile.json - Please update with your information"
fi

# Initialize database
python -c "from src.database.models import Base, engine; Base.metadata.create_all(engine)"

echo "✅ Setup complete! Run 'python main.py' to start"