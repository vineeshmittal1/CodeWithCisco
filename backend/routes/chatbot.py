from fastapi import APIRouter, HTTPException
from typing import Dict, Any
from datetime import datetime
from database import workflows_collection, ledger_collection
from models import ServiceCategory, TicketStatus
import uuid

router = APIRouter()

@router.post("/chatbot/create-ticket")
async def create_ticket_from_chat(request: Dict[str, Any]):
    """
    Create a ticket based on chatbot conversation
    Expected format: {
        "product_type": "fridge",
        "issue_description": "My smart fridge is not cooling properly",
        "customer_country": "DE",
        "customer_email": "user@example.com",
        "urgency": "high",
        "device_info": {...}
    }
    """
    
    # Extract issue classification (you could use NLP here)
    issue_description = request.get("issue_description", "")
    product_type = request.get("product_type", "fridge")
    fault_type = classify_issue_type(issue_description)
    
    # Create ticket
    ticket = {
        "_id": str(uuid.uuid4()),
        "problem": issue_description,
        "product_type": product_type,
        "fault_type": fault_type,
        "customer_country": request.get("customer_country"),
        "customer_email": request.get("customer_email"),
        "status": TicketStatus.OPEN,
        "urgency": request.get("urgency", "medium"),
        "device_info": request.get("device_info", {}),
        "created_at": datetime.utcnow(),
        "created_via": "chatbot",
        "assigned_agents": [],
        "workflow_steps": []
    }
    
    # Insert ticket
    result = await workflows_collection.insert_one(ticket)
    
    # Log ticket creation
    await ledger_collection.insert_one({
        "timestamp": datetime.utcnow(),
        "event_type": "ticket_created",
        "entity_id": ticket["_id"],
        "details": {
            "source": "chatbot",
            "product_type": product_type,
            "fault_type": fault_type,
            "customer_country": request.get("customer_country"),
            "urgency": request.get("urgency", "medium")
        },
        "hash": f"ticket_{ticket['_id']}_{datetime.utcnow().timestamp()}"
    })
    
    return {
        "ticket_id": ticket["_id"],
        "message": f"Ticket created successfully for {product_type} {fault_type} issue",
        "product_type": product_type,
        "fault_type": fault_type,
        "next_step": "Select agents",
        "recommend_agents_url": f"/agents/recommend?product_type={product_type}&country={request.get('customer_country')}"
    }

@router.post("/chatbot/update-ticket")
async def update_ticket_description(ticket_id: str, new_description: str):
    """Allow user to modify ticket description before finalizing"""
    
    # Find ticket
    ticket = await workflows_collection.find_one({"_id": ticket_id})
    if not ticket:
        raise HTTPException(status_code=404, detail="Ticket not found")
    
    # Re-classify with new description
    new_fault_type = classify_issue_type(new_description)
    
    # Update ticket
    await workflows_collection.update_one(
        {"_id": ticket_id},
        {"$set": {
            "problem": new_description,
            "fault_type": new_fault_type,
            "updated_at": datetime.utcnow()
        }}
    )
    
    return {
        "ticket_id": ticket_id,
        "message": "Ticket updated successfully",
        "new_fault_type": new_fault_type,
        "updated_description": new_description
    }

def classify_issue_type(description: str) -> ServiceCategory:
    """
    Simple rule-based classification of issue type
    In production, you'd use NLP/ML for better classification
    """
    description_lower = description.lower()
    
    if any(word in description_lower for word in ["not cooling", "temperature", "warm", "hot", "cold", "compressor", "broken", "cracked", "damaged"]):
        return ServiceCategory.REPAIR
    elif any(word in description_lower for word in ["replace", "parts", "component"]):
        return ServiceCategory.PARTS
    elif any(word in description_lower for word in ["diagnose", "check", "what's wrong", "problem", "issue"]):
        return ServiceCategory.DIAGNOSIS
    elif any(word in description_lower for word in ["delivery", "shipping", "transport", "pickup"]):
        return ServiceCategory.LOGISTICS
    elif any(word in description_lower for word in ["warranty", "guarantee", "covered"]):
        return ServiceCategory.WARRANTY
    else:
        return ServiceCategory.DIAGNOSIS  # Default to diagnosis

@router.get("/chatbot/conversation-flow")
async def get_conversation_flow():
    """
    Returns the chatbot conversation flow for the frontend
    """
    return {
        "steps": [
            {
                "step": 1,
                "question": "What type of appliance needs repair?",
                "type": "select",
                "field": "product_type",
                "options": ["fridge", "oven", "microwave", "washing_machine"]
            },
            {
                "step": 2,
                "question": "What issue are you experiencing with your device?",
                "type": "text_input",
                "field": "issue_description"
            },
            {
                "step": 3,
                "question": "What country are you located in?",
                "type": "select",
                "field": "customer_country",
                "options": ["DE", "IN", "BR", "JP", "US", "AU", "CA", "CN", "ES", "FR", "GB", "IT", "KR", "NL", "SG"]
            },
            {
                "step": 4,
                "question": "How urgent is this issue?",
                "type": "select",
                "field": "urgency",
                "options": ["low", "medium", "high"]
            },
            {
                "step": 5,
                "question": "Please provide your email for updates:",
                "type": "email_input",
                "field": "customer_email"
            }
        ],
        "completion_message": "Thank you! I'll create a ticket and show you available repair agents."
    }
