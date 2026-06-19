# AGENTS.md — Harness Spec-Driven Development

Este repositorio aplica **Spec-Driven Development (SDD)**: ninguna línea de código se escribe sin una spec aprobada que la justifique. El harness está formado por:

```
feature_list.json          # catálogo de features en lenguaje natural
spec/                      # specs derivadas (1 por feature)
memory/                    # historial append-only por feature
AGENTS.md                  # este archivo
.github/
  agents/                  # definición de los 3 agentes
  skills/                  # skills reutilizables (stack-aware)
```

## Stack del proyecto
- **Backend:** Python 3 + Flask + SQLAlchemy (`app/server/`)
- **Frontend:** Astro + TypeScript (`app/client/`)
- **Tests:** `pytest` (backend), `Playwright` (e2e cliente)

## Roles

| Agente | Definición | Responsabilidad | Outputs |
|---|---|---|---|
| **architect** | [.github/agents/architect.agent.md](.github/agents/architect.agent.md) | Convierte features en specs ejecutables | `spec/FEAT-XXXX-*.md`, actualiza `feature_list.json` |
| **developer** | [.github/agents/developer.agent.md](.github/agents/developer.agent.md) | Implementa código que satisface la spec | Cambios en `app/**`, entrada en `memory/FEAT-XXXX/` |
| **tester** | [.github/agents/tester.agent.md](.github/agents/tester.agent.md) | Genera tests y valida contra criterios de aceptación | Tests en `app/server/test_*.py` y `app/client/e2e-tests/*.spec.ts`, veredicto en `memory/FEAT-XXXX/` |

## Flujo SDD canónico

```mermaid
flowchart LR
  F[feature_list.json] -->|invoca architect| A[architect]
  A -->|crea/actualiza| S[spec/FEAT-XXXX.md]
  S -->|revisión| H{Validación humana}
  H -->|aprueba: status=impl-ready| D[developer]
  H -->|rechaza: feedback| A
  D -->|invoca tester| T[tester]
  D -->|código| R[app/**]
  T -->|tests + veredicto| V{¿Cumple spec?}
  V -->|sí| DONE[status=done]
  V -->|no| D
  A & D & T -->|append| M[memory/FEAT-XXXX/]
```

### 1. Captura de la feature
Añadir entrada en `feature_list.json` con `status: draft` y descripción en lenguaje natural.

### 2. Especificación (architect)
> "Usa el agente **architect** para especificar `FEAT-XXXX`."

El architect:
- Lee la entrada en `feature_list.json`.
- Genera `spec/FEAT-XXXX-<slug>.md` siguiendo `spec/_template.md`.
- Crea `memory/FEAT-XXXX/` a partir de `memory/_template/`.
- Cambia `status` a `spec-ready`.

### 3. Validación humana de la spec ⚠️ PASO OBLIGATORIO
> Revisar `spec/FEAT-XXXX-<slug>.md` antes de invocar al developer.

La persona responsable:
- Lee la spec completa (secciones 4 Alcance, 5 Diseño técnico, 6 Gherkin, 9 DoD).
- Verifica que el alcance es correcto, los escenarios son completos y el contrato HTTP es preciso.
- Si aprueba: cambia `status` a `impl-ready` en `feature_list.json` (puede pedírselo al architect).
- Si rechaza: deja feedback en `memory/FEAT-XXXX/decisions.md` y vuelve al paso 2 (re-especificación).

> **El developer rechaza la tarea si `status < impl-ready`.** No hay excepción.

### 4. Implementación (developer)
> "Usa el agente **developer** para implementar `FEAT-XXXX`."

El developer:
- Lee **solo** la spec correspondiente y el código existente.
- No cambia alcance: si detecta gap, escribe ADR en `memory/FEAT-XXXX/decisions.md` y pide re-especificación.
- Cambia `status` a `in-progress` → `in-review` al terminar.

### 5. Verificación (tester)
> "Usa el agente **tester** para validar `FEAT-XXXX`."

El tester:
- Deriva tests **solo** de la sección 6 y 7 de la spec.
- Ejecuta `pytest` y/o `playwright test`.
- Emite veredicto en `memory/FEAT-XXXX/00-history.md`.
- Si pasa todo: cambia `status` a `done`.

## Reglas duras
1. **Sin spec aprobada, no hay código.** El developer rechaza la tarea si `status < impl-ready` en `feature_list.json`.
2. **La validación humana es obligatoria.** Ningún agente puede cambiar `status` a `impl-ready`; solo la persona responsable.
3. **La spec manda.** Cualquier desviación se documenta en `decisions.md` y vuelve al architect.
4. **Memory es append-only.** Nadie reescribe historial.
5. **Un agente, un rol.** No mezclar responsabilidades en una misma sesión.
6. **El asistente principal no modifica código de producto.** Ante cualquier bug, petición de cambio o mejora técnica sobre `app/**`, el asistente actúa como **facilitador del flujo SDD** (invoca architect, gestiona status) pero nunca edita archivos de código directamente. Sin excepción.

