from datetime import datetime

from pydantic import BaseModel, ConfigDict

class SavedJobResponse(BaseModel):
    id: int
    candidate_id: int
    job_id: int
    saved_at: datetime

    model_config = ConfigDict(from_attributes=True)