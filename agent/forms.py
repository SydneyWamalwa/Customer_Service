from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, BooleanField, SubmitField
from wtforms.validators import DataRequired, Length

class AgentForm(FlaskForm):
    """Form for creating and editing agents"""
    name = StringField('Agent Name', validators=[DataRequired(), Length(min=2, max=100)])
    description = TextAreaField('Description', validators=[Length(max=500)])
    system_instructions = TextAreaField('System Instructions', 
                                      validators=[Length(max=2000)],
                                      description="Special instructions for how the agent should behave")
    submit = SubmitField('Save Agent')

class ApprovalForm(FlaskForm):
    """Form for approving or rejecting agent responses"""
    is_approved = BooleanField('Approve Response')
    modified_response = TextAreaField('Modified Response', validators=[Length(max=2000)])
    submit = SubmitField('Submit Decision')