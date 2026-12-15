# Wildberries Async ELT Pipeline (Patchright + DuckDB)
Асинхронный сборщик данных каталога Wildberries с обходом антибот-защиты, очисткой типов и построением аналитики(пока что базовой)
- **Extract:** Python, `asyncio`, `Patchright` (эмуляция человеческого ввода и скролла ленивой подгрузки валбересса )
- **Transform & Load:** `DuckDB` (очистка цен и рейтингов, приведение типов, медианы,через SQL)
## Запуск
bash pip install -r requirements.txt patchright install chromium pytest -s 