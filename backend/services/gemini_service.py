import os
import json
import google.generativeai as genai
from typing import Dict, Any, Optional
from datetime import datetime
from base_models import Ticket, TicketStatus
from uuid import uuid4

class GeminiService:
    def __init__(self):
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise ValueError("GEMINI_API_KEY environment variable is required")
        
        genai.configure(api_key=api_key)
        self.model = genai.GenerativeModel('gemini-2.0-flash')
    
    async def generate_ticket_from_chat(self, user_input: str, context: Dict[str, Any]) -> Dict[str, Any]:
        """
        Generate a structured ticket from user input using Gemini AI
        """
        
        # Create the prompt for Gemini
        prompt = f"""
        You are a technical support ticket generator. Based on the user's input, extract and format the following information:

        User Input: "{user_input}"
        
        Current Context: {json.dumps(context, indent=2)}
        
        Please analyze the input and provide a structured response with:
        1. product_type (must be one of: "Fridge", "Microwave", "Washing-Machine", "Oven")
        2. customer_country (extract from user input or ask if not provided)
        3. problem (a clear summary of the issue)
        4. confidence_score (0-1 indicating how confident you are about the extracted information)
        5. missing_info (list of required information that's still needed)
        6. suggestions (helpful suggestions for the user)
        
        Return the response in the following JSON format:
        {{
            "product_type": "string or null",
            "customer_country": "string or null", 
            "problem": "string or null",
            "confidence_score": 0.0,
            "missing_info": ["list of missing required fields"],
            "suggestions": ["list of suggestions for the user"],
            "response_message": "friendly message to the user"
        }}
        
        If the user is providing additional information or corrections, update the context accordingly.
        If the user confirms the ticket is ready, set confidence_score to 1.0 and ensure all required fields are filled.
        """
        
        try:
            response = self.model.generate_content(prompt)
            
            # Parse the response
            response_text = response.text.strip()
            
            # Clean up the response to extract JSON
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            result = json.loads(response_text)
            
            return result
            
        except Exception as e:
            print(f"Error generating ticket: {e}")
            return {
                "product_type": None,
                "customer_country": None,
                "problem": None,
                "confidence_score": 0.0,
                "missing_info": ["Unable to process request"],
                "suggestions": ["Please try rephrasing your request"],
                "response_message": "I'm sorry, I had trouble understanding your request. Could you please provide more details about your issue?"
            }
    
    async def create_ticket(self, ticket_data: Dict[str, Any]) -> Ticket:
        """
        Create a ticket object from the structured data
        """
        ticket = Ticket(
            id=str(uuid4()),
            problem=ticket_data["problem"],
            product_type=ticket_data["product_type"],
            status=TicketStatus.OPEN,
            customer_country=ticket_data["customer_country"],
            created_at=datetime.now(),
            assigned_agents=[],
            workflow_steps=[]
        )
        
        return ticket
    
    async def suggest_improvements(self, ticket_data: Dict[str, Any], user_feedback: str) -> Dict[str, Any]:
        """
        Suggest improvements to the ticket based on user feedback
        """
        prompt = f"""
        The user has provided feedback on the generated ticket. Please help improve the ticket based on their feedback.
        
        Current Ticket Data: {json.dumps(ticket_data, indent=2)}
        User Feedback: "{user_feedback}"
        
        Please provide an improved version of the ticket data in the same JSON format:
        {{
            "product_type": "string",
            "customer_country": "string",
            "problem": "string",
            "confidence_score": 0.0,
            "missing_info": ["list"],
            "suggestions": ["list"],
            "response_message": "friendly message acknowledging the feedback and showing the improvements"
        }}
        
        Make sure to incorporate the user's feedback and improve the ticket accordingly.
        """
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            if response_text.startswith('```json'):
                response_text = response_text[7:]
            if response_text.endswith('```'):
                response_text = response_text[:-3]
            
            result = json.loads(response_text)
            return result
            
        except Exception as e:
            print(f"Error suggesting improvements: {e}")
            return ticket_data
