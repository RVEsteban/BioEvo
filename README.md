# BioEvo Core

[![License: Proprietary](https://img.shields.io/badge/License-Proprietary-red.svg)](LICENSE)
[![GitHub Pages](https://img.shields.io/badge/Landing_Page-Live-38bdf8)](https://rvesteban.github.io/BioEvo/)
[![FermentLab](https://img.shields.io/badge/FermentLab-v2.2.0_Live-3fb950)](https://rvesteban.github.io/BioEvo/FermentLab/)
[![Zero Telemetry](https://img.shields.io/badge/Telemetry-Zero_Cloud-3fb950.svg)](#principios-fundacionales)

**BioEvo Core** es un ecosistema de herramientas de software científico de computación local orientadas a investigación biológica, bioestadística, modelado cinético de fermentaciones y síntesis de literatura científica. Todas las aplicaciones están concebidas bajo el paradigma **local-first**: ejecución directa en la máquina o navegador del usuario, procesamiento seguro y cero telemetría externa.

---

## 🧭 Principios Fundacionales

1. **Ejecución Local Nativa (Zero-Cloud):** Ningún dato, manuscrito, formulación experimental o conjunto de mediciones sale del equipo del investigador. No existen llamadas a servidores remotos de inferencia ni almacenamiento en la nube.
2. **Modelos y Algoritmos Transparentes:** Empleo de motores de inteligencia artificial locales (Ollama) y ecuaciones deterministas documentadas (cinética microbiana RK2, pruebas de normalidad e índices ecológicos) sin dependencias comerciales cautivas.
3. **Licencia de Autor y Evaluación Académica:** Software distribuido de forma gratuita para investigación, docencia y evaluación personal bajo términos públicos y claros definidos en el archivo `LICENSE`.

---

## 📦 Estructura del Proyecto

El repositorio está organizado en módulos especializados:

```text
BioEvo/
├── index.html              # Landing page estática desplegada en GitHub Pages
├── README.md               # Visión global del repositorio
├── FermentLab/             # BioEvo FermentLab: simulador cinético interactivo de bioprocesos
│   └── index.html          # Aplicación web 100% autocontenida (HTML5 Canvas + RK2)
├── labstats/               # BioEvo Stats (LabStats): tablas bioestadísticas y exportación a LaTeX
└── cronos/                 # Cronos Desktop: análisis de literatura con LLMs locales
```

### Resumen de Módulos

| Módulo | Enfoque | Tecnologías Clave | Estado |
| :--- | :--- | :--- | :--- |
| [**BioEvo FermentLab**](./FermentLab/) | Simulador cinético de bebidas fermentadas y bioprocesos: EDO RK2 (Monod, Rosso CTMI, Levenspiel, Ley de Henry), ideal dinámico por volumen y estilo, presión/ruptura, oxidación cromática y guarda hasta 365 días | HTML5 Canvas, JavaScript Vanilla (100% local) | Estable (`v2.2.0`) |
| [**BioEvo Stats**](./labstats/) | Procesamiento bioestadístico, diagnóstico de normalidad (Shapiro-Wilk), diversidad ecológica (α y β) y exportación directa a tablas LaTeX (`booktabs`) | Python, pandas, scipy, statsmodels | Estable (`v1.0.0`) |
| [**Cronos Desktop**](./cronos/) | Síntesis y extracción de literatura científica (PDFs, preprints) mediante LLMs locales | Python, Ollama, LangChain/LlamaIndex | En desarrollo |

---

## 🧪 Destacados de BioEvo FermentLab (`v2.2.0`)

- **Motor Cinético Acoplado (RK2 / Heun):** Integración numérica con bandas de incertidumbre al 95%, efecto Crabtree, sacarificación enzimática paralela (Koji) y balance térmico metabólico dependiente del volumen.
- **Ideal Dinámico por Volumen y Estilo:** Calibración automática de temperatura ambiente, inóculo y YAN para cualquier escala (1.0 a 500.0 L) en perfiles *Seco*, *Semi-Seco*, *Semi-Dulce*, *Dulce/Postre*, *Espumoso (Spunding)*, *Destilable* y *Ácido/LAB*.
- **Catálogo de Matrices y Cepas:** 6 matrices base con sub-variedades (frutas con cálculo de chaptalización, estilos de hidromiel, cerveza Ale/Lager/Stout/Kveik, chicha andina, sake y mostos destilables) y 9 cepas microbianas (incluyendo levadura de vino, cerveza Ale/Lager, panificación, Kveik y consorcio andino).
- **Física Visual en Tiempo Real:** Biorreactor animado con silueta por envase, turbidez celular, cambio cromático RGB por oxidación, simulación de ruptura por sobrepresión, horizonte de maduración hasta 365 días y exportación a CSV / protocolo técnico.

---

## 🌐 Sitio Web y Demostración

- **Portal Principal (BioEvo Core):** 👉 [https://rvesteban.github.io/BioEvo/](https://rvesteban.github.io/BioEvo/)
- **Simulador Interactivo (BioEvo FermentLab):** 👉 [https://rvesteban.github.io/BioEvo/FermentLab/](https://rvesteban.github.io/BioEvo/FermentLab/)

---

## ☕ Apoyo al Creador y Sostenibilidad

BioEvo Core es y seguirá siendo gratuito para uso académico y local, sin funciones bloqueadas ni suscripciones. Si estas herramientas aportan valor a tu investigación o docencia y deseas respaldar su desarrollo continuo, puedes aportar de forma voluntaria:

- **Wompi (Tarjetas de crédito / débito y PSE Colombia):** Disponible a través del modal en la [landing page](https://rvesteban.github.io/BioEvo/).
- **Nequi / Transfiya:** Recaudo directo en Colombia.
- **Criptoactivos:** Transferencias en USDT sobre red Polygon (PoS).

---

## 📄 Licencia y Derechos de Autor

Copyright (c) 2026 Esteban Rosero / BioEvo Core. Todos los derechos reservados.

Este software, su código fuente, ejecutables y documentación asociada se distribuyen bajo una Licencia Propietaria Comercial. Queda terminantemente prohibida su copia, distribución, modificación, descompilación, comercialización o sublicenciamiento sin el consentimiento previo y por escrito del autor. Para detalles sobre términos de uso y exención de responsabilidades, consulta el archivo `LICENSE`.
