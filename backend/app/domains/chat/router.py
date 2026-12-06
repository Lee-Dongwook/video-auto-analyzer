from fastapi import APIRouter, Depends

from app.domains.chat.schemas import (
    ChatMessageRequest,
    ChatMessageResponse,
)
from app.domains.chat.service import ChatService


router = APIRouter(
    prefix="/chat",
    tags=["Chat"],
)


def get_chat_service() -> ChatService:
    return ChatService()


@router.post(
    "/messages",
    response_model=ChatMessageResponse,
)
async def send_message(
    request: ChatMessageRequest,
    service: ChatService = Depends(get_chat_service),
) -> ChatMessageResponse:
    return await service.send_message(request)
