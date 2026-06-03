# Spec template — `FEAT-XXXX <título corto>`

> Plantilla canónica para una spec SDD. El **architect** la rellena partiendo de la entrada en `feature_list.json`. El **developer** y el **tester** la consumen como única fuente de verdad.

---

## 1. Metadatos
- **ID:** FEAT-XXXX
- **Estado:** draft | spec-ready | in-progress | in-review | done
- **Autor (architect):**
- **Fecha:**
- **Feature origen:** referencia a la entrada en `feature_list.json`

## 2. Contexto y motivación
Por qué existe esta feature. Problema de negocio o de usuario que resuelve.

## 3. Historia de usuario
> Como **<rol>** quiero **<acción>** para **<beneficio>**.

## 4. Alcance
### Dentro del alcance
- …

### Fuera del alcance
- …

## 5. Diseño técnico
### Componentes afectados
- Backend (`app/server/...`): …
- Frontend (`app/client/...`): …
- Modelos / BBDD (`app/server/models/...`): …

### Contratos (API / tipos)
```http
GET /api/... ?param=...
200 OK
{
  "...": "..."
}
```

### Diagrama (opcional)
```mermaid
sequenceDiagram
  User->>Astro: ...
  Astro->>Flask: ...
```

## 6. Criterios de aceptación (Gherkin)
```gherkin
Scenario: <nombre>
  Given <precondición>
  When  <acción>
  Then  <resultado esperado>
```

## 7. Plan de pruebas (input para el tester)
- **Unit (pytest):** funciones / endpoints a cubrir, casos límite.
- **E2E (Playwright):** flujos de UI a validar.
- **Datos de prueba:** fixtures necesarias.

## 8. Riesgos y decisiones
| Decisión | Alternativas | Justificación |
|---|---|---|
|  |  |  |

## 9. Definition of Done
- [ ] Implementación cumple todos los criterios de aceptación.
- [ ] Tests unitarios verdes (`pytest`).
- [ ] Tests E2E verdes (`playwright test`).
- [ ] Entrada en `memory/FEAT-XXXX/` con resumen de cambios.
- [ ] Estado en `feature_list.json` = `done`.
