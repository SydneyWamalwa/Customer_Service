from flask import Blueprint, render_template, redirect, url_for, request, jsonify, flash
from flask_login import login_required, current_user
from app import db
from .models import Agent, CustomerInteraction
from .service import AIAgentService
from .forms import AgentForm, ApprovalForm

# Create blueprint
agent_bp = Blueprint('agent', __name__, url_prefix='/agent')

@agent_bp.route('/')
@login_required
def agent_list():
    """List all agents for the current company"""
    agents = Agent.query.filter_by(company_id=current_user.id).all()
    return render_template('agent/list.html', title='My Agents', agents=agents)

@agent_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_agent():
    """Create a new agent"""
    form = AgentForm()
    
    if form.validate_on_submit():
        # Create new agent
        agent = Agent(
            name=form.name.data,
            description=form.description.data,
            company_id=current_user.id
        )
        
        # Set default configuration
        default_config = {
            'model': 'gpt-3.5-turbo',
            'temperature': 0.7,
            'max_tokens': 500,
            'system_instructions': form.system_instructions.data,
            'approval_triggers': [],
            'default_require_approval': True
        }
        
        agent.set_config(default_config)
        
        db.session.add(agent)
        db.session.commit()
        
        flash(f'Agent "{agent.name}" created successfully!', 'success')
        return redirect(url_for('agent.agent_list'))
    
    return render_template('agent/create.html', title='Create Agent', form=form)

@agent_bp.route('/<int:agent_id>')
@login_required
def agent_detail(agent_id):
    """View agent details"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Ensure agent belongs to current company
    if agent.company_id != current_user.id:
        flash('You do not have permission to view this agent.', 'danger')
        return redirect(url_for('agent.agent_list'))
    
    # Get recent interactions
    interactions = CustomerInteraction.query.filter_by(agent_id=agent.id)\
        .order_by(CustomerInteraction.timestamp.desc()).limit(10).all()
    
    return render_template('agent/detail.html', 
                           title=f'Agent: {agent.name}', 
                           agent=agent, 
                           interactions=interactions)

@agent_bp.route('/<int:agent_id>/edit', methods=['GET', 'POST'])
@login_required
def edit_agent(agent_id):
    """Edit an existing agent"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Ensure agent belongs to current company
    if agent.company_id != current_user.id:
        flash('You do not have permission to edit this agent.', 'danger')
        return redirect(url_for('agent.agent_list'))
    
    form = AgentForm(obj=agent)
    
    if form.validate_on_submit():
        # Update agent details
        agent.name = form.name.data
        agent.description = form.description.data
        
        # Update configuration
        config = agent.get_config()
        config['system_instructions'] = form.system_instructions.data
        agent.set_config(config)
        
        db.session.commit()
        
        flash(f'Agent "{agent.name}" updated successfully!', 'success')
        return redirect(url_for('agent.agent_detail', agent_id=agent.id))
    
    # Pre-fill system instructions from config
    config = agent.get_config()
    form.system_instructions.data = config.get('system_instructions', '')
    
    return render_template('agent/edit.html', title=f'Edit Agent: {agent.name}', form=form, agent=agent)

@agent_bp.route('/<int:agent_id>/toggle-status', methods=['POST'])
@login_required
def toggle_agent_status(agent_id):
    """Toggle agent active status"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Ensure agent belongs to current company
    if agent.company_id != current_user.id:
        flash('You do not have permission to modify this agent.', 'danger')
        return redirect(url_for('agent.agent_list'))
    
    # Toggle status
    agent.is_active = not agent.is_active
    db.session.commit()
    
    status = "activated" if agent.is_active else "deactivated"
    flash(f'Agent "{agent.name}" {status} successfully!', 'success')
    
    return redirect(url_for('agent.agent_detail', agent_id=agent.id))

@agent_bp.route('/<int:agent_id>/query', methods=['POST'])
@login_required
def query_agent(agent_id):
    """Send a query to an agent"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Ensure agent belongs to current company
    if agent.company_id != current_user.id:
        return jsonify({"error": "You do not have permission to query this agent."}), 403
    
    # Get query from request
    data = request.get_json()
    customer_query = data.get('query')
    
    if not customer_query:
        return jsonify({"error": "No query provided"}), 400
    
    # Get response from AI service
    result = AIAgentService.get_agent_response(agent, customer_query)
    
    return jsonify(result)

@agent_bp.route('/interactions')
@login_required
def interaction_list():
    """List all interactions requiring approval"""
    # Get all interactions for company's agents that require approval
    pending_interactions = CustomerInteraction.query.join(Agent)\
        .filter(Agent.company_id == current_user.id,
                CustomerInteraction.requires_approval == True,
                CustomerInteraction.is_approved == None)\
        .order_by(CustomerInteraction.timestamp.desc()).all()
    
    return render_template('agent/interactions.html', 
                           title='Pending Approvals', 
                           interactions=pending_interactions)

@agent_bp.route('/interaction/<int:interaction_id>', methods=['GET', 'POST'])
@login_required
def interaction_detail(interaction_id):
    """View and approve/reject an interaction"""
    interaction = CustomerInteraction.query.get_or_404(interaction_id)
    
    # Ensure interaction belongs to current company
    if interaction.agent.company_id != current_user.id:
        flash('You do not have permission to view this interaction.', 'danger')
        return redirect(url_for('agent.interaction_list'))
    
    form = ApprovalForm(obj=interaction)
    
    if form.validate_on_submit():
        # Process approval/rejection
        is_approved = form.is_approved.data
        modified_response = form.modified_response.data if form.modified_response.data else interaction.agent_response
        
        result = AIAgentService.approve_interaction(
            interaction_id=interaction.id,
            is_approved=is_approved,
            approved_by=current_user.email,
            modified_response=modified_response
        )
        
        if 'error' in result:
            flash(f'Error: {result["error"]}', 'danger')
        else:
            action = "approved" if is_approved else "rejected"
            flash(f'Interaction {action} successfully!', 'success')
            return redirect(url_for('agent.interaction_list'))
    
    # Pre-fill the form
    form.modified_response.data = interaction.agent_response
    
    return render_template('agent/interaction_detail.html', 
                           title='Review Interaction', 
                           interaction=interaction, 
                           form=form)

@agent_bp.route('/widget/<int:agent_id>')
def widget(agent_id):
    """Public widget for customer interaction"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Only show widget if agent is active
    if not agent.is_active:
        return render_template('agent/widget_inactive.html')
    
    return render_template('agent/widget.html', agent=agent)

@agent_bp.route('/api/<int:agent_id>/query', methods=['POST'])
def api_query(agent_id):
    """Public API endpoint for querying an agent"""
    agent = Agent.query.get_or_404(agent_id)
    
    # Only allow queries if agent is active
    if not agent.is_active:
        return jsonify({"error": "This agent is currently inactive"}), 403
    
    # Get query from request
    data = request.get_json()
    customer_query = data.get('query')
    customer_id = data.get('customer_id', None)  # Optional customer identifier
    
    if not customer_query:
        return jsonify({"error": "No query provided"}), 400
    
    # Get response from AI service
    result = AIAgentService.get_agent_response(agent, customer_query)
    
    # If response requires approval, inform the client
    if result.get('requires_approval', False):
        return jsonify({
            "response": "Thank you for your query. Our team will review and respond shortly.",
            "pending_approval": True,
            "interaction_id": result.get('interaction_id')
        })
    
    return jsonify({
        "response": result.get('response'),
        "interaction_id": result.get('interaction_id')
    })