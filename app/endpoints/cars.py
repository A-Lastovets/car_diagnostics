from typing import Any

from fastapi import APIRouter, Depends, status

from app.core.config import Settings, get_settings
from app.schemas.schemas import CarAnalysisRequest, CarAnalysisResponse
from app.utils.openrouter import OpenRouterClient

router = APIRouter(prefix="/api/v1/cars", tags=["Cars"])


def get_openrouter_client(
    settings: Settings = Depends(get_settings),
) -> OpenRouterClient:
    return OpenRouterClient(settings)


@router.post(
    "/analyze",
    response_model=CarAnalysisResponse,
    status_code=status.HTTP_200_OK,
    summary="Аналіз авто",
    description=(
        "Приймає дані автомобіля із зовнішнього API, формує запит до OpenRouter "
        "на основі markdown-промптів і повертає результат "
        "аналізу."
    ),
    response_description="Результат аналізу автомобіля від OpenRouter",
)
async def analyze_car(
    request: CarAnalysisRequest,
    openrouter: OpenRouterClient = Depends(get_openrouter_client),
) -> CarAnalysisResponse:
    analysis = await openrouter.analyze_car(request)
    return CarAnalysisResponse(**analysis)


@router.post(
    "/analyze/raw",
    status_code=status.HTTP_200_OK,
    summary="Повна відповідь AI",
    description=(
        "Приймає ті самі дані автомобіля, відправляє їх в OpenRouter і повертає "
        "повну відповідь провайдера без перетворення у скорочений формат. "
        "Корисно для налагодження, логування або аналізу технічних полів відповіді."
    ),
    response_description="Повна відповідь OpenRouter",
)
async def analyze_car_raw(
    request: CarAnalysisRequest,
    openrouter: OpenRouterClient = Depends(get_openrouter_client),
) -> dict[str, Any]:
    return await openrouter.get_raw_car_analysis(request)
