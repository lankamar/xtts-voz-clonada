# XTTS Voz Clonada (LANKAMAR TTS v2)

Servidor local de texto a voz que **habla con tu propia voz**. Usa el modelo **XTTS v2** (Coqui, fork mantenido por Idiap): a partir de unas muestras grabadas, sintetiza cualquier texto en español. Corre en tu computadora, con una página web sencilla para escribir y escuchar.

## El problema

Marcelo estudia e investiga conversando con modelos de lenguaje, y leer en pantalla durante horas cansa. Quería **escuchar** esas respuestas, y no con una voz genérica de la nube, sino con una voz propia, sin depender de un servicio externo. También sirve para narrar material educativo. La historia completa está en [`BITACORA.md`](BITACORA.md).

## Qué hace

- **Servidor Flask** en `http://127.0.0.1:5001`, que sirve también la página web: por eso no hay problemas de CORS.
- **`POST /tts`** con `{"text": "..."}` devuelve un WAV (24 kHz, 16 bits).
- **Voz clonada** a partir de `server/speakers/muestra_01.wav` … `muestra_04.wav` (o una sola, `muestra.wav`). Con varias muestras, XTTS promedia la voz y el acento queda más estable.
- **SSML básico:**
  - `<break time="400ms"/>` agrega pausas;
  - `<prosody rate="slow">` cambia la velocidad, entre 0,5 y 2,0;
  - `<sub alias="...">` reemplaza un texto por otro;
  - `<p>` y `<s>` hacen pausas naturales.
- Idioma fijo: **español**. El modelo conoce otros 16, pero la app no tiene selector.

## Privacidad y licencias

- La síntesis es local. Internet se usa solo la primera vez, para descargar el modelo (unos 2 GB), y para la tipografía de la página.
- **Las muestras de voz no se suben nunca al repositorio** (`.gitignore` excluye `server/speakers/` y los archivos de audio). Una voz es un dato biométrico: clonala solo si es tuya o tenés permiso expreso de su dueño.
- **El código** de este repositorio es MIT.
- **El modelo XTTS v2** tiene otra licencia, la [Coqui Public Model License](https://coqui.ai/cpml) (ver la [ficha oficial del modelo](https://huggingface.co/coqui/XTTS-v2)), que **no permite uso comercial**. Por eso este proyecto sirve para uso personal, educativo y de investigación, pero no para vender audio generado con él.

## Instalación

Requisitos: **Python 3.11**. No se necesita GPU, aunque sin ella la síntesis es lenta. Con 8 GB de RAM funciona si cerrás los otros programas.

```bash
./setup.sh          # Linux/Mac/WSL (agregá «cuda» si tenés GPU NVIDIA)
./start_server.sh
```

En Windows: `setup.bat` y después `start.bat`.

Antes de iniciar, copiá tus muestras en `server/speakers/`: WAV mono, de al menos 6 segundos cada una, con voz clara y sin música. Después abrí http://127.0.0.1:5001.

Las versiones de `requirements.txt` están fijadas a propósito: `coqui-tts 0.25.3` necesita `torch 2.5.1` y `transformers 4.46.2`. Con versiones más nuevas, el modelo no carga.

## Estado y límites

- Funcionó en Windows con las muestras de Marcelo. El acento sale más neutro que rioplatense, y por eso se agregaron las varias muestras. En una PC de 8 GB y sin GPU es lento.
- No hay pruebas automáticas del modelo, porque exigiría descargar 2 GB en cada corrida. El CI prueba el parser SSML, que es la parte propia del proyecto.
- Versiones anteriores del README describían otro servidor (`xtts-api-server` en el puerto 5051, con `/docs`, `/speakers` y CORS abierto). Ese código ya no está: el servidor actual es el de `server/server.py`.

## Historial

- **2.1 (13/12/2026):**
  - El parser SSML se separó en `server/ssml.py`, con pruebas.
  - Las pausas y la velocidad fuera de rango ya no rompen la síntesis.
  - El navegador ya no recibe la traza completa del error.
  - Los scripts de instalación usan Python 3.11 y `torch 2.5.1`, y los de arranque lanzan el servidor real.
  - Se protegieron las muestras de voz en `.gitignore`.
  - El README describe el código actual y la licencia del modelo.
- **2.0:** servidor Flask propio, varias muestras de voz y SSML.
- **1.0:** primera versión con `xtts-api-server`.

## Autor

**Marcelo Omar Lancry Kamycki** (LANKAMAR). Licenciado en Enfermería, IA aplicada a salud y educación. Hospital de Clínicas, Universidad de Buenos Aires. [github.com/lankamar](https://github.com/lankamar)

---

*Investigación de Marcelo, basada en evidencia y a la espera de la revisión de sus pares.*
