from fastapi import APIRouter, HTTPException, status

from app.schemas.notification import DealAlertPayload, NotificationResult
from app.services.telegram_notifications import (
    TelegramApiError,
    TelegramCredentialsMissingError,
    TelegramNotificationService,
)


router = APIRouter(prefix="/notifications", tags=["notifications"])


@router.post("/telegram/deal", response_model=NotificationResult)
def send_telegram_deal_alert(payload: DealAlertPayload):
    try:
        return TelegramNotificationService().send_deal_alert(payload)
    except TelegramCredentialsMissingError as exc:
        raise HTTPException(
            status_code=status.HTTP_503_SERVICE_UNAVAILABLE,
            detail="Telegram credentials are not configured",
        ) from exc
    except TelegramApiError as exc:
        raise HTTPException(
            status_code=status.HTTP_502_BAD_GATEWAY,
            detail="Telegram sendMessage request failed",
        ) from exc
