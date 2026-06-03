# Decisions — FEAT-0001

> ADRs cortos. Una decision por bloque.

## ADR-001 — Contrato de respuesta con envelope
- **Fecha:** 2026-06-03
- **Contexto:** el endpoint de razas requiere exponer lista + metadatos para consumo de filtros y futura evolucion.
- **Decision:** definir respuesta con forma `{breeds, total}` en lugar de lista plana.
- **Consecuencias:** consistencia de contrato con endpoints de listado y expansion sencilla sin breaking changes mayores.
- **Impacto en spec:** seccion §5 actualizada
