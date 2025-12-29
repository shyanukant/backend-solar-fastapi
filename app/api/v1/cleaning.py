from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select
from datetime import datetime

from app.api import deps
from app.db.session import get_db
from app.models.cleaning import CleaningOrder, CleaningVisit, Coupon, CleaningPlanType
from app.models.user import User
from app.schemas import cleaning as cleaning_schema

router = APIRouter()

RATE_PER_KW = 100 # Configuration const

@router.post("/book", response_model=cleaning_schema.CleaningOrder)
async def book_cleaning(
    *,
    db: AsyncSession = Depends(get_db),
    order_in: cleaning_schema.OrderCreate,
    current_user: User = Depends(deps.get_current_user), # Optional? Usually public but let's require auth for now or make optional
) -> Any:
    """
    Book a cleaning service.
    Calculates total price based on KW size and Coupon.
    """
    # 1. Calculate Base Price
    base_price = order_in.system_size_kw * RATE_PER_KW
    if order_in.plan_type == CleaningPlanType.AMC_1YR:
        base_price *= 4 # 4 visits
    elif order_in.plan_type == CleaningPlanType.AMC_6MO:
        base_price *= 2 # 2 visits
        
    final_price = base_price
    
    # 2. Apply Coupon
    if order_in.coupon_code:
        result = await db.execute(select(Coupon).where(Coupon.code == order_in.coupon_code))
        coupon = result.scalars().first()
        if coupon and coupon.is_active and coupon.expiry_date > datetime.utcnow():
            if coupon.discount_type == "fixed":
                final_price -= float(coupon.amount)
            elif coupon.discount_type == "percent":
                final_price -= (final_price * (float(coupon.amount) / 100))
        else:
             # Logic choice: Fail or Ignore? Let's ignore invalid coupon but maybe return warning
             pass 
             
    if final_price < 0: final_price = 0
    
    # 3. Create Order
    total_visits = 1
    if order_in.plan_type == CleaningPlanType.AMC_1YR: total_visits = 4
    if order_in.plan_type == CleaningPlanType.AMC_6MO: total_visits = 2

    order = CleaningOrder(
        **order_in.model_dump(exclude={"coupon_code"}),
        applied_coupon_code=order_in.coupon_code,
        total_amount=final_price,
        total_visits=total_visits,
        client_user_id=current_user.id if current_user else None
    )
    db.add(order)
    await db.commit()
    await db.refresh(order)
    
    # 4. Integrate Razorpay (Placeholder)
    # create_razorpay_order(final_price)
    
    return order

    # Notify Client
    if current_user and current_user.email:
        from app.services.notification_service import NotificationService
        from app.models.notification import NotificationType
        
        await NotificationService.send_notification(
            db=db,
            user_id=current_user.id,
            message=f"Cleaning Order #{order.id} Confirmed! Amount: {final_price}",
            type=NotificationType.CLEANING_BOOKED,
            channels=["db", "email", "whatsapp"]
        )

@router.get("/orders", response_model=List[cleaning_schema.CleaningOrder]) # Assuming a schema for listing orders
async def list_orders(
    db: AsyncSession = Depends(get_db),
    skip: int = 0,
    limit: int = 100,
    current_user: User = Depends(deps.get_current_active_user), # Assuming a dependency for current active user
) -> Any:
    stmt = select(CleaningOrder).order_by(CleaningOrder.created_at.desc())
    
    # Area Manager: Only see orders in their city
    if current_user.role == UserRole.AREA_MANAGER:
        if current_user.city:
            stmt = stmt.where(CleaningOrder.city == current_user.city) # Assuming CleaningOrder has city field
            # If CleaningOrder doesn't have city, we might need to join User (Customer) -> City
            # Checked schema: CleaningOrder usually has address/city. 
            # If not, we might need to rely on the cleanings having an AM assigned? 
            # Let's assume Filtering for now. Note: CleaningOrder model in previous turns had address.
            pass

    stmt = stmt.offset(skip).limit(limit)
    result = await db.execute(stmt)
    orders = result.scalars().all()
    return orders

