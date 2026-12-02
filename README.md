# Nexo Soporte

Daniela Peña y Mirko Flores

Nexo responde consultas de soporte con documentos de Servicios Andinos, una empresa ficticia. Esta versión incorpora observabilidad: tiempos, estados, fuentes recuperadas y errores por ejecución.

## Abrir

Necesitas Python 3.11 o superior. Desde esta carpeta:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/abrir_nexo.ps1
```

También puedes abrir `iniciar.cmd`. Consulta: http://127.0.0.1:8765. Monitoreo: http://127.0.0.1:8765/dashboard.

En otro equipo, instala los modelos una sola vez:

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File scripts/instalar_ollama.ps1
```

La consulta documental funciona sin Ollama. El asistente LLM usa `qwen3:4b` y `embeddinggemma`. Las carpetas `.runtime` con modelos y `.cache` son locales y no se publican.

## Repetir la evaluación

```console
python -m unittest discover -s tests -v
python scripts/observar.py --mode documental --repeats 3
python scripts/observar.py --mode llm --repeats 3
```

Cada evaluación contiene 16 consultas sintéticas con tres repeticiones. Incluye preguntas habituales, paráfrasis, seguimiento y consultas fuera del tema. Los resultados quedan en `evidencias/observabilidad_documental.json` y `evidencias/observabilidad_llm.json`. En el dashboard selecciona la evaluación que quieras revisar.

Precisión significa fuentes relevantes entre fuentes recuperadas; no es exactitud de la respuesta. La consistencia compara fuentes y estados entre repeticiones. La latencia incluye la carga de modelos si ocurre durante la llamada. Los errores técnicos se separan de abstenciones y respuestas que requieren revisión.

## Privacidad y límites

Las trazas locales guardan identificador, fecha, modo, estado, tiempos, fuentes y tipo de error; no preguntas, respuestas, IP ni contraseñas. Se depuran al registrar una nueva consulta: siete días y un máximo de 1000 registros. El panel es local; no tiene acceso multiusuario. No debe exponerse a internet. Las evidencias de evaluación contienen solo ejemplos sintéticos.

Nexo no cambia contraseñas ni crea cuentas. Las fuentes externas son resúmenes guardados con sus enlaces, no búsquedas web en vivo. Antes de usarlo en una organización se necesitan permisos por usuario, revisión de seguridad y responsables de los documentos.

## Entrega de observabilidad

- `entregables/EP3/informe_EP3_Daniela_Pena_Mirko_Flores.docx`: informe.
- `evidencias/observabilidad_*.json`: métricas y trazas reproducibles.
- `docs/arquitectura.svg`: arquitectura del asistente original.

La entrega actual está en `entregables/EP3`. El ZIP de EP3 incluye únicamente los documentos de esta etapa.
