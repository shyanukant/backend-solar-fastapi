from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func

from app.api import deps
from app.db.session import get_db
from app.models.user import User, UserRole
from app.models.project import Project, ProjectStatus
from app.models.lead import Lead, LeadFollowup
from app.schemas import stats as stats_schema
from decimal import Decimal

router = APIRouter()

@router.get("/leaderboard", response_model=stats_schema.Leaderboard)
async def get_leaderboard(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_active_admin),
) -> Any:
    """
    Get Team Analysis Leaderboard.
    Aggregates Project Profit and Lead Counts (Simulated for leads).
    """
    
    # 1. Fetch Area Managers
    am_result = await db.execute(select(User).where(User.role == UserRole.AREA_MANAGER))
    area_managers = am_result.scalars().all()
    
    am_stats_list = []
    
    for am in area_managers:
        # Get Projects
        p_res = await db.execute(select(Project).where(Project.assigned_area_manager_id == am.id))
        projects = p_res.scalars().all()
        
        # Calculate Profit
        # Profit = Total Cost - Paid to Vendor (Need vendor paid field? Assumed paid_amount is client payment)
        # Assuming profit logic: Profit = (0.20 * Total Cost) simplicity for now
        total_profit = Decimal(0)
        project_count = len(projects)
        for p in projects:
            if p.total_cost:
                total_profit += (p.total_cost * Decimal('0.10')) # 10% Margin assumption
        
        team = tm_res.scalars().all()
        team_names = [t.full_name for t in team if t.full_name]
        
        # Calculate Leads (Count leads where Assigned AM is this AM, or assigned to their SMs)
        # Simplified: Count leads assigned to any SM in this team
        sm_ids = [t.id for t in team]
        total_leads = 0
        if sm_ids:
             # from app.models.lead import Lead # Imported at top
             stmt_leads = select(func.count(Lead.id)).where(Lead.assigned_to_id.in_(sm_ids))
             total_leads = await db.scalar(stmt_leads) or 0
        
        am_stats_list.append(stats_schema.ManagerStats(
            id=am.id,
            name=am.full_name or am.email,
            role="Area Manager",
            total_projects=project_count,
            total_leads=total_leads, 
            total_profit=total_profit,
            team_members=team_names
        ))
        
    # 2. Fetch Sales Managers
    sm_result = await db.execute(select(User).where(User.role == UserRole.SALES_MANAGER))
    sales_managers = sm_result.scalars().all()
    
    sm_stats_list = []
    for sm in sales_managers:
        sm_stats_list.append(stats_schema.ManagerStats(
            id=sm.id,
            name=sm.full_name or sm.email,
            role="Sales Manager",
            total_projects=0, # SMs don't own projects directly in this model usually
            total_leads=0,
            total_profit=Decimal(0),
            team_members=[]
        ))

    )