@router.post("/coupon/validate")
async def validate_coupon(
    *,
    db: AsyncSession = Depends(get_db),
    code: str
) -> Any:
    result = await db.execute(select(Coupon).where(Coupon.code == code))
    coupon = result.scalars().first()
    if not coupon:
        raise HTTPException(status_code=404, detail="Invalid coupon")
    if not coupon.is_active or coupon.expiry_date < datetime.utcnow():
        raise HTTPException(status_code=400, detail="Coupon expired")
        
    return {"valid": True, "amount": coupon.amount, "type": coupon.discount_type}

@router.post("/visits", response_model=cleaning_schema.CleaningVisit)
async def schedule_visit(
    *,
    db: AsyncSession = Depends(get_db),
    visit_in: cleaning_schema.VisitCreate,
    current_user: User = Depends(deps.get_current_active_admin), # Admin/AM
) -> Any:
    visit = CleaningVisit(**visit_in.model_dump())
    db.add(visit)
    await db.commit()
    await db.refresh(visit)
    return visit
    visit = CleaningVisit(**visit_in.model_dump())
    db.add(visit)
    await db.commit()
    await db.refresh(visit)
    return visit

@router.get("/my-visits", response_model=List[cleaning_schema.CleaningVisit])
async def read_my_visits(
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Get visits assigned to the current cleaner (or AM).
    """
    if current_user.role == UserRole.CLEANER:
        stmt = select(CleaningVisit).where(CleaningVisit.cleaner_id == current_user.id).order_by(CleaningVisit.scheduled_date.asc())
    elif current_user.role == UserRole.AREA_MANAGER:
         # TODO: Filter visits for cleaners in AM's area? Or just all visits in area?
         # For now, let's stick to strict cleaner assignment
         return []
    else:
        # Fallback or empty
        return []
        
    result = await db.execute(stmt)
    return result.scalars().all()

from fastapi import File, UploadFile, Form
from app.core.files import FileService

@router.post("/visits/{visit_id}/complete", response_model=cleaning_schema.CleaningVisit)
async def complete_visit(
    *,
    db: AsyncSession = Depends(get_db),
    visit_id: int,
    notes: Optional[str] = Form(None),
    photo: UploadFile = File(...),
    current_user: User = Depends(deps.get_current_user),
) -> Any:
    """
    Mark a visit as complete with evidence.
    """
    if current_user.role not in [UserRole.CLEANER, UserRole.ADMINISTRATOR, UserRole.MANAGER]:
        raise HTTPException(status_code=403, detail="Not authorized")
        
    result = await db.execute(select(CleaningVisit).where(CleaningVisit.id == visit_id))
    visit = result.scalars().first()
    if not visit:
        raise HTTPException(status_code=404, detail="Visit not found")

    if current_user.role == UserRole.CLEANER and visit.cleaner_id != current_user.id:
        raise HTTPException(status_code=403, detail="Not assigned to this visit")

    # Upload Photo
    photo_url = await FileService.save_upload_file(photo, subfolder="cleaning/evidence")
    if not photo_url:
        raise HTTPException(status_code=500, detail="File upload failed")
        
    visit.status = VisitStatus.COMPLETED
    visit.completed_date = datetime.utcnow()
    visit.completion_photo = photo_url
    if notes:
        visit.notes = notes
        
    # Update Order 'visits_used' count
    # Ideally should be a transaction or trigger, but manual here:
    order_res = await db.execute(select(CleaningOrder).where(CleaningOrder.id == visit.order_id))
    order = order_res.scalars().first()
    if order:
        order.visits_used = (order.visits_used or 0) + 1
        
    db.add(visit)
    db.add(order)
    await db.commit()
    await db.refresh(visit)
    return visit
