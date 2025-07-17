from utils.scoring import score_agent

class FallbackService:
    def __init__(self, db):
        self.db = db

    async def find_fallback(self, original_agent, candidates):
        for candidate in candidates:
            if score_agent(original_agent, candidate):
                return candidate
        return None

    async def audit_replacement(self, job_id, agent_id, replacement_id):
        # Placeholder for audit logging
        pass
