from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from typing import List, Optional
from pydantic import BaseModel
import models, schemas, database
from routers.auth import get_current_user
import uuid

router = APIRouter(prefix="/builder", tags=["LHS Builder & Rules"])

@router.post("/sections", response_model=schemas.PolicySectionOut)
async def create_section(section: schemas.PolicySectionCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    policy = await db.execute(select(models.Policy).where(models.Policy.id == section.policy_id))
    if not policy.scalars().first():
        raise HTTPException(status_code=404, detail="Policy not found")
        
    new_section = models.PolicySection(**section.model_dump())
    db.add(new_section)
    await db.commit()
    await db.refresh(new_section)
    return new_section

@router.get("/sections/{policy_id}", response_model=List[schemas.PolicySectionOut])
async def get_sections(policy_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.PolicySection).where(models.PolicySection.policy_id == policy_id))
    return result.scalars().all()

@router.post("/fields", response_model=schemas.PolicyFieldOut)
async def create_field(field: schemas.PolicyFieldCreate, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    section = await db.execute(select(models.PolicySection).where(models.PolicySection.id == field.section_id))
    if not section.scalars().first():
        raise HTTPException(status_code=404, detail="Section not found")
        
    new_field = models.PolicyField(**field.model_dump())
    db.add(new_field)
    await db.commit()
    await db.refresh(new_field)
    return new_field

@router.get("/fields/{section_id}", response_model=List[schemas.PolicyFieldOut])
async def get_fields(section_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.PolicyField).where(models.PolicyField.section_id == section_id))
    return result.scalars().all()

@router.post("/rules", response_model=dict)
async def save_rule_tree(rule_data: schemas.RuleTreeSave, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    mongo_db = database.get_mongo_db()
    
    rule_id = str(uuid.uuid4())
    doc = {
        "id": rule_id,
        "policy_id": rule_data.policy_id,
        "tree": rule_data.model_dump(),
        "created_by": current_user.id
    }
    
    await mongo_db.rule_trees.insert_one(doc)
    
    result = await db.execute(select(models.PolicyVersion).where(models.PolicyVersion.policy_id == rule_data.policy_id).order_by(models.PolicyVersion.version_number.desc()))
    latest_version = result.scalars().first()
    next_version = (latest_version.version_number + 1) if latest_version else 1
    
    new_version = models.PolicyVersion(
        policy_id=rule_data.policy_id,
        version_number=next_version,
        mongo_rule_tree_id=rule_id,
        created_by_id=current_user.id
    )
    db.add(new_version)
    await db.commit()
    
    return {"message": "Rule saved successfully", "version": next_version, "rule_id": rule_id}

@router.get("/rules/{policy_id}")
async def get_latest_rule_tree(policy_id: int, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.PolicyVersion).where(models.PolicyVersion.policy_id == policy_id).order_by(models.PolicyVersion.version_number.desc()))
    version = result.scalars().first()
    if not version:
        raise HTTPException(status_code=404, detail="No rules found for this policy")
        
    mongo_db = database.get_mongo_db()
    rule_doc = await mongo_db.rule_trees.find_one({"id": version.mongo_rule_tree_id}, {"_id": 0})
    if not rule_doc:
        raise HTTPException(status_code=404, detail="Rule tree not found in MongoDB")
        
    return rule_doc
