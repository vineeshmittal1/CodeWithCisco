from pydantic import BaseModel, Field, validator
from typing import List, Dict, Optional, Union, Any
from datetime import datetime
from enum import Enum
from uuid import UUID

class AgentType(str, Enum):
    MANUFACTURER = "manufacturer"
    VENDOR = "vendor"
    REPAIR = "repair"
    LOGISTICS = "logistics"
    THIRD_PARTY = "third_party"
    AI = "ai"

class ComplianceRegion(str, Enum):
    GDPR = "gdpr"
    PDPB = "pdpb"
    LGPD = "lgpd"
    
class ServiceCategory(str, Enum):
    DIAGNOSIS = "diagnosis"
    REPAIR = "repair"
    PARTS = "parts"
    LOGISTICS = "logistics"
    WARRANTY = "warranty"

class ProductType(str, Enum):
    FRIDGE = "fridge"
    OVEN = "oven"
    MICROWAVE = "microwave"
    WASHING_MACHINE = "washing_machine"

class TicketStatus(str, Enum):
    OPEN = "open"
    ASSIGNED = "assigned"
    IN_PROGRESS = "in_progress"
    RESOLVED = "resolved"
    CLOSED = "closed"

class AgentCapability(BaseModel):
    service_type: ServiceCategory
    description: str
    certifications: List[str] = []
    parts_handled: List[str] = []  # Specific part numbers or categories
    success_rate: float = 0.0
    average_time: int  # in minutes
    cost_range: Dict[str, float]  # min/max cost for service

class AgentIn(BaseModel):
    name: str
    agent_type: AgentType
    country: str
    capabilities: List[AgentCapability]
    compliance_zones: List[ComplianceRegion]
    available_hours: Dict[str, str]  # e.g. {"monday": "9:00-17:00"}
    api_endpoint: str  # URL where this agent can be reached
    public_key: str   # For secure communication
    supported_data_formats: List[str]  # e.g. ["json", "xml"]
    max_concurrent_tasks: int = 5

class AgentOut(AgentIn):
    id: UUID
    created_at: datetime
    rating: Optional[float] = None
    trust_score: float = 1.0
    current_load: int = 0
    last_heartbeat: Optional[datetime] = None
    total_tasks_completed: int = 0
    average_response_time: Optional[float] = None  # in seconds
    status: str = "active"  # active, inactive, suspended

class Ticket(BaseModel):
    id: str
    problem: str
    class ProductType(str, Enum):
        FRIDGE = "Fridge"
        MICROWAVE = "Microwave"
        WASHING_MACHINE = "Washing-Machine"
        OVEN = "Oven"
    product_type: ProductType
    status: TicketStatus
    customer_country: str
    product_type: ProductType  # Added product type
    created_at: datetime
    assigned_agents: List[str] = []
    workflow_steps: List[Dict] = []

class TicketListResponse(BaseModel):
    tickets: List[Ticket]

class OrchestrateIn(BaseModel):
    ticket_id: str
    fault_type: str
    customer_country: str
    product_type: ProductType  # Added product type
    optimization_preference: str = "cost"  # or "time"

class DataRequirement(BaseModel):
    data_type: str
    schema: Dict[str, Any]
    required_for: List[str]  # list of actions that need this data
    sensitivity_level: str   # public, private, sensitive
    retention_period: int    # in days

class WorkflowStep(BaseModel):
    agent_id: UUID
    action: ServiceCategory
    estimated_cost: float
    estimated_time: int
    data_requirements: List[DataRequirement]
    dependencies: List[UUID] = []  # IDs of steps that must complete before this
    fallback_agent_ids: List[UUID] = []  # Backup agents if primary fails
    verification_required: bool = False
    max_retries: int = 3
    timeout: int = 3600  # in seconds

class OrchestrateOut(BaseModel):
    ticket_id: str
    workflow_steps: List[WorkflowStep]
    total_cost: float
    total_time: int
    required_contracts: List[str]

class ContractOffer(BaseModel):
    workflow_id: str
    parties: List[str]
    terms: Dict[str, Any]
    data_scope: List[str]
    duration_days: int
    compliance_requirements: List[str]

class ContractOfferResponse(BaseModel):
    contract_id: str
    status: str
    signature_requirements: List[str]

class ContractAccept(BaseModel):
    contract_id: str
    party_id: str
    signature: str

class ContractStatus(BaseModel):
    contract_id: str
    workflow_id: str
    parties: List[str]
    signed_parties: List[str]
    status: str
    terms: Dict[str, Any]
    created_at: datetime
    expires_at: datetime

class LedgerEvent(BaseModel):
    timestamp: datetime
    event_type: str
    entity_id: str
    details: Dict[str, Any]
    hash: str  # For verification

<<<<<<< Updated upstream:backend/base_models.py
# Chat Ticket Models
class ChatMessage(BaseModel):
    id: str
    message: str
    is_user: bool
    timestamp: datetime
    session_id: str

class ChatSession(BaseModel):
    id: str
    user_id: Optional[str] = None
    created_at: datetime
    updated_at: datetime
    status: str = "active"  # active, completed, abandoned
    ticket_data: Dict[str, Any] = {}
    messages: List[ChatMessage] = []

class ChatTicketRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatTicketResponse(BaseModel):
    response_message: str
    session_id: str
    ticket_data: Dict[str, Any]
    is_complete: bool = False
    suggestions: List[str] = []

class TicketCreateRequest(BaseModel):
    session_id: str
    confirm_creation: bool = True

class TicketCreateResponse(BaseModel):
    ticket_id: str
    ticket: Ticket
    message: str
=======
# Agent Recommendation and Selection Models
class AgentRecommendationRequest(BaseModel):
    fault_type: ServiceCategory
    customer_country: str
    product_type: ProductType  # Added product type
    max_budget: Optional[float] = None
    max_response_time: Optional[int] = 72  # hours
    urgency_level: Optional[str] = "medium"  # low, medium, high

class AgentSelectionRequest(BaseModel):
    ticket_id: str
    selected_agent_ids: List[str]

class RankedAgent(BaseModel):
    id: str
    name: str
    agent_type: AgentType
    country: str
    ranking_score: float
    ranking_details: Dict[str, str]
    estimated_cost: Optional[float] = None
    estimated_time: Optional[int] = None
    trust_score: float
    success_rate: float
    current_load: int
    capabilities: List[AgentCapability]

class AgentRecommendationResponse(BaseModel):
    agents: List[RankedAgent]
    total_found: int
    message: Optional[str] = None
>>>>>>> Stashed changes:backend/models.py
