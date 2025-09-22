from app import db
from datetime import datetime
import json

class Agent(db.Model):
    """AI Customer Service Agent model"""
    __tablename__ = 'agents'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    is_active = db.Column(db.Boolean, default=True)
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    
    # Configuration and training data
    configuration = db.Column(db.Text, default='{}')
    
    # Relationships
    interactions = db.relationship('CustomerInteraction', backref='agent', lazy=True)
    training_data = db.relationship('TrainingData', backref='agent', lazy=True)
    
    def get_config(self):
        """Get agent configuration as dictionary"""
        return json.loads(self.configuration)
    
    def set_config(self, config_dict):
        """Set agent configuration from dictionary"""
        self.configuration = json.dumps(config_dict)
    
    def __repr__(self):
        return f'<Agent {self.name}>'    

class CustomerInteraction(db.Model):
    """Customer interaction with AI agent"""
    __tablename__ = 'customer_interactions'
    
    id = db.Column(db.Integer, primary_key=True)
    customer_id = db.Column(db.String(100), nullable=True)  # Optional customer identifier
    customer_query = db.Column(db.Text, nullable=False)
    agent_response = db.Column(db.Text, nullable=True)
    timestamp = db.Column(db.DateTime, default=datetime.utcnow)
    requires_approval = db.Column(db.Boolean, default=False)
    is_approved = db.Column(db.Boolean, nullable=True)  # Null means pending, True/False for approved/rejected
    approved_by = db.Column(db.String(100), nullable=True)  # Who approved/rejected
    approval_timestamp = db.Column(db.DateTime, nullable=True)
    final_response = db.Column(db.Text, nullable=True)  # Response after approval/modification
    
    # Foreign keys
    agent_id = db.Column(db.Integer, db.ForeignKey('agents.id'), nullable=False)
    
    def __repr__(self):
        return f'<Interaction {self.id}: {self.customer_query[:30]}...>'

class TrainingData(db.Model):
    """Training data for AI agents"""
    __tablename__ = 'training_data'
    
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign keys
    agent_id = db.Column(db.Integer, db.ForeignKey('agents.id'), nullable=False)
    
    def __repr__(self):
        return f'<TrainingData {self.id}: {self.question[:30]}...>'