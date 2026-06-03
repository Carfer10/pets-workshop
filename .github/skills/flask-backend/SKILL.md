# SKILL — flask-backend

> Convenciones del backend Flask + SQLAlchemy de este repo (`app/server/`).

## Layout
```
app/server/
  app.py              # rutas Flask, una única app
  requirements.txt
  test_app.py         # tests unitarios (unittest + mocks)
  models/
    __init__.py       # init_db(app), expone db, Dog, Breed
    base.py           # SQLAlchemy() base
    dog.py            # modelo Dog
    breed.py          # modelo Breed
    breeds.csv        # seed data
    dogs.csv
  utils/
    seed_database.py
    seed_test_database.py
```

## Reglas de implementación
- **Una sola app Flask**, definida en `app/server/app.py`. No reestructurar a blueprints sin spec explícita.
- **Type hints obligatorios** en firmas de ruta (`-> Response`, `Dict[str, Any]`, etc.).
- **Acceso a BBDD** vía `db.session.query(...)` con `join` explícito; preferir `.label()` cuando se devuelven nombres de relación.
- **Errores HTTP** devolviendo `(jsonify({...}), status_code)`.
- **Paginación** con `page` y `per_page` desde `request.args`, con `max(1, ...)` y tope (ej. 100).
- **Configuración por env var**: `DATABASE_PATH` para SQLite. Nunca hardcodear paths.
- **Sin dependencias nuevas** sin actualizar `requirements.txt` y justificarlo en la spec.

## Comandos
```powershell
# instalar
cd app/server; pip install -r requirements.txt

# correr
flask --app app run --debug

# tests
cd app/server; python -m pytest -q
```

## Patrón de endpoint nuevo
```python
@app.route('/api/<recurso>', methods=['GET'])
def get_recurso() -> Response:
    # 1. parsear query params con type=...
    # 2. construir query con db.session.query(...).join(...)
    # 3. aplicar filtros / paginación
    # 4. serializar a list[dict]
    # 5. jsonify({...})
```
