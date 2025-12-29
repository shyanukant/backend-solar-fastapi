from typing import Any, List
from fastapi import APIRouter, Depends, HTTPException, Body
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from app.api import deps
from app.db.session import get_db
from app.models.user import User, UserRole
# from app.models.payment import Payment # Mocking payment record for now

router = APIRouter()

@router.post("/coverage")
async def purchase_coverage(
    *,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(deps.get_current_user),
    states: List[str] = Body(...),
    cities: List[str] = Body(...),
    payment_id: str = Body(...), # Razorpay Payment ID
    amount: float = Body(...)
) -> Any:
    """
    Vendor purchases new coverage areas.
    Updates `purchased_states` in User model.
    """
    if current_user.role != UserRole.VENDOR:
        raise HTTPException(status_code=403, detail="Only vendors can purchase coverage.")
        
    # 1. Verify Payment (Mock logic - integrate Razorpay verify here)
    # verify_razorpay(payment_id, amount)
    
    # 2. Update User Coverage
    current_states = current_user.purchased_states or []
    # Logic to append new states/cities. 
    # Simplified: We treat 'purchased_states' as a list of strings (City, State combos or just list)
    # The original plugin had complex separation. Let's merge for flexibility.
    
    # We'll just append unique values for now.
    updated_states = list(set(current_states + states + cities))
    
    current_user.purchased_states = updated_states
    db.add(current_user)
    
    # 3. Log Payment Records (TODO: Create Payment Model)
    # payment = Payment(user_id=current_user.id, amount=amount, ref=payment_id)
    # db.add(payment)
    
    await db.commit()
    await db.refresh(current_user)
    
    return {"status": "success", "new_coverage": updated_states}
