from app import db
from datetime import datetime

class TrainingSession(db.Model):
    """Training session for AI agents"""
    __tablename__ = 'training_sessions'
    
    id = db.Column(db.Integer, primary_key=True)
    name = db.Column(db.String(100), nullable=False)
    description = db.Column(db.Text, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    completed_at = db.Column(db.DateTime, nullable=True)
    status = db.Column(db.String(20), default='in_progress')  # in_progress, completed, failed
    
    # Foreign keys
    company_id = db.Column(db.Integer, db.ForeignKey('companies.id'), nullable=False)
    agent_id = db.Column(db.Integer, db.ForeignKey('agents.id'), nullable=False)
    
    # Relationships
    items = db.relationship('TrainingSessionItem', backref='session', lazy=True, cascade='all, delete-orphan')
    
    def __repr__(self):
        return f'<TrainingSession {self.id}: {self.name}>'

class TrainingSessionItem(db.Model):
    """Individual training item within a session"""
    __tablename__ = 'training_session_items'
    
    id = db.Column(db.Integer, primary_key=True)
    question = db.Column(db.Text, nullable=False)
    answer = db.Column(db.Text, nullable=False)
    category = db.Column(db.String(100), nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    
    # Foreign keys
    session_id = db.Column(db.Integer, db.ForeignKey('training_sessions.id'), nullable=False)
    
    def __repr__(self):
        return f'<TrainingItem {self.id}: {self.question[:30]}...>'