from pydantic import BaseModel


class DashboardMetrics(BaseModel):
    total_tickets: int
    open_tickets: int
    resolved_today: int
    avg_resolution_time_hours: float
    csat_score: float
    ai_resolution_rate: float
    active_conversations: int
