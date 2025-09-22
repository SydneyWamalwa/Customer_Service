from flask import Blueprint, render_template, redirect, url_for
from flask_login import login_required, current_user
from app import db
from agent.models import Agent, CustomerInteraction

# Create blueprint
main_bp = Blueprint('main', __name__)

@main_bp.route('/')
def index():
    """Home page route"""
    if current_user.is_authenticated:
        return redirect(url_for('main.dashboard'))
    return render_template('main/index.html', title='AI Customer Service Agent')

@main_bp.route('/dashboard')
@login_required
def dashboard():
    """Dashboard route for authenticated companies"""
    # Get company's agents
    agents = Agent.query.filter_by(company_id=current_user.id).all()
    
    # Get recent interactions
    recent_interactions = CustomerInteraction.query.join(Agent).filter(
        Agent.company_id == current_user.id
    ).order_by(CustomerInteraction.timestamp.desc()).limit(10).all()
    
    # Get statistics
    total_agents = len(agents)
    total_interactions = CustomerInteraction.query.join(Agent).filter(
        Agent.company_id == current_user.id
    ).count()
    
    pending_approvals = CustomerInteraction.query.join(Agent).filter(
        Agent.company_id == current_user.id,
        CustomerInteraction.requires_approval == True,
        CustomerInteraction.is_approved == None
    ).count()
    
    return render_template('main/dashboard.html', 
                           title='Dashboard',
                           agents=agents,
                           recent_interactions=recent_interactions,
                           total_agents=total_agents,
                           total_interactions=total_interactions,
                           pending_approvals=pending_approvals)