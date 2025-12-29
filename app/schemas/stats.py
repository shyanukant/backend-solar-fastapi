from typing import List, Optional
from pydantic import BaseModel
from decimal import Decimal

class ManagerStats(BaseModel):
    id: int
    name: str
    role: str
    total_projects: int
    total_leads: int
    total_profit: Decimal
    team_members: List[str] = [] # List of names

class Leaderboard(BaseModel):
    area_managers: List[ManagerStats]
    sales_managers: List[ManagerStats]
