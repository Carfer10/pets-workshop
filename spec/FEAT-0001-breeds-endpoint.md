# FEAT-0001 Endpoint /api/breeds con conteo de perros

## 1. Metadatos
- **ID:** FEAT-0001
- **Estado:** spec-ready
- **Autor (architect):** GitHub Copilot (architect)
- **Fecha:** 2026-06-03
- **Feature origen:** `feature_list.json` -> `features[id=FEAT-0001]`

## 2. Contexto y motivación
Actualmente el cliente consume perros y razas de forma indirecta, pero no dispone de un endpoint dedicado para listar el catalogo de razas con volumen de perros por raza. Esta ausencia dificulta poblar filtros/selectores de forma dinamica y obliga a hardcodear opciones o a derivarlas desde `/api/dogs` con costo adicional.

La feature agrega `GET /api/breeds` para exponer una vista agregada y cacheable que permita al frontend construir controles de filtrado de manera consistente, incluyendo razas sin perros asignados.

## 3. Historia de usuario
> Como **cliente del API (frontend Astro u otros consumidores)** quiero **obtener la lista de razas con la cantidad de perros por raza** para **poblar filtros y selectores sin hardcodear datos y con informacion consistente**.

## 4. Alcance
### Dentro del alcance
- Nuevo endpoint `GET /api/breeds` en backend Flask (`app/server/app.py`).
- Consulta agregada con `LEFT JOIN` entre `Breed` y `Dog` para incluir razas sin perros.
- Ordenamiento alfabetico case-insensitive por nombre de raza (`ORDER BY LOWER(name) ASC`).
- Conteo por raza con `dog_count >= 0` (incluye ceros).
- Header de cache: `Cache-Control: public, max-age=60`.
- Respuesta en envelope: `{ breeds: [...], total }`.

### Fuera del alcance
- Paginacion del endpoint `/api/breeds`.
- Filtros por texto, estado u otros parametros en `/api/breeds`.
- Operaciones de escritura (`POST`/`PUT`/`DELETE`) para razas.
- Cambios UI en Astro (`app/client/**`).
- Cambios de schema o modelos ORM en `app/server/models/**`.

## 5. Diseño tecnico
### Componentes afectados
- Backend (`app/server/app.py`): agregar handler `@app.route('/api/breeds', methods=['GET'])` siguiendo patrones de `jsonify()` y consulta SQLAlchemy ya usados en `/api/dogs`.
- Frontend (`app/client/...`): sin cambios en esta feature (consumo posterior en FEAT-0002).
- Modelos / BBDD (`app/server/models/breed.py`, `app/server/models/dog.py`): sin cambios de estructura; se reutilizan `Breed.id`, `Breed.name`, `Dog.breed_id`.

### Contratos (API / tipos)
```http
GET /api/breeds
Accept: application/json

200 OK
Cache-Control: public, max-age=60
Content-Type: application/json

{
  "breeds": [
    {
      "id": 1,
      "name": "Beagle",
      "dog_count": 3
    },
    {
      "id": 2,
      "name": "Labrador Retriever",
      "dog_count": 0
    }
  ],
  "total": 2
}
```

Reglas del contrato:
- `breeds` siempre existe y es lista (posiblemente vacia).
- `dog_count` es entero `>= 0`.
- `total` refleja el numero de elementos de `breeds` (mismo valor que `len(breeds)`).
- Sin query params en FEAT-0001; parametros extra se ignoran o quedan fuera de contrato (sin soporte oficial).

SQL conceptual (referencial):
```sql
SELECT
  b.id,
  b.name,
  COUNT(d.id) AS dog_count
FROM breeds b
LEFT JOIN dogs d ON d.breed_id = b.id
GROUP BY b.id, b.name
ORDER BY LOWER(b.name) ASC;
```

### Diagrama
```mermaid
sequenceDiagram
  participant Client as API Client
  participant Flask as Flask app (/api/breeds)
  participant DB as SQLite via SQLAlchemy

  Client->>Flask: GET /api/breeds
  Flask->>DB: SELECT breeds + COUNT(dogs) LEFT JOIN GROUP BY ORDER BY LOWER(name)
  DB-->>Flask: rows(id, name, dog_count)
  Flask-->>Client: 200 JSON {breeds, total} + Cache-Control
```

