<!-- Title: FEAT-XXXX: <título corto> -->

## Feature
- ID: FEAT-XXXX
- Spec: [spec/FEAT-XXXX-<slug>.md](../spec/FEAT-XXXX-<slug>.md)
- Estado final en `feature_list.json`: `done`

## Resumen
<!-- 1-3 líneas describiendo el cambio. -->

## Trazabilidad SDD
- [ ] Existe `spec/FEAT-XXXX-*.md` con `status: spec-ready` o superior antes del primer commit de código.
- [ ] No hubo cambios de alcance respecto a la spec, o están registrados en `memory/FEAT-XXXX/decisions.md`.
- [ ] `memory/FEAT-XXXX/00-history.md` contiene el veredicto del tester.

## Gates
- [ ] `pytest` verde (adjuntar resumen o link a CI).
- [ ] `playwright test` verde (si aplica).
- [ ] `npm run build` verde (cliente Astro).
- [ ] Revisión humana realizada.

## Escenarios cubiertos
<!-- Lista de IDs de escenarios Gherkin de la spec (sección 6) cubiertos por tests. -->
- BR-01
- BR-02

## Notas para revisor
<!-- Decisiones técnicas, riesgos asumidos, follow-ups. -->
