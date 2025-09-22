import csv
import io
from flask import Blueprint, render_template, redirect, url_for, request, flash, jsonify
from flask_login import login_required, current_user
from app import db
from agent.models import Agent, TrainingData
from .models import TrainingSession, TrainingSessionItem
from .forms import TrainingSessionForm, BulkTrainingForm, CSVUploadForm
from datetime import datetime

# Create blueprint
training_bp = Blueprint('training', __name__, url_prefix='/training')

@training_bp.route('/')
@login_required
def training_list():
    """List all training sessions for the current company"""
    sessions = TrainingSession.query.filter_by(company_id=current_user.id)\
        .order_by(TrainingSession.created_at.desc()).all()
    
    return render_template('training/list.html', title='Training Sessions', sessions=sessions)

@training_bp.route('/create', methods=['GET', 'POST'])
@login_required
def create_session():
    """Create a new training session"""
    form = TrainingSessionForm(company_id=current_user.id)
    
    if form.validate_on_submit():
        # Create new training session
        session = TrainingSession(
            name=form.name.data,
            description=form.description.data,
            company_id=current_user.id,
            agent_id=form.agent_id.data
        )
        
        db.session.add(session)
        db.session.commit()
        
        flash(f'Training session "{session.name}" created successfully!', 'success')
        return redirect(url_for('training.session_detail', session_id=session.id))
    
    return render_template('training/create.html', title='Create Training Session', form=form)

@training_bp.route('/<int:session_id>')
@login_required
def session_detail(session_id):
    """View training session details"""
    session = TrainingSession.query.get_or_404(session_id)
    
    # Ensure session belongs to current company
    if session.company_id != current_user.id:
        flash('You do not have permission to view this training session.', 'danger')
        return redirect(url_for('training.training_list'))
    
    # Get training items
    items = TrainingSessionItem.query.filter_by(session_id=session.id).all()
    
    return render_template('training/detail.html', 
                           title=f'Training Session: {session.name}', 
                           session=session, 
                           items=items)

@training_bp.route('/<int:session_id>/add-items', methods=['GET', 'POST'])
@login_required
def add_items(session_id):
    """Add training items to a session"""
    session = TrainingSession.query.get_or_404(session_id)
    
    # Ensure session belongs to current company
    if session.company_id != current_user.id:
        flash('You do not have permission to modify this training session.', 'danger')
        return redirect(url_for('training.training_list'))
    
    form = BulkTrainingForm()
    
    if form.validate_on_submit():
        # Add training items
        for item_form in form.items.data:
            item = TrainingSessionItem(
                question=item_form['question'],
                answer=item_form['answer'],
                category=item_form['category'],
                session_id=session.id
            )
            db.session.add(item)
        
        db.session.commit()
        
        flash(f'{len(form.items.data)} training items added successfully!', 'success')
        return redirect(url_for('training.session_detail', session_id=session.id))
    
    return render_template('training/add_items.html', 
                           title=f'Add Training Items: {session.name}', 
                           session=session, 
                           form=form)

@training_bp.route('/<int:session_id>/upload-csv', methods=['GET', 'POST'])
@login_required
def upload_csv(session_id):
    """Upload CSV file with training data"""
    session = TrainingSession.query.get_or_404(session_id)
    
    # Ensure session belongs to current company
    if session.company_id != current_user.id:
        flash('You do not have permission to modify this training session.', 'danger')
        return redirect(url_for('training.training_list'))
    
    form = CSVUploadForm()
    
    if form.validate_on_submit():
        # Process CSV file
        csv_file = request.files['file']
        stream = io.StringIO(csv_file.stream.read().decode("UTF8"), newline=None)
        csv_reader = csv.reader(stream)
        
        # Skip header row
        next(csv_reader, None)
        
        # Process rows
        count = 0
        for row in csv_reader:
            if len(row) >= 2:  # Ensure we have at least question and answer
                question = row[0].strip()
                answer = row[1].strip()
                category = row[2].strip() if len(row) > 2 else None
                
                if question and answer:  # Skip empty rows
                    item = TrainingSessionItem(
                        question=question,
                        answer=answer,
                        category=category,
                        session_id=session.id
                    )
                    db.session.add(item)
                    count += 1
        
        db.session.commit()
        
        flash(f'{count} training items imported successfully!', 'success')
        return redirect(url_for('training.session_detail', session_id=session.id))
    
    return render_template('training/upload_csv.html', 
                           title=f'Upload CSV: {session.name}', 
                           session=session, 
                           form=form)

@training_bp.route('/<int:session_id>/complete', methods=['POST'])
@login_required
def complete_session(session_id):
    """Complete a training session and apply to agent"""
    session = TrainingSession.query.get_or_404(session_id)
    
    # Ensure session belongs to current company
    if session.company_id != current_user.id:
        flash('You do not have permission to modify this training session.', 'danger')
        return redirect(url_for('training.training_list'))
    
    # Get all items in the session
    items = TrainingSessionItem.query.filter_by(session_id=session.id).all()
    
    if not items:
        flash('Cannot complete an empty training session. Please add training items first.', 'warning')
        return redirect(url_for('training.session_detail', session_id=session.id))
    
    try:
        # Add items to agent's training data
        for item in items:
            training_data = TrainingData(
                question=item.question,
                answer=item.answer,
                category=item.category,
                agent_id=session.agent_id
            )
            db.session.add(training_data)
        
        # Mark session as completed
        session.status = 'completed'
        session.completed_at = datetime.utcnow()
        
        db.session.commit()
        
        flash(f'Training session "{session.name}" completed successfully! {len(items)} items added to agent training data.', 'success')
    except Exception as e:
        db.session.rollback()
        flash(f'Error completing training session: {str(e)}', 'danger')
    
    return redirect(url_for('training.session_detail', session_id=session.id))

@training_bp.route('/<int:session_id>/delete', methods=['POST'])
@login_required
def delete_session(session_id):
    """Delete a training session"""
    session = TrainingSession.query.get_or_404(session_id)
    
    # Ensure session belongs to current company
    if session.company_id != current_user.id:
        flash('You do not have permission to delete this training session.', 'danger')
        return redirect(url_for('training.training_list'))
    
    session_name = session.name
    
    db.session.delete(session)  # This will cascade delete all items
    db.session.commit()
    
    flash(f'Training session "{session_name}" deleted successfully!', 'success')
    return redirect(url_for('training.training_list'))