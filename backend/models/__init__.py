# Import all models from the main models.py file
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import specific models from the main models.py file
from base_models import ChatTicketRequest, ChatTicketResponse, ChatSession, TicketCreateRequest , TicketCreateResponse , ChatMessage , ChatSession  # Replace with actual model names

# Optionally, you can add other imports here if needed