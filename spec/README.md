# `spec/` — Specs derivadas de features

Una spec por feature, nombrada `FEAT-XXXX-slug.md`, basada en [`_template.md`](./_template.md).

Reglas:
1. Las crea el agente **architect** a partir de entradas en `feature_list.json`.
2. Son la **única fuente de verdad** consumida por **developer** y **tester**.
3. No se editan implícitamente: cualquier cambio de alcance vuelve a pasar por el architect y se registra en `memory/FEAT-XXXX/`.
