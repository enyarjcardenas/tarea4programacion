# Análisis exploratorio e identificación de patrones temporales y geográficos de terremotos (1965 y 2016)

Dashboard interactivo en Streamlit · Dataset "Significant Earthquakes 1965–2016", recopilados por Servicio Geológico de Estados Unidos.

## Descripción

Este dashboard interactivo permite explorar, de forma sencilla y visual, los terremotos significativos registrados en el mundo entre 1965 y 2016 por el Servicio Geológico de Estados Unidos (más de 23.000 eventos de magnitud 5,5 o superior). A través de filtros por tipo de evento, nivel de magnitud, profundidad y año, cualquier persona puede ver cómo cambian en tiempo real las métricas, tablas y gráficos, e identificar patrones sobre cuándo, dónde, qué tan fuertes y a qué profundidad ocurren estos fenómenos. Además de la exploración de los datos y sus visualizaciones, incluye una comparación estadística entre la profundidad de los terremotos y la de las explosiones nucleares, explicada en lenguaje claro, y una sección final que resume qué se analizó, qué se encontró, qué significa y qué acciones se recomiendan, pensada para que un público no técnico pueda comprender y usar sus conclusiones en la toma de decisiones.

## Captura del dashboard

![Captura del dashboard](captura_dashboard.png)


## Dashboard publicado

https://tarea4programacion-sismos.streamlit.app/


## Hallazgos principales

- Casi todos son terremotos naturales. 99,2% de los eventos (23.232) son terremotos; el resto son explosiones nucleares (175) y otros eventos poco frecuentes (5).
- La mayoría son moderados. 68,6% tuvo una fuerza entre 5,5 y 5,9. Los terremotos de 8,0 o más son muy raros: 40 en 52 años.
- No ocurren en cualquier lugar. Los puntos del mapa dibujan franjas bien definidas, sobre todo alrededor del océano Pacífico (el llamado Cinturón de Fuego). Los más fuertes se concentran en lugares como Chile, Japón y Alaska.
- La mayoría ocurre cerca de la superficie. 79,5% de los terremotos ocurre a menos de 70 km de profundidad; la mitad, a menos de 33 km. Solo 5,7% es muy profundo (300 km o más).
- Las explosiones nucleares están casi en la superficie. En promedio ocurren a 0,3 km, frente a 71,3 km de los terremotos.
- Cada año se registran más eventos. Entre 1965 y 1969 hubo en promedio 290 terremotos al año; entre 2012 y 2016, 460. El máximo fue en 2011 con 713 (el año del gran terremoto de Japón).
- Relación importante. Se encontró una relación fuerte (81%) entre el número de estaciones que midieron la profundidad de un sismo y el número que midieron su magnitud. Esto no significa que una cifra cause la otra, sino que la -cobertura de estaciones es un factor común en cómo se documenta cada evento. Se sugiere usar este dato como indicador de confianza del registro y revisar con cautela los eventos que tienen pocas estaciones.

## Instalación y ejecución local

1. Instalar Python 3.10 o superior desde https://www.python.org (en Windows, marcar la opción *Add Python to PATH*).
2. Descargar o clonar este repositorio y abrir una terminal en la carpeta del proyecto.
3. Instalar las librerías:

   ```
   pip install -r requirements.txt
   ```

4. Ejecutar la aplicación:

   ```
   streamlit run app.py
   ```

5. Abrir en el navegador la dirección http://localhost:8501 (normalmente se abre sola).

## Estructura del repositorio

```
app.py                 Código del dashboard
database.csv           Datos (23.412 registros, 22 variables)
requirements.txt       Librerías necesarias
README.md              Este documento
captura_dashboard.png  Captura de pantalla
```

## Fuente de los datos

Dataset: Significant Earthquakes 1965–2016
Fuente: USGS (Servicio Geológico de Estados Unidos) / Kaggle
Link: https://www.kaggle.com/datasets/usgs/earthquake-database

## Autor

Enyar Jamilton Cardenas Chavarria · Programación para el análisis de datos · Universidad Nacional Abierta y a Distancia (UNAD) · Diciembre de 2026
