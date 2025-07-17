from fastapi import APIRouter, HTTPException, Depends
from typing import List, Optional
from datetime import datetime
from uuid import uuid4
from database import db, workflows_collection
from base_models import (
    ChatTicketRequest, ChatTicketResponse, TicketCreateRequest, 
    TicketCreateResponse, ChatSession, ChatMessage
)
from services.gemini_service import GeminiService

router = APIRouter()

# Initialize Gemini service
gemini_service = GeminiService()

@router.post("/chat", response_model=ChatTicketResponse)
async def chat_ticket(request: ChatTicketRequest):
    """
    Handle chat interaction for ticket generation
    """
    # Get or create session
    session_id = request.session_id or str(uuid4())

    # Retrieve existing session or create new one
    session = await db.sessions.find_one({"_id": session_id})
    if not session:
        session = {
            "_id": session_id,
            "user_id": None,
            "created_at": datetime.now(),
            "updated_at": datetime.now(),
            "status": "active",
            "ticket_data": {},
            "messages": []
        }
        await db.sessions.insert_one(session)

    # Add user message to session
    user_message = {
        "id": str(uuid4()),
        "message": request.message,
        "is_user": True,
        "timestamp": datetime.now(),
        "session_id": session_id
    }

    # Generate response using Gemini
    context = session.get("ticket_data", {})
    gemini_response = await gemini_service.generate_ticket_from_chat(
        request.message, context
    )

    # Update session with new ticket data
    updated_ticket_data = {}
    for key in ["product_type", "customer_country", "problem"]:
        if gemini_response.get(key):
            updated_ticket_data[key] = gemini_response[key]
        elif key in context:
            updated_ticket_data[key] = context[key]

    # Create bot message
    bot_message = {
        "id": str(uuid4()),
        "message": gemini_response.get("response_message", "I'm processing your request..."),
        "is_user": False,
        "timestamp": datetime.now(),
        "session_id": session_id
    }

    # Update session in database
    await db.sessions.update_one(
        {"_id": session_id},
        {
            "$set": {
                "updated_at": datetime.now(),
                "ticket_data": updated_ticket_data
            },
            "$push": {
                "messages": {
                    "$each": [user_message, bot_message]
                }
            }
        }
    )

    # Check if ticket is complete
    is_complete = (
        gemini_response.get("confidence_score", 0) >= 0.9 and
        all(updated_ticket_data.get(field) for field in ["product_type", "customer_country", "problem"])
    )

    return ChatTicketResponse(
        response_message=gemini_response.get("response_message", ""),
        session_id=session_id,
        ticket_data=updated_ticket_data,
        is_complete=is_complete,
        suggestions=gemini_response.get("suggestions", [])
    )

@router.post("/create-ticket", response_model=TicketCreateResponse)
async def create_ticket(request: TicketCreateRequest):
    """
    Create a ticket from the chat session
    """
    # Get session
    session = await db.sessions.find_one({"_id": request.session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")
    
    ticket_data = session.get("ticket_data", {})
    
    # Validate required fields
    required_fields = ["product_type", "customer_country", "problem"]
    missing_fields = [field for field in required_fields if not ticket_data.get(field)]
    
    if missing_fields:
        raise HTTPException(
            status_code=400, 
            detail=f"Missing required fields: {', '.join(missing_fields)}"
        )
    
    # Create ticket using Gemini service
    ticket = await gemini_service.create_ticket(ticket_data)
    
    for field in ["fault_type", "urgency_level", "max_budget", "max_response_time"]:
        if field in ticket_data:
            ticket_dict[field] = ticket_data[field]
        elif field in session:
            ticket_dict[field] = session[field]
    # Save ticket to database
    ticket_dict = ticket.dict()
    ticket_dict["_id"] = ticket.id
    await workflows_collection.insert_one(ticket_dict)
    
    # Update session status
    await db.sessions.update_one(
        {"_id": request.session_id},
        {
            "$set": {
                "status": "completed",
                "updated_at": datetime.now()
            }
        }
    )
    
    return TicketCreateResponse(
        ticket_id=ticket.id,
        ticket=ticket,
        message=f"Ticket {ticket.id} has been created successfully!"
    )

@router.get("/session/{session_id}")
async def get_session(session_id: str):
    """
    Get chat session details
    """
    session = await db.sessions.find_one({"_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    return session

@router.post("/session/{session_id}/feedback")
async def provide_feedback(session_id: str, feedback: str):
    """
    Provide feedback on the generated ticket
    """
    session = await db.sessions.find_one({"_id": session_id})
    if not session:
        raise HTTPException(status_code=404, detail="Session not found")

    # Get improved ticket data using Gemini
    improved_data = await gemini_service.suggest_improvements(
        session.get("ticket_data", {}), 
        feedback
    )

    # Update session with improved data
    bot_message = {
        "id": str(uuid4()),
        "message": improved_data.get("response_message", "I've updated the ticket based on your feedback."),
        "is_user": False,
        "timestamp": datetime.now(),
        "session_id": session_id
    }

    await db.sessions.update_one(
        {"_id": session_id},
        {
            "$set": {
                "updated_at": datetime.now(),
                "ticket_data": {
                    key: value for key, value in improved_data.items() 
                    if key in ["product_type", "customer_country", "problem"]
                }
            },
            "$push": {
                "messages": bot_message
            }
        }
    )

    return {
        "message": "Feedback processed successfully",
        "updated_ticket_data": improved_data
    }
