import json
from pathlib import Path
from time import perf_counter
from typing import Any

import httpx
from fastapi import HTTPException, status

from app.core.config import Settings
from app.schemas.schemas import CarAnalysisRequest, StructuredCarAnalysis

PROMPTS_DIR = Path(__file__).resolve().parents[2] / "prompts"
SYSTEM_PROMPT_PATH = PROMPTS_DIR / "system.md"
CAR_ANALYSIS_PROMPT_PATH = PROMPTS_DIR / "car_analysis.md"


class OpenRouterClient:
    def __init__(self, settings: Settings) -> None:
        self.settings = settings

    async def analyze_car(self, request: CarAnalysisRequest) -> dict[str, Any]:
        started_at = perf_counter()
        data = await self.get_raw_car_analysis(request)
        processing_time_seconds = round(perf_counter() - started_at, 3)
        result = (
            data.get("choices", [{}])[0]
            .get("message", {})
            .get("content", "")
            .strip()
        )

        if not result:
            raise HTTPException(
                status_code=status.HTTP_502_BAD_GATEWAY,
                detail="OpenRouter response did not contain a result",
            )

        return {
            "result": self._parse_analysis_result(result),
            "model": data.get("model", self.settings.openrouter_model),
            "processing_time_seconds": processing_time_seconds,
        }

    async def get_raw_car_analysis(self, request: CarAnalysisRequest) -> dict[str, Any]:
        if not self.settings.openrouter_api_key:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail="OPENROUTER_API_KEY is not configured",
            )

        payload = {
            "model": self.settings.openrouter_model,
            "messages": self._build_messages(request),
            "temperature": 0.2,
            "response_format": {"type": "json_object"},
        }

        async with httpx.AsyncClient(
            base_url=self.settings.openrouter_base_url,
            timeout=45,
        ) as client:
            try:
                response = await client.post(
                    "/chat/completions",
                    headers={
                        "Authorization": f"Bearer {self.settings.openrouter_api_key}",
                        "Content-Type": "application/json",
                    },
                    json=payload,
                )
                response.raise_for_status()
            except httpx.HTTPStatusError as exc:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail={
                        "message": "OpenRouter returned an error",
                        "status_code": exc.response.status_code,
                        "response": exc.response.text,
                    },
                ) from exc
            except httpx.HTTPError as exc:
                raise HTTPException(
                    status_code=status.HTTP_502_BAD_GATEWAY,
                    detail=f"OpenRouter request failed: {exc}",
                ) from exc

        return response.json()

    def _build_messages(self, request: CarAnalysisRequest) -> list[dict[str, str]]:
        car_payload = request.car.model_dump(exclude_none=True)
        car_data_json = json.dumps(car_payload, ensure_ascii=False, indent=2)
        system_prompt = self._read_prompt(SYSTEM_PROMPT_PATH)
        user_prompt = self._read_prompt(CAR_ANALYSIS_PROMPT_PATH).replace(
            "{{car_data_json}}",
            car_data_json,
        )

        return [
            {
                "role": "system",
                "content": system_prompt,
            },
            {
                "role": "user",
                "content": user_prompt,
            },
        ]

    def _read_prompt(self, path: Path) -> str:
        try:
            return path.read_text(encoding="utf-8").strip()
        except FileNotFoundError as exc:
            raise HTTPException(
                status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
                detail=f"Prompt file not found: {path.name}",
            ) from exc

    def _parse_analysis_result(self, result: str) -> StructuredCarAnalysis:
        try:
            return StructuredCarAnalysis.model_validate_json(
                self._extract_json_content(result)
            )
        except ValueError:
            return StructuredCarAnalysis(
                summary=result,
                risks=[],
                service_notes=[],
                recommended_checks=[],
                conclusion="Модель повернула неструктуровану відповідь.",
            )

    def _extract_json_content(self, result: str) -> str:
        if result.startswith("```"):
            lines = result.splitlines()
            if lines and lines[0].startswith("```"):
                lines = lines[1:]
            if lines and lines[-1].startswith("```"):
                lines = lines[:-1]
            return "\n".join(lines).strip()

        return result