@router.get("/earnings")
async def get_vendor_earnings(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get vendor's monthly earnings (Chart Data).
    """
    if current_user.role != UserRole.VENDOR:
        raise HTTPException(status_code=403, detail="Only vendors can view earnings")
        
    # Fetch projects assigned to vendor with status=completed (or check paid_amount)
    stmt = select(Project).where(
        Project.assigned_vendor_id == current_user.id,
        # Project.status == ProjectStatus.COMPLETED # Or any paid status
    )
    result = await db.execute(stmt)
    projects = result.scalars().all()
    
    # Aggregate by month
    earnings_map = {} # "YYYY-MM": float
    
    for p in projects:
        # Assuming we have a 'paid_date' or just use 'created_at' for simulation if paid_amount exists
        # p.paid_amount is Decimal
        if p.paid_amount and p.paid_amount > 0:
            month_key = p.created_at.strftime("%Y-%m") # Simplify using created_at for now
            earnings_map[month_key] = earnings_map.get(month_key, 0.0) + float(p.paid_amount)
            
    labels = sorted(earnings_map.keys())
    data = [earnings_map[k] for k in labels]
    
    return {"labels": labels, "data": data}

@router.get("/am-dashboard")
async def get_am_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get Area Manager Dashboard Statistics.
    Rev, Profit, Outstanding, Leads Count.
    """
    # Verify Role
    if current_user.role not in [UserRole.AREA_MANAGER, UserRole.MANAGER, UserRole.ADMINISTRATOR]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    # 1. Projects Stats
    stmt = select(Project).where(Project.owner_id == current_user.id)
    result = await db.execute(stmt)
    projects = result.scalars().all()
    
    total_projects = len(projects)
    total_revenue = 0.0
    total_costs = 0.0
    total_client_paid = 0.0
    
    for p in projects:
        cost = float(p.total_project_cost or 0)
        v_paid = float(p.vendor_paid_amount or 0)
        c_paid = float(p.paid_amount or 0)
        
        total_revenue += cost
        total_costs += v_paid
        total_client_paid += c_paid
        
    total_profit = total_revenue - total_costs
    total_outstanding = total_revenue - total_client_paid
    
    profit_margin = (total_profit / total_revenue * 100) if total_revenue > 0 else 0
    collection_rate = (total_client_paid / total_revenue * 100) if total_revenue > 0 else 0
    
    # 2. Leads Count
    # Assuming Lead model has owner_id
    # leads_count = await db.scalar(select(func.count(Lead.id)).where(Lead.owner_id == current_user.id))
    leads_count = 0 # Placeholder until Lead model fully integrated in stats
    
    return {
        "total_projects": total_projects,
        "total_revenue": total_revenue,
        "total_costs": total_costs,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "total_client_payments": total_client_paid,
        "total_outstanding": total_outstanding,
        "collection_rate": collection_rate,
        "total_leads": leads_count
    return {
        "total_projects": total_projects,
        "total_revenue": total_revenue,
        "total_costs": total_costs,
        "total_profit": total_profit,
        "profit_margin": profit_margin,
        "total_client_payments": total_client_paid,
        "total_outstanding": total_outstanding,
        "collection_rate": collection_rate,
        "total_leads": leads_count
    }

@router.get("/sm-dashboard")
async def get_sm_dashboard_stats(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get Sales Manager Dashboard Stats.
    """
    if current_user.role not in [UserRole.SALES_MANAGER, UserRole.MANAGER, UserRole.ADMINISTRATOR]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    # 1. Leads Stats
    # Get all leads for this SM
    stmt = select(Lead).where(Lead.assigned_to_id == current_user.id)
    result = await db.execute(stmt)
    leads = result.scalars().all()
    
    total_leads = len(leads)
    converted_leads = len([l for l in leads if l.status == "converted"]) # status is enum or str
    conversion_rate = (converted_leads / total_leads * 100) if total_leads > 0 else 0.0
    
    # 2. Pending Followups (No activity > 3 days)
    # This logic is tricky in ORM without complex joins. 
    # Simplified: Get leads that are NOT converted/lost, and check last follow-up.
    # We need to query followups for these leads.
    
    pending_followups = 0
    from datetime import datetime, timedelta
    three_days_ago = datetime.utcnow() - timedelta(days=3)
    
    for lead in leads:
        if lead.status in ["converted", "lost"]:
            continue
            
        # Get last followup activity date
        # Ideally we join this in SQL but for now lazy load logic
        fu_stmt = select(LeadFollowup).where(LeadFollowup.lead_id == lead.id).order_by(desc(LeadFollowup.activity_date)).limit(1)
        fu_res = await db.execute(fu_stmt)
        last_fu = fu_res.scalars().first()
        
        if not last_fu:
            # excessive logic: if created > 3 days ago and no followups?
            if lead.created_at < three_days_ago:
                pending_followups += 1
        else:
             if last_fu.activity_date < three_days_ago:
                 pending_followups += 1
                 
    return {
        "total_leads": total_leads,
        "converted_leads": converted_leads,
        "conversion_rate": conversion_rate,
        "pending_followups": pending_followups
    }
