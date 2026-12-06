
from fastapi import APIRouter, HTTPException, Request, status

from app.core.graph.runner import GraphRunner
from app.domains.execution.schemas import (
    ExecutionRequest,
    ExecutionResponse,
    ExecutionStateResponse,
)
from app.domains.execution.service import ExecutionService


router = APIRouter(
    prefix="/executions",
    tags=["Execution"],
)


def get_execution_service(request: Request) -> ExecutionService:
    runner: GraphRunner = request.app.state.runner
    return ExecutionService(runner)


@router.post(
    "",
    response_model=ExecutionResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def create_execution(
    body: ExecutionRequest,
    request: Request,
):
    service = get_execution_service(request)

    return await service.start_execution(body)


@router.get(
    "/{thread_id}",
    response_model=ExecutionStateResponse,
)
async def get_execution(
    thread_id: str,
    request: Request,
):
    service = get_execution_service(request)

    result = await service.get_execution(thread_id)

    if result is None:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Execution not found",
        )

    return result
