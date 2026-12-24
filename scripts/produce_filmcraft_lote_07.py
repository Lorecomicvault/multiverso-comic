"""
Lote 7 Viral Mastery (Receta Top #1 439K + FilmCraft 60FPS Rápido) — 10 Videos (>33s)
======================================================================================
Aplica 1:1 las métricas ganadoras extraídas del análisis forense (439K / 398K / 326K views):
1. 100% Full-Bleed 9:16 sin bordes borrosos ni códigos de barras (crop exacto por viñeta focal).
2. 8 cortes visuales sincronizados (~4.2s por plano) acoplados frase a frase al guion.
3. Subtítulos Impact Itálica centrados (y=1000), 1-2 palabras por golpe, Blanco + Amarillo (#FFFF00).
4. Sin píldora blanca gigante arriba (inmersión visual total desde 00:00).
5. Voz rápida ~175 WPM (sin silencios muertos ni cola vacía al final) + loudness -11.5 LUFS.
6. Exportación FilmCraft GPU 1080x1920 @ 60fps en ~2 min/video (single_layer + vbr1Pass).
"""

import argparse
import json
import os
import shutil
import subprocess
import sys
import time
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(PROJECT_ROOT))
os.chdir(str(PROJECT_ROOT))

import requests
from src.filmcraft_engine import assemble_filmcraft_reel, get_media_duration
from src.transcribe import extract_scene_word_timings
from scripts.produce_lote_common import (
    PROFILE_REFERENCIA,
    PROFILE_ZAZOOM,
    render_minimal_text_thumb,
)

VOICEBOX_URL = "http://127.0.0.1:17493"
SCHEDULED_QUEUE = PROJECT_ROOT / "scheduled_queue"
CURATED_BASE = PROJECT_ROOT / "assets" / "curated_panels"
SRC = PROJECT_ROOT / "assets" / "comics_source"
SRC5 = PROJECT_ROOT / "assets" / "comics_source_lote5"


def _imgs(p: Path) -> list[Path]:
    return sorted(
        [
            x
            for x in Path(p).rglob("*")
            if x.suffix.lower() in (".jpg", ".jpeg", ".png")
            and "zwater" not in x.name.lower()
            and not x.name.lower().startswith("zz")
            and not x.name.lower().startswith("xsou")
        ]
    )


