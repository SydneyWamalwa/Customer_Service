import os
import json
import openai
from datetime import datetime
from app import db
from .models import CustomerInteraction, TrainingData
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# Set OpenAI API key
openai.api_key = os.environ.get('OPENAI_API_KEY')

class AIAgentService:
    """Service for handling AI agent interactions and responses"""
    
    @staticmethod
    def get_agent_response(agent, customer_query):
        """Get AI response for customer query"""
        # Get agent configuration
        config = agent.get_config()
        
        # Get training data for context
        training_data = TrainingData.query.filter_by(agent_id=agent.id).all()
        
        # Prepare context from training data
        context = []
        for data in training_data:
            context.append({"question": data.question, "answer": data.answer})
        
        # Prepare system message with company-specific instructions
        system_message = f"""You are an AI customer service agent for {agent.company.name}. 
        Your name is {agent.name}. {config.get('system_instructions', '')}
        
        When responding to customers:
        1. Be polite, professional, and helpful
        2. Use the company's tone and style
        3. If you're unsure about an answer, indicate that human approval is needed
        4. Never make up information
        """
        
        # Prepare messages for API call
        messages = [
            {"role": "system", "content": system_message}
        ]
        
        # Add relevant training data as context
        for item in context[:5]:  # Limit to 5 most relevant items
            messages.append({"role": "user", "content": item["question"]})
            messages.append({"role": "assistant", "content": item["answer"]})
        
        # Add current query
        messages.append({"role": "user", "content": customer_query})
        
        # Call OpenAI API
        try:
            response = openai.ChatCompletion.create(
                model=config.get('model', 'gpt-3.5-turbo'),
                messages=messages,
                temperature=config.get('temperature', 0.7),
                max_tokens=config.get('max_tokens', 500)
            )
            
            # Extract response text
            response_text = response.choices[0].message.content
            
            # Check if response requires approval based on keywords or confidence
            requires_approval = AIAgentService._check_if_requires_approval(response_text, config)
            
            # Create interaction record
            interaction = CustomerInteraction(
                customer_query=customer_query,
                agent_response=response_text,
                requires_approval=requires_approval,
                agent_id=agent.id
            )
            
            db.session.add(interaction)
            db.session.commit()
            
            return {
                "interaction_id": interaction.id,
                "response": response_text,
                "requires_approval": requires_approval
            }
            
        except Exception as e:
            # Log error and return error message
            print(f"Error getting AI response: {str(e)}")
            return {
                "error": "Failed to get response from AI service",
                "details": str(e)
            }
    
    @staticmethod
    def _check_if_requires_approval(response_text, config):
        """Check if response requires human approval"""
        # Get approval triggers from config
        approval_triggers = config.get('approval_triggers', [])
        
        # Check for approval trigger keywords
        for trigger in approval_triggers:
            if trigger.lower() in response_text.lower():
                return True
        
        # Check for uncertainty indicators
        uncertainty_phrases = [
            "I'm not sure", "I don't know", "I'm uncertain", 
            "I need more information", "I can't answer"
        ]
        
        for phrase in uncertainty_phrases:
            if phrase.lower() in response_text.lower():
                return True
        
        # Default to requiring approval if configured
        return config.get('default_require_approval', True)
    
    @staticmethod
    def approve_interaction(interaction_id, is_approved, approved_by, modified_response=None):
        """Approve or reject an interaction"""
        interaction = CustomerInteraction.query.get(interaction_id)
        
        if not interaction:
            return {"error": "Interaction not found"}
        
        interaction.is_approved = is_approved
        interaction.approved_by = approved_by
        interaction.approval_timestamp = datetime.utcnow()
        
        if modified_response:
            interaction.final_response = modified_response
        else:
            interaction.final_response = interaction.agent_response
        
        db.session.commit()
        
        return {
            "success": True,
            "interaction_id": interaction.id,
            "is_approved": interaction.is_approved,
            "final_response": interaction.final_response
        }