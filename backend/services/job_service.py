from models.job import JobModel

class JobService:
    def __init__(self, db):
        self.model = JobModel(db.jobs)

    async def create_job(self, job_data):
        return await self.model.create_job(job_data)

    async def get_job(self, job_id):
        return await self.model.get_job(job_id)

    async def update_job(self, job_id, update_data):
        return await self.model.update_job(job_id, update_data)
