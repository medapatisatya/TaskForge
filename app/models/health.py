from datetime import datetime
from pydantic import BaseModel


class LivenessProbe(BaseModel):
    status: str = "OK"
    version: str = "0.1.0"
    date_time: datetime = datetime.now()