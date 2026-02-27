from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List
import models, schemas, database
from routers.auth import get_current_user

router = APIRouter(prefix="/policies", tags=["Policies"])

@router.get("/", response_model=List[schemas.PolicyOut])
async def get_policies(db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.Policy))
    return result.scalars().all()

@router.post("/", response_model=schemas.PolicyOut)
async def create_policy(policy: schemas.PolicyCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    new_policy = models.Policy(**policy.model_dump(), created_by_id=current_user.id)
    db.add(new_policy)
    await db.commit()
    await db.refresh(new_policy)
    return new_policy

@router.get("/{policy_id}", response_model=schemas.PolicyOut)
async def get_policy(policy_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.Policy).where(models.Policy.id == policy_id))
    policy = result.scalars().first()
    if not policy:
        raise HTTPException(status_code=404, detail="Policy not found")
    return policy
