# AI Car Diagnostics API

FastAPI-сервіс для отримання даних про автомобіль, відправки цих даних в OpenRouter і повернення результату аналізу.

Сервіс не створює і не використовує базу даних.
Промпти зберігаються у файлах `prompts/*.md`.

## Налаштування

```powershell
python -m venv car_venv
.\car_venv\Scripts\Activate.ps1
pip install -r requirements.txt
Copy-Item .env.example .env
```

Вкажіть OpenRouter API-ключ у `.env`:

```env
OPENROUTER_API_KEY=your_openrouter_api_key_here
OPENROUTER_MODEL=openai/gpt-5.5
OPENROUTER_BASE_URL=https://openrouter.ai/api/v1
```

## Запуск

```powershell
uvicorn app.main:app --reload
```

Документація API:

```text
http://127.0.0.1:8000/docs
```

## Ендпоінт

```text
POST /api/v1/cars/analyze
```

Повертає скорочену відповідь:

```json
{
  "result": {
    "summary": "Volkswagen Golf 2018 з дизельним двигуном 1.6 TDI та пробігом 120000 км.",
    "risks": [
      "Можливий знос вузлів дизельної системи при міській експлуатації.",
      "Потрібно перевірити відповідність пробігу сервісній історії."
    ],
    "service_notes": [
      "Попереднє ТО було на 110000 км.",
      "Інтервал ТО становить 15000 км."
    ],
    "recommended_checks": [
      "Перевірити DPF/EGR та форсунки.",
      "Зробити комп'ютерну діагностику.",
      "Перевірити історію обслуговування за VIN."
    ],
    "conclusion": "Авто можна розглядати після технічної перевірки та підтвердження сервісної історії."
  },
  "model": "openai/gpt-5.5",
  "processing_time_seconds": 2.347
}
```

```text
POST /api/v1/cars/analyze/raw
```

Повертає повну сиру відповідь OpenRouter без перетворення.

Приклад запиту з нормалізованими назвами полів:

```json
{
  "car": {
    "make": "Volkswagen",
    "model": "Golf",
    "year": 2018,
    "vin": "WVWZZZ1KZAW000001",
    "engine": "1.6",
    "engine_code": "CAYC",
    "type_engine": "diesel",
    "transmission": "manual",
    "type_trans": "5-speed",
    "mileage": 120000,
    "driving_style": "city",
    "last_service_mileage": 110000,
    "last_service_date": "2025-08-15",
    "service_interval_km": 15000
  }
}
```

Ендпоінт також приймає назви полів з таблиці `cars` для цих мапінгів:

```json
{
  "car": {
    "make": "Volkswagen",
    "model": "Golf",
    "year": 2018,
    "vin": "WVWZZZ1KZAW000001",
    "engine": "1.6",
    "engine_code": "CAYC",
    "type_engine": "diesel",
    "transmission": "manual",
    "type_trans": "5-speed",
    "mileage": "120000",
    "style": "city",
    "mileage_prev": "110000",
    "date_prev_main": "2025-08-15",
    "interv": "15000"
  }
}
```