def _ensure_voicebox_alive():
    try:
        r = requests.get(f"{VOICEBOX_URL}/health", timeout=2)
        if r.status_code == 200:
            return
    except Exception:
        pass
    print("  [Voicebox Watchdog] Servidor caído — reiniciando daemon CUDA...", flush=True)
    subprocess.run(["powershell", "-Command", "Stop-Process -Name voicebox-server-cuda -Force -ErrorAction SilentlyContinue"], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    time.sleep(2.0)
    subprocess.run([sys.executable, str(PROJECT_ROOT / "scripts" / "start_voicebox_daemon.py")], check=True)


def synthesize_voicebox_urgent(text: str, out_wav: Path, profile_id: str, is_last: bool = False) -> Path:
    """Synthesizes Voicebox 0.6B ES with crisp silence trimming & auto-restart watchdog."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    payload = {
        "profile_id": profile_id,
        "text": text,
        "language": "es",
        "model_size": "0.6B",
        "normalize": True,
    }
    tail_pad = 0.22 if is_last else 0.04
    for attempt in range(1, 6):
        _ensure_voicebox_alive()
        for _ in range(60):
            try:
                act = requests.get(f"{VOICEBOX_URL}/tasks/active", timeout=5)
                if act.status_code == 200 and not act.json().get("generations"):
                    break
            except Exception:
                break
            time.sleep(1.5)
        try:
            r = requests.post(f"{VOICEBOX_URL}/generate", json=payload, timeout=25)
            if r.status_code != 200:
                time.sleep(3)
                continue
            gid = r.json()["id"]
        except Exception as e:
            print(f"  [Voicebox Conn Error] {e} (intento {attempt})", flush=True)
            time.sleep(3)
            continue

        conn_errs = 0
        for _ in range(240):
            time.sleep(1.0)
            try:
                h = requests.get(f"{VOICEBOX_URL}/history/{gid}", timeout=10).json()
                conn_errs = 0
            except Exception:
                conn_errs += 1
                if conn_errs >= 4:
                    break
                continue
            if h.get("status") == "completed":
                aud = requests.get(f"{VOICEBOX_URL}/audio/{gid}", timeout=30)
                raw_tmp = str(out_wav) + ".raw.wav"
                with open(raw_tmp, "wb") as f:
                    f.write(aud.content)
                subprocess.run(
                    [
                        "ffmpeg",
                        "-y",
                        "-i",
                        raw_tmp,
                        "-af",
                        (
                            "silenceremove=start_periods=1:start_duration=0.04:start_threshold=-42dB"
                            ":stop_periods=-1:stop_duration=0.08:stop_threshold=-42dB,"
                            f"aresample=48000,apad=pad_dur={tail_pad:.2f}"
                        ),
                        "-acodec",
                        "pcm_s16le",
                        str(out_wav),
                    ],
                    check=True,
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL,
                )
                try:
                    os.remove(raw_tmp)
                except OSError:
                    pass
                return out_wav
            elif h.get("status") == "failed":
                raise RuntimeError(f"Voicebox failed: {h}")
        raise RuntimeError(f"Voicebox timeout for {text[:30]}")
    raise RuntimeError(f"Voicebox retries exhausted for {text[:30]}")


# Verified asset pools
_INJ_DIRS = sorted([d for d in (SRC5 / "048_injustice_y1").iterdir() if d.is_dir()])
INJ16 = _imgs(_INJ_DIRS[15]) + _imgs(_INJ_DIRS[16])
INJ33_34 = _imgs(_INJ_DIRS[32]) + _imgs(_INJ_DIRS[33])

TW = _imgs(SRC / "thanos_wins")
ALL10 = sorted((SRC5 / "060_all_star" / "All Star Superman 010 (2008) (digital) (Minutemen-PhD)").glob("*.jpg"))

_ALL_DIRS = sorted([d for d in (SRC5 / "060_all_star").iterdir() if d.is_dir()])
ALL23 = _imgs(_ALL_DIRS[1]) + _imgs(_ALL_DIRS[2])

_JLA_DIRS = sorted([d for d in (SRC5 / "051_tower_babel").iterdir() if d.is_dir()])
JLA43_45 = _imgs(_JLA_DIRS[0]) + _imgs(_JLA_DIRS[2])
JLA44 = _imgs(_JLA_DIRS[1])

WWHX = _imgs(SRC5 / "054_wwh" / "11 - WWH - X-Men #01")[:15] + _imgs(SRC5 / "054_wwh" / "13 - WWH - X-Men #03")
WWH1 = _imgs(SRC5 / "054_wwh" / "10 - World War Hulk #01")
TG_END = _imgs(SRC5 / "059_thor_gorr_v1")[-45:]
S41_END = _imgs(SRC5 / "041_superior_v1")[-40:]


LOTE_07_PROJECTS = [
    {
        "slot": 71,
        "queue_folder": "071_fc_injustice_muerte_nightwing_arkham",
        "id": "fc_71_injustice_muerte_nightwing_arkham",
        "folder": "fc_71_injustice_muerte_nightwing_arkham",
        "title": "¡El Accidente Más Trágico de DC! El Día Que Damian Wayne Mató a Dick Grayson 🦇💔",
        "character": "Nightwing Injustice",
        "voice_mode": "referencia",
        "thumb_text": "DAMIAN MATÓ A DICK",
        "thumb_scene_idx": 4,
        "description": "En Injustice Año Uno, un motín en Arkham desató una pelea mortal entre hermanos: Damian Wayne lanzó su bastón sin saber que Dick Grayson caería para siempre.",
        "hashtags": "#Nightwing #Batman #Injustice #DamianWayne #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ16[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "La muerte más trágica de toda la Batifamilia ocurrió por un estúpido accidente entre hermanos."},
            {"src": INJ16[14], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Durante un motín brutal en el Asilo Arkham, Batman y Nightwing peleaban codo a codo."},
            {"src": INJ16[15], "crop": (0.02, 0.02, 0.98, 0.52), "text": "Pero Damian Wayne había traicionado a su padre para unirse al régimen tirano de Superman."},
            {"src": INJ16[16], "crop": (0.04, 0.02, 0.96, 0.44), "text": "Cegado por la rabia, Damian lanzó su bastón directo a la nuca de Dick Grayson."},
            {"src": INJ16[16], "crop": (0.42, 0.42, 0.98, 0.98), "text": "Sin reflejos a tiempo, Nightwing cayó de cabeza contra una roca partiéndose el cuello al instante."},
            {"src": INJ16[17], "crop": (0.04, 0.36, 0.96, 0.98), "text": "El motín entero quedó en silencio cuando Damian abrazó entre gritos el cuerpo sin vida."},
            {"src": INJ16[19], "crop": (0.48, 0.04, 0.98, 0.98), "text": "Bruce Wayne miró al joven Robin con hielo en los ojos y lo repudió para siempre:"},
            {"src": INJ16[21], "crop": (0.02, 0.02, 0.98, 0.52), "text": "Mi único hijo acaba de morir, y tú jamás volverás a llevar el manto."},
        ],
    },
    {
        "slot": 72,
        "queue_folder": "072_fc_thanos_wins_hulk_mascota_canibal",
        "id": "fc_72_thanos_wins_hulk_mascota_canibal",
        "folder": "fc_72_thanos_wins_hulk_mascota_canibal",
        "title": "¡Hulk Encadenado Como Perro! La Humillación Más Brutal del Rey Thanos ⛓️🟢",
        "character": "Thanos Mascota Hulk",
        "voice_mode": "zazoom",
        "thumb_text": "HULK ENCADENADO",
        "thumb_scene_idx": 0,
        "description": "En Thanos Wins, millones de años en el futuro, el viejo Rey Thanos mantiene al Hulk original encadenado en un pozo alimentándolo con héroes caídos.",
        "hashtags": "#Thanos #Hulk #ThanosWins #MarvelComics #CosmicGhostRider #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": TW[50], "crop": (0.02, 0.02, 0.98, 0.98), "text": "¿Sabías que en el futuro de Marvel, Thanos convirtió a Hulk en su perro guardián?"},
            {"src": TW[51], "crop": (0.04, 0.02, 0.96, 0.56), "text": "Tras conquistar toda la existencia, el Rey Thanos encadenó a Bruce Banner en un pozo oscuro."},
            {"src": TW[51], "crop": (0.46, 0.25, 0.98, 0.96), "text": "Desquiciado por siglos de aislamiento, Hulk devoraba la carne de los héroes que caían ahí."},
            {"src": TW[90], "crop": (0.02, 0.02, 0.98, 0.98), "text": "Cuando Silver Surfer irrumpió empuñando el Mjolnir para matar a Thanos, el titán solo sonrió."},
            {"src": TW[91], "crop": (0.02, 0.02, 0.98, 0.98), "text": "De un golpe rompió los muros del calabozo y soltó a la bestia hambrienta de las cadenas."},
            {"src": TW[93], "crop": (0.02, 0.02, 0.98, 0.98), "text": "Convertido en pura furia salvaje, Hulk saltó desde las sombras directo sobre el surfista plateado."},
            {"src": TW[94], "crop": (0.02, 0.02, 0.98, 0.98), "text": "Despedazó la defensa del digno heredero de Odín sin darle siquiera tiempo a levantar el martillo."},
            {"src": TW[98], "crop": (0.02, 0.02, 0.98, 0.98), "text": "Demostrando por qué el único ser al que temía hasta el fin del universo obedecía sus órdenes."},
        ],
    },
    {
        "slot": 73,
        "queue_folder": "073_fc_all_star_superman_abrazo_regan",
        "id": "fc_73_all_star_superman_abrazo_regan",
        "folder": "fc_73_all_star_superman_abrazo_regan",
        "title": "¡La Página Más Emotiva de Superman! El Segundo Que Detuvo Todo Por Una Vida ☀️❤️",
        "character": "All-Star Superman Regan",
        "voice_mode": "referencia",
        "thumb_text": "MÁS FUERTE DE LO QUE CREES",
        "thumb_scene_idx": 4,
        "description": "En All-Star Superman #10, con apenas horas de vida y salvando el planeta entero, Clark Kent detuvo todo para abrazar a una joven sola en una azotea.",
        "hashtags": "#Superman #AllStarSuperman #DCComics #GrantMorrison #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL10[2],  "crop": (0.04, 0.02, 0.96, 0.96), "text": "A punto de morir envenenado por radiación solar, Superman apenas tenía unas horas de vida."},
            {"src": ALL10[3],  "crop": (0.06, 0.48, 0.94, 0.78), "text": "Cada segundo suyo contaba para construir un futuro sin él y detener las máquinas de Luthor."},
            {"src": ALL10[12], "crop": (0.04, 0.04, 0.48, 0.96), "text": "Pero a kilómetros de distancia escuchó el corazón acelerado de una joven parada en una cornisa."},
            {"src": ALL10[12], "crop": (0.50, 0.04, 0.96, 0.30), "text": "Llorando bajo la lluvia, Regan pensaba que nadie en todo el mundo iría por ella."},
            {"src": ALL10[12], "crop": (0.50, 0.54, 0.96, 0.78), "text": "Superman dejó caer toda su urgencia cósmica y aterrizó en silencio detrás de la chica."},
            {"src": ALL10[12], "crop": (0.50, 0.54, 0.96, 0.96), "text": "Tu doctora no se retrasó, Regan. Eres mucho más fuerte de lo que tú misma crees."},
            {"src": ALL10[12], "crop": (0.50, 0.76, 0.96, 0.98), "text": "Con un simple abrazo calmo detuvo la tormenta entera dentro de la mente de aquella joven."},
            {"src": ALL10[21], "crop": (0.04, 0.65, 0.96, 0.96), "text": "Demostrando que el mayor superpoder del Hombre de Acero jamás fue su fuerza, sino su empatía."},
        ],
    },
    {
        "slot": 74,
        "queue_folder": "074_fc_jla_batman_derrota_marciano_wonder",
        "id": "fc_74_jla_batman_derrota_marciano_wonder",
        "folder": "fc_74_jla_batman_derrota_marciano_wonder",
        "title": "¡Los Planes Más Crueles de Batman! Cómo Neutralizó a Wonder Woman y al Marciano 🦇🔥",
        "character": "Batman Contingencia",
        "voice_mode": "zazoom",
        "thumb_text": "NADIE SE SALVÓ",
        "thumb_scene_idx": 4,
        "description": "Los archivos robados de Torre de Babel mostraron la crueldad estratégica de Bruce Wayne: ilusiones infinitas para Diana y nanobots incendiarios para J'onn.",
        "hashtags": "#Batman #WonderWoman #LigaDeLaJusticia #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": JLA43_45[0], "crop": (0.04, 0.14, 0.96, 0.96), "text": "Cuando robaron los archivos de Batman, nadie imaginó lo crueles que eran sus trampas secretas."},
            {"src": JLA43_45[6], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Para derrotar a Wonder Woman, Bruce creó un implante invisible de realidad virtual mortal."},
            {"src": JLA44[9],    "crop": (0.04, 0.04, 0.96, 0.96), "text": "Diana creyó pelear contra un rival idéntico sin rendirse jamás, hasta casi reventar su corazón."},
            {"src": JLA44[11],   "crop": (0.04, 0.04, 0.96, 0.96), "text": "A Flash le inyectó una bala vibratoria que lo hacía convulsionar a la velocidad de la luz."},
            {"src": JLA44[18],   "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero el plan más aterrador lo reservó contra el poderoso Detective Marciano J'onn J'onzz."},
            {"src": JLA44[18],   "crop": (0.35, 0.35, 0.98, 0.98), "text": "Nanobots de magnesio cubrieron su piel convirtiendo hasta su propio sudor en llamas infinitas."},
            {"src": JLA44[21],   "crop": (0.04, 0.04, 0.96, 0.96), "text": "Incluso Superman cayó retorciéndose de dolor bajo kriptonita roja sintética en cuestión de minutos."},
            {"src": JLA43_45[37],"crop": (0.04, 0.04, 0.96, 0.96), "text": "Probando que con preparación suficiente, un simple humano es el enemigo más temible del planeta."},
        ],
    },
    {
        "slot": 75,
        "queue_folder": "075_fc_all_star_lois_lane_24_horas_diosa",
        "id": "fc_75_all_star_lois_lane_24_horas_diosa",
        "folder": "fc_75_all_star_lois_lane_24_horas_diosa",
        "title": "¡El Regalo Más Romántico de Superman! 24 Horas Como Diosa Para Lois Lane ✨❤️",
        "character": "Lois Lane All-Star",
        "voice_mode": "referencia",
        "thumb_text": "24 HORAS COMO DIOSA",
        "thumb_scene_idx": 1,
        "description": "Sabiendo que moría, Clark reveló su identidad y creó un suero kriptoniano para darle a Lois Lane veinticuatro horas exactas con todos sus superpoderes.",
        "hashtags": "#Superman #LoisLane #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL23[0],  "crop": (0.04, 0.16, 0.96, 0.96), "text": "Al saber que iba a morir muy pronto, Superman decidió darle a Lois Lane un regalo imposible."},
            {"src": ALL23[20], "crop": (0.04, 0.04, 0.96, 0.96), "text": "La llevó a la Fortaleza de la Soledad y por fin le confesó que era Clark Kent."},
            {"src": ALL23[22], "crop": (0.04, 0.62, 0.96, 0.98), "text": "Con ayuda de su ADN kriptoniano sintetizó un suero líquido y lo selló dentro de una caja."},
            {"src": ALL23[21], "crop": (0.04, 0.16, 0.96, 0.96), "text": "Al beberlo, Lois despertó con la misma fuerza, vuelo y visión que el Hombre de Acero."},
            {"src": ALL23[25], "crop": (0.04, 0.04, 0.96, 0.45), "text": "Por veinticuatro horas exactas volaron juntos por el cielo azul salvando Metrópolis mano a mano."},
            {"src": ALL23[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Incluso derrotaron monstruos gigantes y detuvieron enemigos que jamás habían imaginado enfrentar unidos."},
            {"src": ALL23[38], "crop": (0.04, 0.46, 0.96, 0.98), "text": "Al caer la noche observaron la Tierra en silencio sabiendo que ese recuerdo duraría eternamente."},
            {"src": ALL23[38], "crop": (0.04, 0.04, 0.96, 0.50), "text": "Demostrando que Superman quiso que la mujer de su vida viera el mundo como él."},
        ],
    },
    {
        "slot": 76,
        "queue_folder": "076_fc_wwh_hulk_aplasta_xmen_juggernaut",
        "id": "fc_76_wwh_hulk_aplasta_xmen_juggernaut",
        "folder": "fc_76_wwh_hulk_aplasta_xmen_juggernaut",
        "title": "¡Ni Todos Los X-Men Ni Juggernaut Pudieron Frenarlo! Hulk Arrasó La Mansión X 🟢💥",
        "character": "Hulk vs X-Men",
        "voice_mode": "zazoom",
        "thumb_text": "APLASTÓ A LOS X-MEN",
        "thumb_scene_idx": 5,
        "description": "Buscando al Profesor Xavier tras su exilio al espacio, World War Hulk invadió la Mansión X y destrozó a Wolverine, Coloso y al imparable Juggernaut.",
        "hashtags": "#Hulk #XMen #Wolverine #Juggernaut #WorldWarHulk #MarvelComics #Reels #Shorts",
        "scenes": [
            {"src": WWHX[0],  "crop": (0.04, 0.14, 0.96, 0.96), "text": "¿Qué pasó cuando World War Hulk fue hasta la Mansión X buscando al Profesor Xavier?"},
            {"src": WWHX[7],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Decenas de jóvenes y veteranos mutantes salieron a cerrarle el paso para proteger a Charles."},
            {"src": WWHX[10], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero sus garras, rayos y poderes psíquicos ni siquiera lograron hacer retroceder al gigante esmeralda."},
            {"src": WWHX[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "En segundos mandó a volar a Wolverine golpeándole el cráneo hasta dejarlo inconsciente en el jardín."},
            {"src": WWHX[15], "crop": (0.04, 0.14, 0.96, 0.96), "text": "Incluso dobló los brazos de acero orgánico de Coloso como si estuvieran hechos de papel."},
            {"src": WWHX[29], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Entonces irrumpió Juggernaut desatando toda la magia destructora e imparable del dios Cyttorak."},
            {"src": WWHX[30], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sus puños colisionaron sacudiendo la tierra entera, pero Hulk usó la fuerza de Juggernaut contra él."},
            {"src": WWHX[31], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Desviando su embestida lo lanzó fuera de la batalla, dejando a toda la Mansión en silencio."},
        ],
    },
    {
        "slot": 77,
        "queue_folder": "077_fc_wwh_hulk_resiste_grito_black_bolt",
        "id": "fc_77_wwh_hulk_resiste_grito_black_bolt",
        "folder": "fc_77_wwh_hulk_resiste_grito_black_bolt",
        "title": "¡Black Bolt Gritó Con Todo Su Poder Contra Hulk... y No Lo Movió Ni Un Centímetro! 🟢🔊",
        "character": "Black Bolt WWH",
        "voice_mode": "referencia",
        "thumb_text": "NO VINE POR PALABRAS",
        "thumb_scene_idx": 5,
        "description": "En la Luna, el rey Inhumano Black Bolt intentó frenar a Hulk desatando un grito sónico capaz de arrasar planetas, pero el gigante verde emergió ileso.",
        "hashtags": "#Hulk #BlackBolt #WorldWarHulk #MarvelComics #Illuminati #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": WWH1[0], "crop": (0.04, 0.14, 0.96, 0.88), "text": "Cuando Hulk regresó del espacio jurado en venganza, su primera víctima fue el rey Black Bolt."},
            {"src": WWH1[2], "crop": (0.04, 0.04, 0.96, 0.52), "text": "Culpable de exiliarlo en un cohete que destruyó a su esposa y su hijo en Sakaar."},
            {"src": WWH1[6], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Black Bolt descendió en los cráteres de la Luna intentando advertir al monstruo furioso."},
            {"src": WWH1[7], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con un simple susurro sónico le arrancó la piel y pulverizó la armadura de gladiador."},
            {"src": WWH1[8], "crop": (0.04, 0.04, 0.96, 0.96), "text": "El estallido partió un trozo enorme de la superficie lunar mandando polvo por todo el vacío."},
            {"src": WWH1[9], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero entre las cenizas emergió Hulk intacto mientras Black Bolt lo miraba helado de pavor:"},
            {"src": WWH1[9], "crop": (0.04, 0.04, 0.96, 0.62), "text": "No vine por un susurro suyo, Blackagar. Vine para escucharte gritar de dolor."},
            {"src": WWH1[29],"crop": (0.04, 0.04, 0.96, 0.96), "text": "Horas después cargó su cuerpo vencido directo hacia Nueva York iniciando la guerra mundial."},
        ],
    },
    {
        "slot": 78,
        "queue_folder": "078_fc_thor_absorbe_bomba_dioses_gorr",
        "id": "fc_78_thor_absorbe_bomba_dioses_gorr",
        "folder": "fc_78_thor_absorbe_bomba_dioses_gorr",
        "title": "¡Tres Thor Unidos Contra la Bomba Que Iba a Extinguir a Todos los Dioses! ⚡🔨",
        "character": "Thor vs Gorr",
        "voice_mode": "zazoom",
        "thumb_text": "DOS MJOLNIRS",
        "thumb_scene_idx": 3,
        "description": "Un joven Thor, el Vengador y el viejo Rey Thor unieron fuerzas contra Gorr el Carnicero de Dioses para absorber la explosión de la Bomba Divina.",
        "hashtags": "#Thor #Gorr #MarvelComics #JasonAaron #Mjolnir #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": TG_END[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Gorr el Carnicero construyó una bomba cósmica diseñada para borrar a todos los dioses del tiempo."},
            {"src": TG_END[5],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Para detenerlo, tres versiones de Thor se unieron en el fin del universo: joven, presente y rey."},
            {"src": TG_END[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Aunque destrozaron su ejército negro, la bomba se activó liberando una destrucción imparable en el cosmos."},
            {"src": TG_END[12], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin otra salida posible, nuestro Thor tomó dos Mjolnirs y voló directo al núcleo explosivo."},
            {"src": TG_END[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Absorbió dentro de su propio cuerpo toda la energía asesina de miles de mundos divinos."},
            {"src": TG_END[16], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con un rugido de trueno celestial pulverizó la oscuridad de la Necroespada desde adentro."},
            {"src": TG_END[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Los millones de dioses olvidados en el cosmos despertaron libres gracias al sacrificio del asgardiano."},
            {"src": TG_END[26], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Confirmando por qué Thor Odinson siempre fue mucho más que un simple guerrero con un martillo."},
        ],
    },
    {
        "slot": 79,
        "queue_folder": "079_fc_injustice_muerte_green_arrow_superman",
        "id": "fc_79_injustice_muerte_green_arrow_superman",
        "folder": "fc_79_injustice_muerte_green_arrow_superman",
        "title": "¡Mató a Green Arrow Frente a Sus Padres! El Instante Más Oscuro de Superman 🏹💔",
        "character": "Green Arrow Injustice",
        "voice_mode": "referencia",
        "thumb_text": "FRENTE A SUS PADRES",
        "thumb_scene_idx": 5,
        "description": "Cuando Oliver Queen se infiltró en la Fortaleza de la Soledad por la súper píldora, una flecha rebotó hiriendo a Jonathan Kent y desató la ira mortal de Superman.",
        "hashtags": "#GreenArrow #Superman #Injustice #Batman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ33_34[0],  "crop": (0.04, 0.14, 0.96, 0.96), "text": "Este fue el momento exacto en que los propios padres de Superman le tuvieron terror."},
            {"src": INJ33_34[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Green Arrow se infiltró en la Fortaleza de la Soledad buscando la píldora para Batman."},
            {"src": INJ33_34[10], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cuando Superman llegó ardiendo en furia roja, Oliver disparó desesperado para poder escapar."},
            {"src": INJ33_34[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero una flecha rebotó por accidente e hirió el hombro de Jonathan Kent en el suelo."},
            {"src": INJ33_34[12], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cegado por la ira al ver sangrar a su padre, Clark atrapó al arquero sin ninguna piedad."},
            {"src": INJ33_34[25], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Comenzó a golpear el rostro de Green Arrow una y otra vez con fuerza sobrehumana."},
            {"src": INJ33_34[26], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Martha y Jonathan gritaban horrorizados suplicándole que parara, mientras mataba a su propio amigo."},
            {"src": INJ33_34[27], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Al mirar las lágrimas de su madre retrocediendo asustada, comprendió que ya no quedaba ningún héroe."},
        ],
    },
    {
        "slot": 80,
        "queue_folder": "080_fc_superior_spiderman_ejecuta_con_pistola",
        "id": "fc_80_superior_spiderman_ejecuta_con_pistola",
        "folder": "fc_80_superior_spiderman_ejecuta_con_pistola",
        "title": "¡El Día Que Spider-Man Ejecutó a Un Villano Con Una Pistola En Público! 🔫🕷️",
        "character": "Superior Spider-Man Massacre",
        "voice_mode": "zazoom",
        "thumb_text": "SPIDER-MAN EJECUTA",
        "thumb_scene_idx": 0,
        "description": "En Superior Spider-Man #5, Otto Octavius dejó de seguir la regla de no matar: desarmó al asesino Massacre y apretó el gatillo frente a Peter Parker.",
        "hashtags": "#SuperiorSpiderMan #SpiderMan #OttoOctavius #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": S41_END[14], "crop": (0.04, 0.16, 0.96, 0.92), "text": "Un villano sin emociones tomó rehenes en Grand Central pensando que Spider-Man jamás mataría."},
            {"src": S41_END[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero bajo esa máscara no estaba Peter Parker, sino la mente calculadora de Otto Octavius."},
            {"src": S41_END[24], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Siguiendo al asesino Massacre por los techos de Nueva York, Otto juró acabar de raíz."},
            {"src": S41_END[29], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Irrumpió entre balas y rehenes desarmando al criminal en cuestión de segundos frente a la policía."},
            {"src": S41_END[30], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con Massacre de rodillas suplicando clemencia por fin sintiendo miedo, Otto recogió el arma."},
            {"src": S41_END[32], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Mientras el espíritu de Peter suplicaba horrorizado en su mente que no cruzara esa línea."},
            {"src": S41_END[33], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Superior Spider-Man apuntó frío entre los ojos del villano y jaló del gatillo sin dudar."},
            {"src": S41_END[35], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Rompiendo para siempre la regla más sagrada de Spider-Man frente a toda la ciudad en shock."},
        ],
    },
]


def produce_project(proj: dict, mode: str = "all"):
    slot = proj["slot"]
    q_folder = proj["queue_folder"]
    q_dir = SCHEDULED_QUEUE / q_folder
    v_out = q_dir / "video.mp4"
    m_out = q_dir / "metadata.json"

    if mode != "audio" and v_out.exists() and m_out.exists() and v_out.stat().st_size > 5_000_000:
        sz_mb = v_out.stat().st_size / (1024 * 1024)
        dur = get_media_duration(v_out)
        if 31.0 <= dur <= 55.0 and sz_mb < 90.0:
            print(f"[SKIP] Slot {slot:02d} ({q_folder}) ya listo ({dur:.2f}s, {sz_mb:.1f} MB)", flush=True)
            return dur, sz_mb, "CACHED"

    curated_dir = CURATED_BASE / proj["folder"]
    curated_dir.mkdir(parents=True, exist_ok=True)
    work_dir = PROJECT_ROOT / "work" / f"filmcraft_lote7_slot_{slot:02d}"
    work_dir.mkdir(parents=True, exist_ok=True)

    voice_mode = proj.get("voice_mode", "referencia").lower()
    prof_id = PROFILE_ZAZOOM if voice_mode == "zazoom" else PROFILE_REFERENCIA
    v_label = "Narrador Cómics ZaZooM" if voice_mode == "zazoom" else "Narrador Referencia Cómic"

    raw_audios = {}
    scenes = proj["scenes"]
    total_words = sum(len(sc["text"].split()) for sc in scenes)
    for idx, sc in enumerate(scenes, start=1):
        src_img = Path(sc["src"])
        if not src_img.exists():
            raise FileNotFoundError(f"Panel faltante en Slot {slot}: {src_img}")
        dst_img = curated_dir / f"scene_{idx}.jpg"
        if not dst_img.exists():
            shutil.copy2(src_img, dst_img)

        out_wav = work_dir / f"raw_scene_{idx:02d}.wav"
        if not out_wav.exists() or out_wav.stat().st_size < 5000:
            print(f"  [Slot {slot:02d} | {v_label}] Escena {idx}/{len(scenes)}: {sc['text'][:48]}...", flush=True)
            synthesize_voicebox_urgent(sc["text"], out_wav, profile_id=prof_id, is_last=(idx == len(scenes)))
        raw_audios[idx] = out_wav

    if mode == "audio":
        return 0.0, 0.0, "AUDIO_OK"

    print(f"\n=======================================================", flush=True)
    print(f"🎬 [LOTE 7 TOP-1 FORMULA SLOT {slot:02d}] {q_folder}", flush=True)
    print(f"   Título: {proj['title']}", flush=True)
    print(f"=======================================================", flush=True)

    raw_durs = [get_media_duration(raw_audios[i]) for i in range(1, len(scenes) + 1)]
    sum_raw = sum(raw_durs)

    # Target ~175 WPM urgent cadence AND strict >33.5s duration (35.0s - 43.0s)
    target_dur = max(33.5, min(43.0, total_words / (175.0 / 60.0)))
    speed = max(0.98, min(1.16, sum_raw / target_dur))
    # Guarantee minimum 32.5s output even if Voicebox spoke briskly
    if (sum_raw / speed) < 32.5:
        speed = max(0.92, sum_raw / 33.5)
    print(f"  [Voicebox] Suma cruda: {sum_raw:.2f}s ({total_words} palabras) | atempo={speed:.3f} | est_dur={sum_raw/speed:.2f}s (~{total_words*60.0/(sum_raw/speed):.0f} WPM)", flush=True)

    cal_dir = work_dir / "calibrated"
    cal_dir.mkdir(parents=True, exist_ok=True)
    voice_results = {}
    scene_items = []

    for idx, sc in enumerate(scenes, start=1):
        cal_w = cal_dir / f"scene_{idx:02d}.wav"
        subprocess.run(
            [
                "ffmpeg",
                "-y",
                "-i",
                str(raw_audios[idx]),
                "-af",
                f"atempo={speed:.3f}",
                "-c:a",
                "pcm_s16le",
                str(cal_w),
            ],
            check=True,
            stdout=subprocess.DEVNULL,
            stderr=subprocess.DEVNULL,
        )
        dur = get_media_duration(cal_w)
        voice_results[idx] = {"audio": str(cal_w), "text": sc["text"]}
        scene_items.append(
            {
                "image": curated_dir / f"scene_{idx}.jpg",
                "duration": dur,
                "crop": sc.get("crop"),
            }
        )

    full_audio_raw = work_dir / "narration_cat.wav"
    full_audio = work_dir / "narration_loud.wav"
    cmd_cat = ["ffmpeg", "-y"]
    f_parts = []
    for i in range(len(scenes)):
        cmd_cat.extend(["-i", voice_results[i + 1]["audio"]])
        f_parts.append(f"[{i}:a]")
    cmd_cat.extend(
        [
            "-filter_complex",
            "".join(f_parts) + f"concat=n={len(scenes)}:v=0:a=1[outa]",
            "-map",
            "[outa]",
            str(full_audio_raw),
        ]
    )
    subprocess.run(cmd_cat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)

    # Loudnorm to -11.5 LUFS matching #2 (398K) / #5 (144K) / #10 (98K) punch
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-i",
            str(full_audio_raw),
            "-af",
            "loudnorm=I=-11.5:TP=-1.0:LRA=7,aresample=48000",
            "-c:a",
            "pcm_s16le",
            str(full_audio),
        ],
        check=True,
        stdout=subprocess.DEVNULL,
        stderr=subprocess.DEVNULL,
    )
    total_audio_dur = get_media_duration(full_audio)
    print(f"  [Audio -11.5 LUFS] Narración final: {total_audio_dur:.2f}s", flush=True)

    word_json = work_dir / "word_timings.json"
    words_data = extract_scene_word_timings(voice_results, str(word_json), language="es", model_name="base", device="cpu")
    words_timing = [{"word": w["text"], "start": w["start"], "end": w["end"]} for w in words_data.get("words", [])]

    q_dir.mkdir(parents=True, exist_ok=True)
    final_dur = assemble_filmcraft_reel(
        scene_items=scene_items,
        words_timing=words_timing,
        narration_audio=full_audio,
        output_mp4=v_out,
        work_dir=work_dir / "fc_work",
        hook_text=None,
        seq_name=f"Lote7_Slot_{slot:02d}",
        bitrate_kbps=5500,
        single_layer=True,
        bitrate_mode="vbr1Pass",
        viral_fullscreen=True,
    )

    thumb_idx = proj.get("thumb_scene_idx", 0) + 1
    thumb_path = q_dir / "thumb.jpg"
    render_minimal_text_thumb(
        image_path=curated_dir / f"scene_{thumb_idx}.jpg",
        text=proj["thumb_text"],
        output_path=thumb_path,
        text_y=240,
        text_color=(255, 235, 0),
        font_size=82,
    )

    sz_mb = v_out.stat().st_size / (1024 * 1024)
    meta = {
        "slot": slot,
        "queue_folder": q_folder,
        "id": proj["id"],
        "title": proj["title"],
        "character": proj["character"],
        "description": proj["description"],
        "hashtags": proj["hashtags"],
        "duration": round(final_dur, 2),
        "size_mb": round(sz_mb, 2),
        "video_file": "video.mp4",
        "thumbnail_file": "thumb.jpg",
        "format": "filmcraft_top1_9x16_60fps",
        "voice_profile": f"Voicebox 0.6B ES ({v_label} ~175 WPM)",
        "voice_mode": voice_mode,
        "editor": "FilmCraft 0.20.1 GPU",
        "produced_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(m_out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"✅ [SLOT {slot:02d} LISTO] {v_out.name} ({final_dur:.2f}s, {sz_mb:.1f} MB)", flush=True)
    return final_dur, sz_mb, "OK"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=71)
    parser.add_argument("--end", type=int, default=80)
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    selected = [p for p in LOTE_07_PROJECTS if args.start <= p["slot"] <= args.end]
    for proj in selected:
        for i, sc in enumerate(proj["scenes"], start=1):
            p = Path(sc["src"])
            if not p.exists():
                raise FileNotFoundError(f"Missing asset for Slot {proj['slot']} scene {i}: {p}")
    print(f"✓ Verificadas las rutas y 8 viñetas recortadas de {len(selected)} videos (Slots {args.start}-{args.end}).", flush=True)

    if args.check_only:
        for p in selected:
            wc = sum(len(s["text"].split()) for s in p["scenes"])
            print(f"  Slot {p['slot']:02d} | {p['voice_mode']:<10} | {len(p['scenes'])} cuts | {wc:3d} words | {p['queue_folder']}")
        return

    mode = "audio" if args.audio_only else "all"
    start_all = time.time()
    SCHEDULED_QUEUE.mkdir(parents=True, exist_ok=True)
    summary = []

    for proj in selected:
        try:
            dur, sz, st = produce_project(proj, mode=mode)
            summary.append((proj["slot"], proj["queue_folder"], dur, sz, st))
        except Exception as e:
            print(f"❌ ERROR en Slot {proj['slot']}: {e}", flush=True)
            summary.append((proj["slot"], proj["queue_folder"], 0.0, 0.0, f"ERROR: {e}"))

    elapsed_min = (time.time() - start_all) / 60.0
    print("\n" + "=" * 78, flush=True)
    print(f"RESUMEN LOTE 7 ({mode.upper()} | Slots {args.start}-{args.end} | {elapsed_min:.1f} min)", flush=True)
    print("=" * 78, flush=True)
    for slot, qf, dur, sz, st in summary:
        print(f"Slot {slot:02d} | {dur:6.2f}s | {sz:6.1f} MB | {st:<10} | {qf}", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    main()