## 6. Criterios de aceptacion (Gherkin)
```gherkin
Scenario: BR-01 razas con perros muestran conteo correcto
  Given existen razas con uno o mas perros asociados
  When el cliente llama GET /api/breeds
  Then la respuesta es 200
  And cada raza con perros incluye dog_count igual al numero real de perros asociados

Scenario: BR-02 razas sin perros aparecen con dog_count en cero
  Given existe al menos una raza sin perros asociados
  When el cliente llama GET /api/breeds
  Then esa raza aparece en la lista breeds
  And su campo dog_count es 0

Scenario: BR-03 orden alfabetico case-insensitive
  Given existen razas con nombres en mayusculas y minusculas mezcladas
  When el cliente llama GET /api/breeds
  Then breeds se devuelve ordenado por LOWER(name) en orden ascendente

Scenario: BR-04 lista vacia cuando no existen razas
  Given no existen registros en breeds
  When el cliente llama GET /api/breeds
  Then la respuesta es 200
  And breeds es []
  And total es 0

Scenario: BR-05 consistencia de total con la lista
  Given existe cualquier conjunto de razas
  When el cliente llama GET /api/breeds
  Then total es igual a la longitud de breeds

Scenario: BR-06 respuesta cacheable por 60 segundos
  Given el endpoint GET /api/breeds es consultado
  When el servidor responde exitosamente
  Then la cabecera Cache-Control es exactamente "public, max-age=60"
```

## 7. Plan de pruebas (input para el tester)
- **Unit (pytest):** 6 tests para `GET /api/breeds` en backend, uno por escenario BR-01..BR-06.
- **E2E (Playwright):** no aplica en esta feature (sin cambios UI ni rutas Astro).
- **Datos de prueba / mocking:**
  - Mock principal con `@patch('app.db.session.query')` siguiendo el patron de `app/server/test_app.py`.
  - Configurar el chain mock para soportar `outerjoin(...)`, `group_by(...)`, `order_by(...)` y `all()`.
  - BR-01: rows mockeadas con conteos positivos para validar mapping.
  - BR-02: incluir row con `dog_count=0` para validar preservacion por LEFT JOIN.
  - BR-03: rows en orden esperado por `LOWER(name)` y verificacion de orden final.
  - BR-04: `all()` retorna `[]`; assert `breeds=[]` y `total=0`.
  - BR-05: assert `total == len(breeds)` sobre dataset de n>1.
  - BR-06: assert de header `Cache-Control` exactamente `public, max-age=60`.

## 8. Riesgos y decisiones
| Decision | Alternativas | Justificacion |
|---|---|---|
| No incluir paginacion en `/api/breeds` | Paginacion server-side desde FEAT-0001 | Catalogo de razas acotado; menor complejidad de contrato inicial. |
| Usar `LEFT JOIN` para conteo | `INNER JOIN` | Requisito explicito de mostrar razas sin perros (BR-02). |
| Cache de 60s (`public, max-age=60`) | Sin cache, o TTL mayor | Reduce carga de lecturas repetidas manteniendo frescura razonable. |
| Envelope `{breeds, total}` | Lista plana `[]` | Homogeneiza con respuestas paginadas/listado y facilita evolucion futura. |

## 9. Definition of Done
- [ ] Endpoint `GET /api/breeds` implementado en `app/server/app.py` segun contrato de la seccion 5.
- [ ] Consulta agregada usa `LEFT JOIN`, `GROUP BY` y orden `LOWER(name) ASC`.
- [ ] Header `Cache-Control: public, max-age=60` presente en respuestas 200.
- [ ] Cumplimiento validado de BR-01, BR-02, BR-03, BR-04, BR-05 y BR-06.
- [ ] Suite de `pytest` para esta feature en verde con 6 tests unitarios (sin E2E requeridos).
- [ ] `memory/FEAT-0001/00-history.md` actualizado por developer y tester durante implementacion/validacion, y `feature_list.json` finalizado en `done` al cerrar la feature.
