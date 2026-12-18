"""
Lote 6 Rápido & Viral (FilmCraft 60FPS Single-Layer + Voicebox 0.6B ES) — 10 Videos (>35s)
==========================================================================================
Slots 61 al 70: Historias de altísimo potencial viral (>30s, ~37s-41s) con:
- Pipeline FilmCraft GPU 1080x1920 @ 60fps optimizado (1 capa pre-compuesta + vbr1Pass -> ~2.3 min/video)
- Sincronización matemática exacta cuadro a cuadro entre cortes, SFX y karaoke Whisper (Blanco + Rosa Pastel)
- Alternancia Voicebox CUDA 0.6B (referencia en impares, zazoom en pares)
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

from src.filmcraft_engine import assemble_filmcraft_reel, get_media_duration
from src.transcribe import extract_scene_word_timings
from scripts.produce_lote_common import (
    PROFILE_REFERENCIA,
    PROFILE_ZAZOOM,
    render_minimal_text_thumb,
)
from scripts.produce_filmcraft_lote_01 import synthesize_voicebox_es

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


# Resolved verified panel pools
UXF = _imgs(SRC / "uncanny_xforce")
P247 = CURATED_BASE / "247_uncanny_xforce_deadpool_alimenta_archangel"

_INJ_DIRS = sorted([d for d in (SRC5 / "048_injustice_y1").iterdir() if d.is_dir()])
INJ26 = _imgs(_INJ_DIRS[25])
INJ34 = _imgs(_INJ_DIRS[2]) + _imgs(_INJ_DIRS[3])

TR1 = _imgs(sorted([d for d in (SRC5 / "047_thanos_rising").iterdir() if d.is_dir()])[0])
WWH5 = _imgs(SRC5 / "054_wwh" / "44 - World War Hulk - #05")

_JLA_DIRS = sorted([d for d in (SRC5 / "051_tower_babel").iterdir() if d.is_dir()])
JLA44 = _imgs(_JLA_DIRS[1])

TD = _imgs(SRC5 / "057_thor_devourer")

_FR_DIRS = sorted([d for d in (SRC5 / "053_flash_rebirth").iterdir() if d.is_dir() and "The Flash - Rebirth" in d.name])
FR23 = _imgs(_FR_DIRS[1]) + _imgs(_FR_DIRS[2])

P244 = CURATED_BASE / "244_annihilation_super_skrull_sacrificio"
P243 = CURATED_BASE / "243_annihilation_ronan_ejecuta_house_fiyero"
KF2 = _imgs(SRC5 / "055_knightfall_v2")


LOTE_06_PROJECTS = [
    {
        "slot": 61,
        "queue_folder": "061_fc_deadpool_corta_carne_archangel",
        "id": "fc_61_deadpool_corta_carne_archangel",
        "folder": "fc_61_deadpool_corta_carne_archangel",
        "title": "¡El Acto Más Brutal de Deadpool! Cortó Su Propia Carne Para Salvar a Un Compañero 🩸⚔️",
        "character": "Deadpool X-Force",
        "voice_mode": "referencia",
        "hook_card": "DEADPOOL CORTÓ SU PROPIA CARNE PARA SALVARLO",
        "thumb_text": "CARNE PARA SALVARLO",
        "thumb_scene_idx": 2,
        "description": "En Uncanny X-Force, Wade Wilson ocultó su lado más humano: cortó trozos de su propio brazo para mantener con vida a un Archangel moribundo.",
        "hashtags": "#Deadpool #UncannyXForce #Archangel #MarvelComics #XMen #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": UXF[3], "text": "La gente cree que Deadpool es solo un mercenario burlón incapaz de sentir compasión real por su propio equipo."},
            {"src": P247 / "scene_2.jpg", "text": "Pero cuando Warren Worthington quedó atrapado sin comida ni fuerzas bajo los escombros de un mundo hostil, su cuerpo comenzó a apagarse."},
            {"src": P247 / "scene_3.jpg", "text": "Sin dudar un segundo y en completo silencio, Wade sacó su katana y se cortó trozos de su propio brazo regenerativo."},
            {"src": P247 / "scene_4.jpg", "text": "Alimentó a Archangel con su propia carne hasta salvarle la vida, soportando el dolor brutal sin pedir nada a cambio."},
            {"src": UXF[24], "text": "Porque detrás de cada chiste absurdo, Deadpool esconde el corazón más leal de toda la historia de Marvel."},
        ],
    },
    {
        "slot": 62,
        "queue_folder": "062_fc_injustice_ajedrez_superman_flash",
        "id": "fc_62_injustice_ajedrez_superman_flash",
        "folder": "fc_62_injustice_ajedrez_superman_flash",
        "title": "¡El Debate de Ajedrez Que Demostró Por Qué Flash Es Más Peligroso Que Superman! ♟️⚡",
        "character": "Flash Injustice",
        "voice_mode": "zazoom",
        "hook_card": "EL AJEDREZ DONDE FLASH HUMILLÓ A SUPERMAN",
        "thumb_text": "JAQUE A SUPERMAN",
        "thumb_scene_idx": 3,
        "description": "En Injustice, Barry Allen y Clark Kent jugaron cientos de partidas de ajedrez a supervelocidad revelando la oscura caída de Superman.",
        "hashtags": "#Flash #Superman #Injustice #DCComics #LigaDeLaJusticia #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ26[0], "text": "Justo cuando Superman empezaba a imponer su dictadura sobre la Tierra, Flash decidió enfrentarlo sin lanzar un solo golpe."},
            {"src": INJ26[4], "text": "Atrapado entre la culpa por Metrópolis y su sed de control absoluto, Clark buscaba cualquier excusa para desarmar al mundo entero."},
            {"src": INJ26[5], "text": "Barry lo sentó frente a un tablero de ajedrez en la Atalaya y comenzó a mover piezas a supervelocidad."},
            {"src": INJ26[6], "text": "En segundos destruyó cada argumento tiránico de Clark, demostrando que prohibir todo por miedo convierte al héroe en dictador."},
            {"src": INJ26[7], "text": "Jaque mate tras jaque mate, Flash le probó a Superman que hasta su velocidad moral superaba su fuerza bruta."},
        ],
    },
    {
        "slot": 63,
        "queue_folder": "063_fc_thanos_rising_madre_sui_san",
        "id": "fc_63_thanos_rising_madre_sui_san",
        "folder": "fc_63_thanos_rising_madre_sui_san",
        "title": "¡El Instante En Que la Madre de Thanos Sacó Un Cuchillo Al Verlo Nacer! 🔪👾",
        "character": "Thanos Origen",
        "voice_mode": "referencia",
        "hook_card": "LA MADRE DE THANOS INTENTÓ MATARLO AL NACER",
        "thumb_text": "SU MADRE LO TEMIÓ",
        "thumb_scene_idx": 3,
        "description": "El traumático nacimiento de Thanos en Titán: su madre Sui-San vio la muerte en los ojos del bebé púrpura e intentó apuñalarlo.",
        "hashtags": "#Thanos #ThanosRising #MarvelComics #Titan #Vengadores #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": TR1[4], "text": "Antes de conquistar galaxias enteras y borrar la mitad del universo, Thanos fue rechazado desde su primer respiro de vida."},
            {"src": TR1[6], "text": "En la utopía dorada de Titán, donde todos los Eternos nacían perfectos y hermosos, su madre Sui San dio a luz."},
            {"src": TR1[7], "text": "Al mirar los ojos oscuros del bebé deforme y púrpura, la locura la invadió al sentir una maldad infinita frente a ella."},
            {"src": TR1[8], "text": "Tomó un bisturí metálico gritando que debían destruirlo, intentando apuñalar a su propio hijo recién nacido ante los médicos."},
            {"src": TR1[10], "text": "Sobrevivió encerrado en la soledad, demostrando que el mayor monstruo del cosmos nació del rechazo de su propia madre."},
        ],
    },
    {
        "slot": 64,
        "queue_folder": "064_fc_wwh_sentry_empata_world_war_hulk",
        "id": "fc_64_wwh_sentry_empata_world_war_hulk",
        "folder": "fc_64_wwh_sentry_empata_world_war_hulk",
        "title": "¡El Poder de Un Millón de Soles! El Único Héroe Que Empató Con World War Hulk ☀️🟢",
        "character": "Sentry vs Hulk",
        "voice_mode": "zazoom",
        "hook_card": "¡EL ÚNICO HÉROE QUE EMPATÓ CON WORLD WAR HULK!",
        "thumb_text": "UN MILLÓN DE SOLES",
        "thumb_scene_idx": 3,
        "description": "Cuando nadie en la Tierra podía frenar al Hulk de Sakaar, Sentry descendió del cielo desatando su poder solar al límite.",
        "hashtags": "#Hulk #Sentry #WorldWarHulk #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": WWH5[0], "text": "Después de humillar a los Vengadores, a los X-Men y a Doctor Strange, nadie en la Tierra lograba detener a Hulk."},
            {"src": WWH5[7], "text": "Fue entonces cuando Sentry rompió su miedo y descendió desde los cielos de Manhattan como una estrella ardiente."},
            {"src": WWH5[14], "text": "Por primera vez en su vida, Robert Reynolds desató el poder absoluto de un millón de soles en explosión."},
            {"src": WWH5[24], "text": "Sus puños chocaron tan brutalmente que iluminaron la costa entera, igualando golpe tras golpe la ira infinita de Sakaar."},
            {"src": WWH5[25], "text": "Al disiparse el humo, ambos cayeron convertidos en humanos exhaustos en el único empate legendario de World War Hulk."},
        ],
    },
    {
        "slot": 65,
        "queue_folder": "065_fc_jla_torre_babel_planes_batman",
        "id": "fc_65_jla_torre_babel_planes_batman",
        "folder": "fc_65_jla_torre_babel_planes_batman",
        "title": "¡Los Planes Secretos de Batman Para Derrotar a Toda la Liga de la Justicia! 🦇⚡",
        "character": "Batman Torre Babel",
        "voice_mode": "referencia",
        "hook_card": "ASÍ CAZÓ BATMAN A TODA LA LIGA DE LA JUSTICIA",
        "thumb_text": "TRAICIÓN EN LA LIGA",
        "thumb_scene_idx": 0,
        "description": "En Torre de Babel, Ra's al Ghul robó los archivos secretos que Bruce Wayne diseñó para neutralizar a Flash, Linterna Verde y Superman.",
        "hashtags": "#Batman #LigaDeLaJusticia #Superman #Flash #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": JLA44[0], "text": "La Liga de la Justicia creía ser invencible, hasta descubrir que su mayor amenaza dormía dentro de la Baticueva."},
            {"src": JLA44[11], "text": "Usando una bala vibratoria robada a Batman, dejaron a Flash sufriendo convulsiones a la velocidad de la luz."},
            {"src": JLA44[13], "text": "Luego dejaron ciego a Linterna Verde en segundos explotando un bloqueo hipnótico directo contra su propio anillo esmeralda."},
            {"src": JLA44[21], "text": "Y con kriptonita roja sintética volvieron transparente la piel de Superman, desbordando su energía solar hasta casi matarlo."},
            {"src": JLA44[15], "text": "Al final, Bruce Wayne jamás negó la verdad: cada trampa letal fue diseñada por él por si algún día perdían el control."},
        ],
    },
    {
        "slot": 66,
        "queue_folder": "066_fc_thor_invierno_negro_muerte",
        "id": "fc_66_thor_invierno_negro_muerte",
        "folder": "fc_66_thor_invierno_negro_muerte",
        "title": "¡El Invierno Negro! La Entidad Que Devoró Un Multiverso y Aterró a Thor ❄️⚡",
        "character": "Thor Invierno Negro",
        "voice_mode": "zazoom",
        "hook_card": "LA ENTIDAD QUE LE MOSTRÓ A THOR SU PROPIA MUERTE",
        "thumb_text": "EL INVIERNO NEGRO",
        "thumb_scene_idx": 0,
        "description": "La plaga cósmica que destruyó la realidad anterior de Galactus regresó en Thor #5 revelándole al Dios del Trueno su terrible destino.",
        "hashtags": "#Thor #BlackWinter #Galactus #MarvelComics #DonnyCates #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": TD[94], "text": "Existe una oscuridad mucho más antigua que Galactus capaz de devorar realidades enteras con un solo suspiro helado."},
            {"src": TD[101], "text": "Conocida como el Invierno Negro, esta plaga exterminó el universo anterior y regresó hambrienta buscando destruir el cosmos actual."},
            {"src": TD[102], "text": "Aunque Thor combinó todo el poder de Asgard junto al poder cósmico, ni el Mjolnir lograba herir esa tormenta infinita."},
            {"src": TD[107], "text": "Dentro de las tinieblas vio mundos vecinos arder en silencio, descubriendo que ni siquiera los dioses escapan al fin."},
            {"src": TD[112], "text": "Y antes de desvanecerse, el Invierno Negro tomó la forma oscura de Thor para mostrarle exactamente cómo morirá."},
        ],
    },
    {
        "slot": 67,
        "queue_folder": "067_fc_flash_rebirth_corredor_negro",
        "id": "fc_67_flash_rebirth_corredor_negro",
        "folder": "fc_67_flash_rebirth_corredor_negro",
        "title": "¡La Maldición del Corredor Negro! Cuando Barry Allen Llevaba la Muerte ⚡💀",
        "character": "Barry Allen Black Flash",
        "voice_mode": "referencia",
        "hook_card": "CUANDO CADA PASO DE FLASH MATABA VELOCISTAS",
        "thumb_text": "FLASH ERA LA MUERTE",
        "thumb_scene_idx": 3,
        "description": "Al escapar de la Fuerza de la Velocidad en Flash: Rebirth, Barry Allen fue maldecido para convertirse en el nuevo Black Flash.",
        "hashtags": "#Flash #BarryAllen #FlashRebirth #DCComics #Velocistas #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": FR23[0], "text": "Cuando Barry Allen por fin regresó de entre los muertos, trajo consigo una maldición aterradora oculta en sus relámpagos."},
            {"src": FR23[18], "text": "Apenas tocó el hombro de otro velocista durante una persecución, Savitar quedó reducido instantáneamente a un cadáver en cenizas."},
            {"src": FR23[22], "text": "Horrorizado y sintiendo la energía oscura quemarle las venas, Barry comprendió que su simple presencia drenaba la vida."},
            {"src": FR23[23], "text": "Su traje rojo se volvió negro absoluto y su símbolo ardió en llamas: se había transformado en el Corredor Negro."},
            {"src": FR23[26], "text": "Para salvar a la familia Flash, corrió directo hacia la Fuerza de la Velocidad convirtiéndose en la muerte misma."},
        ],
    },
    {
        "slot": 68,
        "queue_folder": "068_fc_annihilation_super_skrull_sacrificio",
        "id": "fc_68_annihilation_super_skrull_sacrificio",
        "folder": "fc_68_annihilation_super_skrull_sacrificio",
        "title": "¡El Sacrificio del Villano! Super-Skrull Cruzó el Infierno Por Su Hijo 🔥🌌",
        "character": "Super Skrull Klrt",
        "voice_mode": "zazoom",
        "hook_card": "INVADIÓ LA ZONA NEGATIVA POR SU PROPIO HIJO",
        "thumb_text": "PADRE CONTRA EL COSMOS",
        "thumb_scene_idx": 2,
        "description": "Durante Annihilation, el temible Super-Skrull Kl'rt marchó solo hacia la Zona Negativa enfrentando ejércitos imposibles por amor a su hijo.",
        "hashtags": "#SuperSkrull #Annihilation #MarvelComics #CosmicMarvel #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": P244 / "scene_1.jpg", "text": "Durante décadas el imperio lo llamó un monstruo sin alma, pero Kl'rt demostró hasta dónde llega un padre desesperado."},
            {"src": P244 / "scene_2.jpg", "text": "Cuando la brutal Ola de Aniquilación amenazó el planeta donde vivía su hijo, el Super-Skrull marchó al abismo."},
            {"src": P244 / "scene_3.jpg", "text": "Enfrentó horrores alienígenas imposibles dentro de la Zona Negativa usando las llamas y poderes de los Cuatro Fantásticos."},
            {"src": P244 / "scene_4.jpg", "text": "Traicionado y acorralado frente al arma destructora de planetas de Annihilus, decidió no retroceder ni un milímetro."},
            {"src": P244 / "scene_3.jpg", "text": "Detonó su propia vida con todo el poder cósmico en una explosión heroica para salvar al hijo que amaba."},
        ],
    },
    {
        "slot": 69,
        "queue_folder": "069_fc_injustice_joker_trampa_metropolis",
        "id": "fc_69_injustice_joker_trampa_metropolis",
        "folder": "fc_69_injustice_joker_trampa_metropolis",
        "title": "¡La Trampa Más Cruel del Joker Que Destruyó Metrópolis y a Superman! 🃏💥",
        "character": "Joker Injustice",
        "voice_mode": "referencia",
        "hook_card": "LA PEOR TRAMPA DEL JOKER CONTRA SUPERMAN",
        "thumb_text": "EL FIN DE METRÓPOLIS",
        "thumb_scene_idx": 2,
        "description": "Cansado de perder contra Batman, el Joker drogó a Superman con toxina del miedo y conectó una bomba nuclear al corazón de Lois Lane.",
        "hashtags": "#Joker #Superman #Injustice #Batman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ34[2], "text": "Cansado de perder siempre en Gotham contra Batman, el Joker decidió quebrar al hombre más bueno del planeta."},
            {"src": INJ34[18], "text": "Conectó una bomba nuclear al corazón de Lois Lane y drogó a Superman haciéndole creer que peleaba contra Doomsday."},
            {"src": INJ34[21], "text": "Cuando el Hombre de Acero voló hasta el espacio para matarlo, el latido detenido detonó Metrópolis en cenizas."},
            {"src": INJ34[25], "text": "Abrazando el cuerpo sin vida de su esposa y su hijo no nacido, el último vestigio de Clark murió ahí."},
            {"src": INJ34[28], "text": "Y mientras Batman interrogaba al payaso burlón en la celda, nada en la Tierra frenaría lo que venía después."},
        ],
    },
    {
        "slot": 70,
        "queue_folder": "070_fc_knightfall_bane_quiebra_gotham",
        "id": "fc_70_knightfall_bane_quiebra_gotham",
        "folder": "070_fc_knightfall_bane_quiebra_gotham",
        "title": "¡El Día Que Bane Quebró a Batman y Tomó el Control Total de Gotham! 🦇💥",
        "character": "Bane Knightfall",
        "voice_mode": "zazoom",
        "hook_card": "EL PLAN QUE DESTRUYÓ A BATMAN PARA SIEMPRE",
        "thumb_text": "ESPALDA QUEBRADA",
        "thumb_scene_idx": 2,
        "description": "En Batman: Knightfall, Bane liberó a todos los criminales de Arkham para agotar a Bruce Wayne antes de partirle la espalda en la Baticueva.",
        "hashtags": "#Batman #Bane #Knightfall #DCComics #Gotham #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": KF2[0], "text": "Muchos villanos intentaron matar a Batman a golpes, pero Bane fue el único que planeó destruir su mente primero."},
            {"src": KF2[6], "text": "Estudió cada movimiento de Bruce Wayne y liberó a todos los criminales de Arkham obligándolo a luchar sin descanso."},
            {"src": KF2[7], "text": "Tras semanas sin dormir ni sanar sus heridas, esperó oculto en las sombras de la propia Mansión Wayne."},
            {"src": KF2[19], "text": "Cuando Bruce cayó exhausto al suelo de la Baticueva, Bane lo alzó sobre su cabeza y partió su columna en dos."},
            {"src": KF2[26], "text": "Así cayó el Caballero Oscuro original, obligando a un nuevo Batman despiadado a heredar la capa en Gotham."},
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
        if 31.0 <= dur <= 59.0 and sz_mb < 90.0:
            print(f"[SKIP] Slot {slot:02d} ({q_folder}) ya listo ({dur:.2f}s, {sz_mb:.1f} MB)", flush=True)
            return dur, sz_mb, "CACHED"

    curated_dir = CURATED_BASE / proj["folder"]
    curated_dir.mkdir(parents=True, exist_ok=True)
    work_dir = PROJECT_ROOT / "work" / f"filmcraft_lote6_slot_{slot:02d}"
    work_dir.mkdir(parents=True, exist_ok=True)

    voice_mode = proj.get("voice_mode", "referencia").lower()
    prof_id = PROFILE_ZAZOOM if voice_mode == "zazoom" else PROFILE_REFERENCIA
    v_label = "Narrador Cómics ZaZooM" if voice_mode == "zazoom" else "Narrador Referencia Cómic"

    raw_audios = {}
    scenes = proj["scenes"]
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
            synthesize_voicebox_es(sc["text"], out_wav, profile_id=prof_id)
        raw_audios[idx] = out_wav

    if mode == "audio":
        return 0.0, 0.0, "AUDIO_OK"

    print(f"\n=======================================================", flush=True)
    print(f"🎬 [LOTE 6 VIRAL SLOT {slot:02d}] {q_folder}", flush=True)
    print(f"   Título: {proj['title']}", flush=True)
    print(f"=======================================================", flush=True)

    raw_durs = [get_media_duration(raw_audios[i]) for i in range(1, len(scenes) + 1)]
    sum_raw = sum(raw_durs)
    # Target 38.5s (>30s and inside 38s-58.5s sweet spot)
    speed = max(0.92, min(1.08, sum_raw / 38.5))
    # Guarantee strict >32.0s output even if raw narration is brisk
    if sum_raw / speed < 33.0:
        speed = max(0.88, sum_raw / 35.0)
    print(f"  [Voicebox] Suma cruda: {sum_raw:.2f}s | Factor atempo: {speed:.3f}", flush=True)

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
        scene_items.append({"image": curated_dir / f"scene_{idx}.jpg", "duration": dur})

    full_audio = work_dir / "narration_full.wav"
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
            str(full_audio),
        ]
    )
    subprocess.run(cmd_cat, check=True, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    total_audio_dur = get_media_duration(full_audio)
    print(f"  [Audio] Narración concatenada: {total_audio_dur:.2f}s", flush=True)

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
        hook_text=proj["hook_card"],
        hook_duration=5.5,
        seq_name=f"Lote6_Slot_{slot:02d}",
        bitrate_kbps=5500,
        single_layer=True,
        bitrate_mode="vbr1Pass",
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
        "format": "filmcraft_fast_1layer_60fps",
        "voice_profile": f"Voicebox 0.6B ES ({v_label})",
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
    parser.add_argument("--start", type=int, default=61)
    parser.add_argument("--end", type=int, default=70)
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    selected = [p for p in LOTE_06_PROJECTS if args.start <= p["slot"] <= args.end]
    for proj in selected:
        for i, sc in enumerate(proj["scenes"], start=1):
            p = Path(sc["src"])
            if not p.exists():
                raise FileNotFoundError(f"Missing asset for Slot {proj['slot']} scene {i}: {p}")
    print(f"✓ Verificadas las rutas y guiones de {len(selected)} videos (Slots {args.start}-{args.end}).", flush=True)

    if args.check_only:
        for p in selected:
            wc = sum(len(s["text"].split()) for s in p["scenes"])
            hc = len(p["hook_card"])
            print(f"  Slot {p['slot']:02d} | {p['voice_mode']:<10} | {wc:3d} words | hook={hc:2d}c | {p['queue_folder']}")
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
    print(f"RESUMEN LOTE 6 ({mode.upper()} | Slots {args.start}-{args.end} | {elapsed_min:.1f} min)", flush=True)
    print("=" * 78, flush=True)
    for slot, qf, dur, sz, st in summary:
        print(f"Slot {slot:02d} | {dur:6.2f}s | {sz:6.1f} MB | {st:<10} | {qf}", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    main()
