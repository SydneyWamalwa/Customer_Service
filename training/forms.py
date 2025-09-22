from flask_wtf import FlaskForm
from flask_wtf.file import FileField, FileRequired, FileAllowed
from wtforms import StringField, TextAreaField, SelectField, SubmitField, FieldList, FormField
from wtforms.validators import DataRequired, Length
from agent.models import Agent

class TrainingItemForm(FlaskForm):
    """Form for a single training item (question/answer pair)"""
    question = TextAreaField('Question', validators=[DataRequired(), Length(max=1000)])
    answer = TextAreaField('Answer', validators=[DataRequired(), Length(max=2000)])
    category = StringField('Category', validators=[Length(max=100)])

class TrainingSessionForm(FlaskForm):
    """Form for creating a training session"""
    name = StringField('Session Name', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[Length(max=500)])
    agent_id = SelectField('Agent', coerce=int, validators=[DataRequired()])
    submit = SubmitField('Create Session')
    
    def __init__(self, *args, company_id=None, **kwargs):
        super(TrainingSessionForm, self).__init__(*args, **kwargs)
        if company_id:
            self.agent_id.choices = [
                (agent.id, agent.name) for agent in 
                Agent.query.filter_by(company_id=company_id).all()
            ]

class BulkTrainingForm(FlaskForm):
    """Form for adding multiple training items at once"""
    items = FieldList(FormField(TrainingItemForm), min_entries=1)
    submit = SubmitField('Add Training Data')

class CSVUploadForm(FlaskForm):
    """Form for uploading CSV training data"""
    file = FileField('CSV File', validators=[FileRequired(), FileAllowed(['csv'], 'CSV files only!')])
    submit = SubmitField('Upload CSV')