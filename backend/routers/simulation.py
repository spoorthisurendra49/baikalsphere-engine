from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
import models, schemas, database
from routers.auth import get_current_user
from evaluator import evaluate_node

router = APIRouter(prefix="/policies", tags=["Simulation"])

@router.post("/{policy_id}/simulate", response_model=schemas.SimulationResult)
async def simulate_policy(policy_id: int, req: schemas.SimulationRequest, db: AsyncSession = Depends(database.get_db), current_user: models.User = Depends(get_current_user)):
    result = await db.execute(select(models.PolicyVersion).where(models.PolicyVersion.policy_id == policy_id).order_by(models.PolicyVersion.version_number.desc()))
    version = result.scalars().first()
    
    if not version or not version.mongo_rule_tree_id:
        raise HTTPException(status_code=400, detail="No active rules for this policy")
        
    mongo_db = database.get_mongo_db()
    
    rule_doc = await mongo_db.rule_trees.find_one({"id": version.mongo_rule_tree_id})
    if not rule_doc:
         raise HTTPException(status_code=404, detail="Rule tree not found in MongoDB")
         
    trace = []
    root_node = rule_doc.get("tree", {})
    final_result = evaluate_node(root_node, req.payload, trace)
    
    matched = [t["node"] for t in trace if t.get("result") is True and "field" in t]
    failed = [t["node"] for t in trace if t.get("result") is False and "field" in t]

    return schemas.SimulationResult(
        status="Pass" if final_result else "Fail",
        matched_conditions=matched,
        failed_conditions=failed,
        execution_trace=trace
    )
