from motor.motor_asyncio import AsyncIOMotorCollection

class JobModel:
    def __init__(self, collection: AsyncIOMotorCollection):
        self.collection = collection

    async def create_job(self, job_data: dict):
        return await self.collection.insert_one(job_data)

    async def get_job(self, job_id):
        return await self.collection.find_one({"_id": job_id})

    async def update_job(self, job_id, update_data: dict):
        return await self.collection.update_one({"_id": job_id}, {"$set": update_data})
