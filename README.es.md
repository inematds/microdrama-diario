# microdrama-diario

[![microdrama-diario — tu telenovela de 60 segundos, un episodio por día](guia/assets/banner-es.jpg)](https://inematds.github.io/microdrama-diario/guia/es/)

**🇧🇷 [Português](README.md) · 🇺🇸 [English](README.en.md) · 🇪🇸 [Español](README.es.md)**

Los ejemplos y el kit están en portugués.

## Qué es

Quieres publicar una novela corta todos los días, pero no tienes actores, cámara ni tiempo para filmar. **microdrama-diario** es un kit gratis para Claude Code (el asistente de programación de Anthropic que trabaja en una carpeta de tu computadora): describes la serie en una línea y escribe los episodios revisados según 5 reglas de historia. Codex (el asistente de ChatGPT que también dibuja) hace el storyboard, la página con un cuadro de cada escena, y Kling (un generador de video por IA) anima los cuadros, solo después de que apruebes el precio. Los diálogos salen en portugués, con la voz de cada personaje sincronizada con sus labios. Necesitas las suscripciones de Claude, ChatGPT y Kling, y alguien que sepa abrir la terminal de la computadora.

## 📖 Guía de uso

Guía completa, con los dos episodios de ejemplo: **https://inematds.github.io/microdrama-diario/guia/es/**

## Qué hay aquí

| Carpeta | Qué |
|---|---|
| `COMECE-AQUI.md` | El recorrido en 10 minutos de lectura |
| `prompts/` | P1–P7: los prompts para pegar en Claude Code, en orden |
| `serie-modelo/` | Una carpeta de serie lista: la skill `episodio`, las herramientas, las reglas de la historia, los modelos |
| `checklists/` | Revisar el storyboard, las 5 reglas de calidad, antes de publicar |
| `exemplos/` | Dos series hechas con el kit: fichas, storyboard, guion revisado, escenas y el episodio 1 |

## Qué necesitas

- **Claude Code** (plan de pago de Claude).
- **Codex CLI** con sesión iniciada en tu cuenta de ChatGPT: hace todas las imágenes (fichas y storyboard) dentro del límite de tu plan.
- **Kling** con suscripción y la CLI oficial (`npm i -g @klingai/cli-global`, después `kling login`): crea los clips usando créditos de la suscripción.
- **Python 3 + Pillow**, **ffmpeg**.
- Para el doblaje: **conda** con el entorno `chatterbox` (`conda create -n chatterbox python=3.11 -y && conda run -n chatterbox pip install chatterbox-tts faster-whisper`). El kit incluye `ferramentas/dublar_cena.py`, que usa ese entorno. Funciona sin GPU, solo que más lento.

## El proceso, de principio a fin

Leyenda: 🧠 tú + Claude Code en la carpeta de la serie · ⚙️ herramienta del kit · 🎬 servicio de tu suscripción

**Una vez por serie (unos 30 min)**

1. ⚙️ Copia `serie-modelo/` con el nombre de la serie: `cp -r serie-modelo minha-serie && cd minha-serie && claude`
2. 🧠 **P1** — tu idea en una línea → Claude hace hasta 5 preguntas → `briefing.md`
3. 🧠 **P2** — temporada de 5 episodios + guion del episodio 1 → `temporada.md`, `episodio-01-roteiro.md`
4. 🧠 **P3** — revisa el guion con las 5 reglas de la historia y corrige solo lo que falló
5. 🧠 **P4** — aspecto visual de la serie + fichas de referencia → `prompts/fichas.md`
6. ⚙️🎬 `python3 ferramentas/figuras.py` — Codex dibuja el rostro y la ficha de cada personaje, lugar y objeto → `fichas/` (costo cero)
7. ⚙️ `mkdir -p vozes && cp modelos/notas-da-serie.modelo.md notas-da-serie.md`; graba ~10 s de voz limpia por personaje y conviértela (`ffmpeg -i lucia.m4a -ar 24000 -ac 1 vozes/lucia.wav`); completa la tabla **Voces** de `notas-da-serie.md`

**Todos los días (de 30 a 60 min, la mayor parte esperando)**

8. 🧠 **P6** — `faz o episódio um` (haz el episodio uno) (después `faz o episódio dois`…) → guion + revisión + `prompts/epNN-cenas.md`
9. ⚙️🎬 `python3 ferramentas/figuras.py --cenas prompts/epNN-cenas.md` y `python3 ferramentas/episodio.py quadro NN` → storyboard con Codex
10. 🧠 **PARADA 1** — revisa `storyboard/epNN/quadro.html` con `checklists/storyboard.md`; los cuadros incorrectos se rehacen gratis
11. ⚙️ `python3 ferramentas/episodio.py plano NN` + `python3 ferramentas/kling.py video/epNN/plano.json --seco` → clips, segundos y créditos
12. 🧠 **PARADA 2** — no se paga nada antes de tu aprobación en el chat (puedes pedir una prueba de 2 escenas antes)
13. ⚙️🎬 `python3 ferramentas/kling.py video/epNN/plano.json --aprovado="<seu OK>"` → clips en Kling, de 2 en 2; cada pedido se guarda antes de descargar
14. ⚙️ `python3 ferramentas/episodio.py dublar NN` → cada diálogo se vuelve a grabar con la voz del personaje, sincronizada con sus labios
15. ⚙️ `python3 ferramentas/episodio.py montar NN` → `video/epNN/epNN-final.mp4`: nombre en pantalla, subtítulo corto encima de los botones, texto en pantalla, último cuadro en blanco y negro
16. 🧠 La skill actualiza `notas-da-serie.md` (historia hasta ahora, hilos abiertos, gastos) para que el episodio de mañana recuerde el de hoy
17. 🧠 `checklists/antes-de-postar.md` → publica con la etiqueta de IA activada

## Cuánto cuesta

- **Imágenes:** cero, aparte de tu plan de ChatGPT (Codex). Los 11 cuadros de un episodio + 8 fichas caben de sobra en un día.
- **Video:** Kling `kling-video-v3_0`, 720p con sonido: **9 créditos por segundo** (medido: 45 créditos por clip de 5 s). Un episodio de 60 s ≈ **540 créditos**. 1080p cuesta más. `kling.py` guarda el saldo antes y después en `video/epNN/gastos.json`.
- **Voz:** cero (local).

## Las 5 reglas de la historia

1. **Primero la pregunta** — empieza en un momento que haga preguntarse «¿por qué?».
2. **Haz que nos importe** — la protagonista hace algo bueno y la maltratan por ello.
3. **El público sabe más** — muestra un secreto que la protagonista no ve.
4. **Cada giro transforma** — conecta los giros con «pero» o «entonces», nunca con «y luego».
5. **Resuelve y vuelve a abrir** — entrega la victoria y abre una pregunta mayor.

## Los ejemplos

- `exemplos/a-herdeira-da-padaria/` — una pastelera acusada de robo descubre que heredó la panadería. 11 escenas, 59 s.
- `exemplos/o-entregador-e-o-dono/` — un repartidor humillado por la administradora del edificio es el fundador de la app que ella quiere prohibir. 9 escenas, 45 s.

Cada ejemplo tiene briefing, temporada, guion con la tabla de las 5 reglas, fichas, storyboard, escenas y el episodio final (en la guía). Las voces de los ejemplos no están en el repositorio: graba las tuyas.

## Licencia

MIT.