## Flujo de corrección de bugs (post-done)

Cuando se detecta un bug en una feature con `status: done`:

```mermaid
flowchart LR
  BUG[Bug reportado] --> A[architect]
  A -->|amend spec: status=spec-ready| H{Validación humana}
  H -->|aprueba: status=impl-ready| D[developer]
  H -->|rechaza| A
  D --> T[tester]
  T -->|PASS| DONE[status=done]
  T -->|FAIL| D
```

1. **Nadie toca código** hasta que el architect haya actualizado la spec y el humano la haya aprobado.
2. El architect cambia `status: done → spec-ready` en `feature_list.json` y actualiza las secciones afectadas de la spec (§5, §7, §8, §9 mínimo).
3. El architect añade un ADR en `memory/FEAT-XXXX/decisions.md` documentando el bug y la decisión de diseño.
4. La persona responsable revisa la spec enmendada y cambia `status` a `impl-ready`.
5. Developer implementa el fix **solo** siguiendo la spec actualizada.
6. Tester re-ejecuta la suite completa (no solo el nuevo test) y emite veredicto.

> **Si el asistente detecta el bug él mismo** (p.ej. durante revisión manual), su única acción permitida es invocar al architect y comunicar el problema al usuario. No edita código.

## Skills
Skills en [.github/skills/](.github/skills/) — conocimiento específico del stack que cargan los agentes bajo demanda:
- `flask-backend` — convenciones del servidor Flask + SQLAlchemy.
- `astro-frontend` — convenciones del cliente Astro.
- `pytest-unit` — patrones de tests unitarios backend.
- `playwright-e2e` — patrones de tests E2E del cliente.

## Workflow con el repositorio remoto

Modelo: **GitFlow simplificado** sobre `origin` (GitHub).

### Ramas permanentes
- `main` — solo código liberado. Protegida. Solo recibe merges desde `release/*` o `hotfix/*`.
- `develop` — integración continua de features. Base de toda nueva rama `feature/*`.

### Ramas temporales
| Prefijo | Origen | Destino | Cuándo |
|---|---|---|---|
| `feature/FEAT-XXXX-<slug>` | `develop` | `develop` | Una por feature del `feature_list.json`. Contiene spec + código + tests. |
| `release/x.y.z` | `develop` | `main` (y back-merge a `develop`) | Al preparar versión. |
| `hotfix/x.y.z-<slug>` | `main` | `main` (y back-merge a `develop`) | Bug crítico en producción. |

### Convención de commits — Conventional Commits con scope = ID feature
```
<type>(FEAT-XXXX): <descripción imperativa>
```
- `type` ∈ `feat`, `fix`, `docs`, `test`, `refactor`, `chore`, `spec`.
- `spec(FEAT-XXXX):` para entregables del architect.
- `feat(FEAT-XXXX):` para implementación del developer.
- `test(FEAT-XXXX):` para tests del tester.
- `chore:` (sin scope) para cambios al harness (`AGENTS.md`, skills, agentes, tooling).

Ejemplos:
- `spec(FEAT-0001): add /api/breeds spec with BR-01..BR-06`
- `feat(FEAT-0001): implement GET /api/breeds with breed counts`
- `test(FEAT-0001): cover empty list and ordering scenarios`

### Política de Pull Request
- **Una PR por feature**, de `feature/FEAT-XXXX-*` → `develop`.
- Estrategia de merge: **squash-merge** (la rama queda como un único commit en `develop`).
- Título de la PR: `FEAT-XXXX: <título corto>`.
- Cuerpo obligatorio (ver [`.github/PULL_REQUEST_TEMPLATE.md`](.github/PULL_REQUEST_TEMPLATE.md)):
  - Enlace a la spec.
  - Veredicto del tester (referencia a entrada en `memory/FEAT-XXXX/00-history.md`).
  - `status` final en `feature_list.json` debe ser `done`.

### Gates de CI obligatorios antes de merge
1. `pytest` verde (backend).
2. `playwright test` verde (cliente).
3. `npm run build` verde (Astro).
4. Aprobación humana en la PR.

### Protección de ramas
- `main` y `develop` **no aceptan push directo**: solo merges vía PR aprobada.
- Borrado automático de la rama tras merge.

### Bootstrap inicial (acciones pendientes)
Antes de empezar FEAT-0001 hay que:
1. Crear rama `develop` desde `main` y subirla.
2. Configurar reglas de protección en GitHub para `main` y `develop`.
3. Commitear el harness SDD como `chore: bootstrap SDD harness` directamente en `develop`.
4. A partir de ahí, abrir `feature/FEAT-0001-breeds-endpoint` desde `develop`.
