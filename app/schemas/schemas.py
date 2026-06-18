from typing import Any

from pydantic import AliasChoices, BaseModel, ConfigDict, Field, field_validator


class CarData(BaseModel):
    model_config = ConfigDict(populate_by_name=True)

    make: str | None = Field(default=None, description="Марка автомобіля")
    model: str | None = Field(default=None, description="Модель автомобіля")
    year: int | None = Field(default=None, description="Рік випуску автомобіля")
    vin: str | None = Field(default=None, description="VIN-код автомобіля")
    engine: str | None = Field(default=None, description="Двигун або об'єм двигуна")
    engine_code: str | None = Field(default=None, description="Код двигуна")
    type_engine: str | None = Field(
        default=None,
        description="Тип двигуна або палива з поля cars.type_engine",
    )
    transmission: str | None = Field(default=None, description="Коробка передач")
    type_trans: str | None = Field(
        default=None,
        description="Тип або уточнення коробки передач з поля cars.type_trans",
    )
    mileage: int | None = Field(default=None, description="Поточний пробіг автомобіля")
    driving_style: str | None = Field(
        default=None,
        description="Стиль водіння. Також приймається поле cars.style",
        validation_alias=AliasChoices("driving_style", "style"),
    )
    last_service_mileage: int | None = Field(
        default=None,
        description="Пробіг на момент попереднього ТО. Також приймається поле cars.mileage_prev",
        validation_alias=AliasChoices("last_service_mileage", "mileage_prev"),
    )
    last_service_date: str | None = Field(
        default=None,
        description="Дата попереднього ТО. Також приймається поле cars.date_prev_main",
        validation_alias=AliasChoices("last_service_date", "date_prev_main"),
    )
    service_interval_km: int | None = Field(
        default=None,
        description="Інтервал ТО у кілометрах. Також приймається поле cars.interv",
        validation_alias=AliasChoices("service_interval_km", "interv"),
    )

    @field_validator("mileage", "last_service_mileage", "service_interval_km", mode="before")
    @classmethod
    def parse_optional_int(cls, value: Any) -> Any:
        if value is None or value == "":
            return None

        if isinstance(value, str):
            normalized = (
                value.lower()
                .replace("км", "")
                .replace("km", "")
                .replace(" ", "")
                .strip()
            )
            if normalized.isdigit():
                return int(normalized)

        return value


class CarAnalysisRequest(BaseModel):
    car: CarData = Field(description="Дані автомобіля для аналізу через OpenRouter")


class StructuredCarAnalysis(BaseModel):
    summary: str = Field(description="Короткий опис стану автомобіля")
    risks: list[str] = Field(description="Можливі ризики")
    service_notes: list[str] = Field(description="Нотатки щодо ТО та обслуговування")
    recommended_checks: list[str] = Field(description="Рекомендовані перевірки")
    conclusion: str = Field(description="Короткий висновок")


class CarAnalysisResponse(BaseModel):
    result: StructuredCarAnalysis = Field(description="Структурований результат аналізу")
    model: str = Field(description="Модель OpenRouter, яка сформувала відповідь")
    processing_time_seconds: float = Field(
        description="Час обробки запиту в секундах",
        ge=0,
    )
