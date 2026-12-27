# Desarrollo

## Compilar el .exe

```powershell
powershell -ExecutionPolicy Bypass -File .\build.ps1
```

Crea el entorno, instala las dependencias, genera el logo, ejecuta las pruebas, compila `dist\JabsDLP.exe` con
PyInstaller y pasa la revisión de privacidad (`scripts\revisar_privacidad.py`).

Para ejecutarla desde el código: `python main.py` (con `--debug` se abren las herramientas de desarrollo).

## Estructura

| Ruta | Contenido |
| --- | --- |
| `main.py` | Ventana (pywebview) y arranque |
| `jabsdlp/formatos.py` | Opción recomendada, criterios y selectores de formato |
| `jabsdlp/gestor.py` | Cola: paralelo ilimitado o limitado, cancelar y reintentar |
| `jabsdlp/trabajo.py` | Cada descarga con yt-dlp, su progreso y la conversión por GPU |
| `jabsdlp/ffmpeg_tools.py` | Localizar o descargar ffmpeg, detectar la GPU y recodificar |
| `jabsdlp/cookies.py` | Normalización de cookies Netscape |
| `jabsdlp/actualizador.py` | Actualización de yt-dlp (estable o nightly) sin recompilar |
| `jabsdlp/ver.py`, `proxy.py`, `ver_torrent.py` | Pestaña Ver: resolver la fuente, proxy local y torrents |
| `jabsdlp/biblioteca.py`, `colecciones.py` | Biblioteca de archivos y colecciones |
| `jabsdlp/captura.py` | Atajo global y vigía del portapapeles |
| `jabsdlp/registro_app.py` | Log propio de la app |
| `ui/` | Interfaz (HTML, CSS y JS; solo `ui/vendor/hls.min.js` es de terceros) |
| `android/` | App de Android (Kotlin + Chaquopy), reutiliza `ui/` y `jabsdlp/` |

## Dónde buscar según el fallo

| Si falla… | Empieza por… | Pruebas |
| --- | --- | --- |
| Buscar, instalar o cambiar de canal de yt-dlp | [actualizador.py](../jabsdlp/actualizador.py) para PyPI, caché, verificación y carga al reiniciar. En [api.py](../jabsdlp/api.py), busca `buscar_ytdlp` y `restaurar_ytdlp`. | [test_actualizador.py](../tests/test_actualizador.py) |
| Analizar un enlace o leer cookies | [analizador.py](../jabsdlp/analizador.py) para la llamada a yt-dlp y sus avisos, [cookies.py](../jabsdlp/cookies.py) para el origen elegido y los archivos Netscape, [utilidades.py](../jabsdlp/utilidades.py) para `clasificar_error`. | [test_ajustes.py](../tests/test_ajustes.py) y [test_mejoras_12.py](../tests/test_mejoras_12.py) |
| Mostrar esos ajustes o mensajes | Busca `pintarAjustes` en [app.js](../ui/app.js), `aj-cookies-modo` o `buscar-ytdlp` en [index.html](../ui/index.html) y el texto en español en [i18n.js](../ui/i18n.js). | [test_ui_sintaxis.py](../tests/test_ui_sintaxis.py) |

Para ejecutar solo las pruebas de estos dos flujos:

```powershell
python -m pytest -q tests/test_actualizador.py tests/test_ajustes.py tests/test_mejoras_12.py tests/test_ui_sintaxis.py
```

## Android

La versión de Android está en `android/` y usa las mismas carpetas `ui/` y `jabsdlp/`. Cómo está hecha y cómo se pasa una versión nueva: [android/PORTAR.md](../android/PORTAR.md).
