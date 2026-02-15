from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException

from domain.enums import RunState
from domain.models import PurchaseRequest, PurchaseResult
from services.purchase_service import execute_purchase
from services.run_manager import run_manager

router = APIRouter(prefix="/api/purchase", tags=["purchase"])


@router.post("", status_code=202)
async def start_purchase(request: PurchaseRequest) -> dict:
    run_id = run_manager.create_run()
    asyncio.create_task(
        execute_purchase(
            run_id=run_id,
            product_ids=request.product_ids,
            name_on_card=request.name_on_card,
            card_number=request.card_number,
            cvc=request.cvc,
            expiry_month=request.expiry_month,
            expiry_year=request.expiry_year,
        )
    )
    return {"run_id": run_id}


@router.get("/{run_id}/status")
async def get_purchase_status(run_id: str) -> PurchaseResult:
    run = run_manager.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    if run.state in (RunState.PENDING, RunState.RUNNING):
        return PurchaseResult(run_id=run_id, state=run.state)

    if run.result and isinstance(run.result, PurchaseResult):
        return run.result

    return PurchaseResult(
        run_id=run_id, state=run.state, error=run.error
    )
