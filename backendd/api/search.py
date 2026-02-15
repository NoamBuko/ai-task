from __future__ import annotations

import asyncio

from fastapi import APIRouter, HTTPException

from domain.enums import RunState
from domain.models import SearchRequest, SearchResult
from services.run_manager import run_manager
from services.search_service import execute_search

router = APIRouter(prefix="/api/search", tags=["search"])


@router.post("", status_code=202)
async def start_search(request: SearchRequest) -> dict:
    run_id = run_manager.create_run()
    asyncio.create_task(
        execute_search(
            run_id=run_id,
            query=request.query,
            min_price=request.min_price,
            max_price=request.max_price,
            sort_by=request.sort_by,
        )
    )
    return {"run_id": run_id}


@router.get("/{run_id}/results")
async def get_search_results(run_id: str) -> SearchResult:
    run = run_manager.get_run(run_id)
    if not run:
        raise HTTPException(status_code=404, detail="Run not found")

    if run.state == RunState.PENDING or run.state == RunState.RUNNING:
        return SearchResult(run_id=run_id, state=run.state, products=[])

    if run.state == RunState.FAILED:
        return SearchResult(
            run_id=run_id, state=run.state, products=[], error=run.error
        )

    if isinstance(run.result, dict):
        return SearchResult(
            run_id=run_id,
            state=run.state,
            products=run.result.get("products", []),
            selected_product_id=run.result.get("selected_product_id"),
        )
    return SearchResult(
        run_id=run_id, state=run.state, products=run.result or []
    )
