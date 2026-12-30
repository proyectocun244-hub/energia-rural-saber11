# Tarjeta del modelo

**Versión v1.0 (ACA 3).** Modelo final: XGBoost. Estima el puntaje global rural promedio de Saber 11 por municipio y año. Se reentrena en segundos con `notebooks/ACA3_etapa_4.ipynb`, por lo que no se guarda un archivo binario.

- **Datos:** ICFES y UPME, 2019, 2020 y 2022. 2.627 municipio-año (2.105 de entrenamiento y 522 de prueba, sin municipios compartidos).
- **Entradas:** 13 variables de hogar, conectividad, colegio, territorio y cobertura eléctrica (`A2_T03_seleccion_variables.csv`). Ninguna se calcula con el puntaje.
- **Hiperparámetros:** n_estimators 350, learning_rate 0,0197, max_depth 4, subsample 0,78, colsample_bytree 0,52, reg_lambda 0,34 (Optuna, 40 pruebas, semilla 42).
- **Selección:** empata con la votación, LightGBM, el bosque aleatorio y SVR (Friedman y Nemenyi); se elige por ser un solo modelo explicable.

| Métrica en prueba | XGBoost | IC 95 % | Línea base |
|---|---|---|---|
| RMSE (puntos) | 14,61 | 13,13 a 16,11 | 24,85 |
| MAE (puntos) | 11,07 | 9,99 a 12,19 | 19,09 |
| R² | 0,65 | 0,56 a 0,72 | -0,00 |

- **Versión para uso operativo:** 7 variables (departamento, computador, estrato, internet, ICEE × internet, colegio oficial, madre con media o más), con RMSE de validación de 14,45.
- **Uso previsto:** describir y comparar municipios, y apoyar la priorización.
- **Usos no recomendados:** inferir causalidad, evaluar estudiantes, aplicarlo a regiones sin datos o a años posteriores sin validarlo.
- **Límites:** error mayor en Pacífica y en municipios con 30 estudiantes o menos; al dejar una región por fuera, el R² es casi cero o negativo en cuatro de cinco; el ICEE no mide la calidad del servicio.
