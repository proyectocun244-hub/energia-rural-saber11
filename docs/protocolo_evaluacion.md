# Protocolo de evaluación (fijado en el ACA 1, antes de cualquier prueba formal)

Enfoque descriptivo/diagnóstico. Cualquier cambio se justifica en `bitacora_decisiones.csv`.

| Elemento | Definición / fórmula | Referencia o regla |
|---|---|---|
| KPI 1. Puntaje global rural | PG(m,t) = promedio de punt_global de estudiantes rurales del municipio m en el año t | Media nacional rural del año; línea base 2019 |
| KPI 2. Brecha urbano–rural | BUR(m,t) = PG urbano − PG rural | Brecha nacional 2019 |
| KPI 3. ICEE rural | VCS rural / VT rural × 100 | ICEE rural nacional del año; bandas <70 %, 70–95 %, ≥95 % |
| KPI 4. Diferencia por cobertura | PG medio (Alta) − PG medio (Baja) | Grupo de control: banda Alta |
| KPI 5. Asociación | ρ de Spearman con IC 95 % bootstrap (B = 2.000, semilla 42) | ρ = 0 |
| KPI 6. Varianza asociada | ΔR² del ICEE sobre controles socioeconómicos + efectos fijos de año | ΔR² = 0 |
| Pruebas (ACA 3) | H1 Spearman por año/región; H2 Kruskal–Wallis + Dunn; H3 Mann–Whitney + delta de Cliff; H4 panel con efectos fijos y errores agrupados por municipio; H5 interacción ICEE × año | α = 0,05; corrección de Holm |
| Validación | Robustez por año, región, umbral de estudiantes, ICEE con/sin transferencias, áreas | Mismo signo e IC sin cero en ≥2 de 3 años |
| Criterio de éxito | \|ρ\| ≥ 0,10 con IC 95 % sin cero en ≥2 de 3 años y ΔR² ≥ 0,02 con p < 0,05 tras Holm | Cohen (1988) |

## Ampliación del protocolo en el ACA 2 (registrada en la bitácora el 2026-11-20)

La guía del ACA 2 pide desarrollar los objetivos 2 y 3. Por eso las pruebas H1–H5 se adelantan al ACA 2 y se agrega una batería de modelos de regresión para el OE3, sin cambiar los KPIs ni el criterio de éxito anteriores. En el ACA 3 se agregan la comparación estadística entre modelos, los intervalos de confianza y SHAP.

| Elemento | Definición | Regla |
|---|---|---|
| Control socioeconómico en H1 | ρ parcial de Spearman (controles: % estrato 0–2, % madre con media o más, % oficial, % viviendas rurales) | IC 95 % bootstrap (B = 2.000); Holm |
| Partición | `GroupShuffleSplit` por municipio: 80 % entrenamiento, 20 % prueba, separada antes de cualquier transformación | Ningún municipio queda a la vez en entrenamiento y prueba |
| Validación | `GroupKFold` de 5 pliegues con barajado, repetido 3 veces (15 particiones), agrupado por municipio | Todo el preprocesamiento va dentro del `Pipeline` |
| Métrica principal de la batería | RMSE (puntos de Saber 11) | Media ± D. E. en las 15 particiones y en prueba |
| Métricas secundarias | MAE, MAPE, R² y tiempo de entrenamiento | — |
| Línea base | `DummyRegressor` (media de entrenamiento) | Un modelo es útil si su RMSE es menor que el de la línea base |
| Optimización | Optuna (TPE, semilla 42), el mismo número de pruebas por modelo, sobre 5 particiones de entrenamiento distintas de las de evaluación | La prueba nunca participa en la búsqueda |
| Ablación | El mejor modelo con y sin ingeniería de características (Wilcoxon pareado), y sacando un grupo de variables cada vez | ΔRMSE y ΔR² |
| Archivo para el ACA 3 | `results/tables/metricas_por_particion.csv` (una fila por modelo y partición) | Prueba de Friedman/Nemenyi e intervalos de confianza en el ACA 3 |
