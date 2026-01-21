# ENGINEERING STANDARDS & GUIDELINES (v1.0)

## 1. Code Quality & Safety
- **Strict Typing:** Všechny Python funkce MUSÍ mít type hints (`def func(a: int) -> str:`).
- **Linter Compliance:** Kód musí projít přes `ruff` a `mypy` bez chyb.
- **No Global State:** Nepoužívej globální proměnné. Vše předávej přes dependency injection.
- **Error Handling:** ZÁKAZ holých `except Exception: pass`. Vždy loguj chyby strukturovaně (modul `logging`).

## 2. Architecture Patterns
- **Modularita:** Kód nesmí být v jednom souboru (`main.py` max 50 řádků).
- **Structure:**
  - `/src/core` - Business logika (nezávislá na frameworku).
  - `/src/adapters` - API, CLI, DB spojení.
  - `/tests` - Pytesty zrcadlící strukturu src.
- **Config:** Veškerá konfigurace a konstanty musí být v `config.py` (načítání z ENV).

## 3. Testing Standard (TDD)
- **Coverage:** Každá veřejná funkce musí mít Unit Test.
- **Integration:** Alespoň jeden E2E test pro hlavní flow ("Happy Path").
- **Mocking:** V unit testech nikdy nevolej externí API (použij `unittest.mock`).

## 4. Security
- Nikdy neukládej API klíče do kódu.
- Validuj všechny vstupy pomocí `Pydantic` modelů.