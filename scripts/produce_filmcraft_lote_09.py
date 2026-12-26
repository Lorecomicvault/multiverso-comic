"""
Lote 9 Viral Mastery (100% Voz Referencia 5.9K Avg + Top-1 9:16 60FPS) — Slots 91 al 100
=========================================================================================
Optimización basada en métricas reales de Lote 8 (35,596 views totales):
- Voz 'referencia' en TODOS los 10 videos (promedió 5,907 views/video vs 1,213 de 'zazoom' — 4.87x).
- 100% Full-Bleed 9:16 sin bordes borrosos ni códigos de barras (crop exacto por viñeta focal).
- 8 cortes visuales sincronizados (~4.6s por plano) acoplados frase a frase al guion.
- Subtítulos Impact Itálica centrados (y=1000), 1-2 palabras por golpe, Blanco + Amarillo (#FFFF00).
- Voz rápida ~175 WPM (sin silencios muertos ni cola vacía) + loudness -11.5 LUFS.
- Exportación FilmCraft GPU 1080x1920 @ 60fps en ~2 min/video (single_layer + vbr1Pass).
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
    render_minimal_text_thumb,
)
from scripts.produce_filmcraft_lote_07 import synthesize_voicebox_urgent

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


_ALL = sorted([d for d in (SRC5 / "060_all_star").iterdir() if d.is_dir()])
_INJ = sorted([d for d in (SRC5 / "048_injustice_y1").iterdir() if d.is_dir()])

HB_IM = _imgs(SRC5 / "054_wwh" / "17 - Iron Man #019")[:16] + _imgs(SRC5 / "054_wwh" / "28 - Iron Man #20")[:14]
ALL04 = _imgs(_ALL[3])
ALL03 = _imgs(_ALL[2])
PWJ12 = _imgs(SRC5 / "054_wwh" / "43 - Punisher War Journal #12")
INJ31_32 = _imgs(_INJ[30])[:15] + _imgs(_INJ[31])[:15]
ALL09 = _imgs(_ALL[8])
_SW_DIR = SRC / "secret_wars_2015" / "pages"
SW9_5 = _imgs(_SW_DIR / "issue_09")[:24] + _imgs(_SW_DIR / "issue_05")[:10]
GC01 = _imgs(SRC5 / "054_wwh" / "27 - Gamma Corps #01")
INJ12_20 = _imgs(_INJ[11])[:15] + _imgs(_INJ[19])[:15]
IH107_108 = _imgs(SRC5 / "054_wwh" / "22 - The Incredible Hulk #107")[:16] + _imgs(SRC5 / "054_wwh" / "26 - The Incredible Hulk #108")[:14]


LOTE_09_PROJECTS = [
    {
        "slot": 91,
        "queue_folder": "091_fc_wwh_hulk_destroza_hulkbuster",
        "id": "fc_91_wwh_hulk_destroza_hulkbuster",
        "folder": "fc_91_wwh_hulk_destroza_hulkbuster",
        "title": "¡El Día Que World War Hulk Despedazó la Armadura Hulkbuster de Iron Man! 🟢🤖",
        "character": "Hulk vs Hulkbuster",
        "voice_mode": "referencia",
        "thumb_text": "HULKBUSTER DESTRUIDA",
        "thumb_scene_idx": 0,
        "description": "Tony Stark construyó la armadura Hulkbuster más avanzada de Marvel para frenar a World War Hulk... y no duró ni un minuto en pie.",
        "hashtags": "#Hulk #IronMan #Hulkbuster #WorldWarHulk #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": HB_IM[0],  "crop": (0.04, 0.14, 0.96, 0.92), "text": "Tony Stark juró que jamás volvería a perder contra Hulk y construyó un coloso de titanio."},
            {"src": HB_IM[2],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con nanobots diseñados para anular la energía gamma, Iron Man se sintió totalmente invencible."},
            {"src": HB_IM[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero el Hulk que bajó de Sakaar era más listo, más fuerte y venía ardiendo de venganza."},
            {"src": HB_IM[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "De un solo golpe arrancó las defensas del traje lanzando a Tony contra los rascacielos."},
            {"src": HB_IM[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Los sistemas de la Hulkbuster colapsaron en segundos mientras el gigante seguía intacto."},
            {"src": HB_IM[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin poder activar sus armas de emergencia, la armadura entera quedó hecha chatarra humeante."},
            {"src": HB_IM[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hulk dejó a Tony humillado entre los restos de la Torre Stark ante millones de testigos."},
            {"src": HB_IM[29], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Demostrando que ninguna tecnología humana frena la furia de un padre destrozado."},
        ],
    },
    {
        "slot": 92,
        "queue_folder": "092_fc_all_star_jimmy_olsen_doomsday",
        "id": "fc_92_all_star_jimmy_olsen_doomsday",
        "folder": "fc_92_all_star_jimmy_olsen_doomsday",
        "title": "¡El Día Que Jimmy Olsen Se Convirtió En Doomsday y Enfrentó a Superman! ☀️💀",
        "character": "Jimmy Olsen Doomsday",
        "voice_mode": "referencia",
        "thumb_text": "JIMMY ERA DOOMSDAY",
        "thumb_scene_idx": 4,
        "description": "En All-Star Superman #4, un rayo de kryptonita negra enloqueció a Superman, y el mejor amigo de Clark — Jimmy Olsen — se inyectó el ADN de Doomsday para detenerlo.",
        "hashtags": "#Superman #JimmyOlsen #Doomsday #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL04[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "¿Sabías que el fotógrafo Jimmy Olsen se transformó en Doomsday para salvar a Superman?"},
            {"src": ALL04[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "En All Star Superman, un rayo de kryptonita negra volvió cruel y despiadado al Hombre de Acero."},
            {"src": ALL04[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sabiendo que nadie en la Tierra podía frenar a un Clark fuera de control, Jimmy tomó valor."},
            {"src": ALL04[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Entró al laboratorio prohibido y se inyectó un suero prohibido con ADN del monstruo Doomsday."},
            {"src": ALL04[16], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Su cuerpo mutó en roca y púas mientras chocaba brutalmente contra su propio mejor amigo."},
            {"src": ALL04[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Aunque apenas lograba contener su propia mente, Jimmy golpeó hasta despertar la conciencia de Clark."},
            {"src": ALL04[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con una sola dosis de kryptonita verde regresaron al héroe antes de destruir Metrópolis."},
            {"src": ALL04[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Probando que hasta un simple humano puede detener a un dios cuando pelea por amor."},
        ],
    },
    {
        "slot": 93,
        "queue_folder": "093_fc_all_star_superman_samson_atlas",
        "id": "fc_93_all_star_superman_samson_atlas",
        "folder": "fc_93_all_star_superman_samson_atlas",
        "title": "¡Dos Titanes Retaron a Superman Por Lois Lane... y Él Los Humilló En Un Segundo! ☀️💪",
        "character": "Superman vs Samson Atlas",
        "voice_mode": "referencia",
        "thumb_text": "UN SOLO BRAZO",
        "thumb_scene_idx": 6,
        "description": "En All-Star Superman #3, Sansón y Atlas quisieron conquistar a Superwoman Lois Lane humillando a Superman en pruebas de fuerza imposibles.",
        "hashtags": "#Superman #LoisLane #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL03[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "Mientras Lois Lane disfrutaba sus veinticuatro horas con superpoderes, aparecieron dos titanes."},
            {"src": ALL03[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sansón y el mítico Atlas quisieron conquistarla retando a Superman frente a todo Metrópolis."},
            {"src": ALL03[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Se burlaron del Hombre de Acero diciendo que sus músculos divinos superaban al kriptoniano."},
            {"src": ALL03[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin perder la calma ni levantar la voz, Clark aceptó competir en una prueba de fuerza."},
            {"src": ALL03[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Mientras Sansón se agotaba ante un dios egipcio gigante, Superman lo venció con ingenio puro."},
            {"src": ALL03[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Luego llegó el turno de Atlas, quien retó al héroe a un pulso frente al océano."},
            {"src": ALL03[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "En menos de un segundo Superman los venció a los dos a la vez sin sudar una gota."},
            {"src": ALL03[20], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cerrando la noche abrazando a Lois en la Luna como el único verdadero campeón del cielo."},
        ],
    },
    {
        "slot": 94,
        "queue_folder": "094_fc_wwh_punisher_vs_guerra_hulk",
        "id": "fc_94_wwh_punisher_vs_guerra_hulk",
        "folder": "fc_94_wwh_punisher_vs_guerra_hulk",
        "title": "¡El Día Que Punisher Salió a Proteger Nueva York Del Ejército de World War Hulk! 💀🔫",
        "character": "Punisher WWH",
        "voice_mode": "referencia",
        "thumb_text": "SOLO CONTRA MONSTRUOS",
        "thumb_scene_idx": 0,
        "description": "En Punisher War Journal #12, mientras los héroes caían ante World War Hulk, Frank Castle tomó armas alienígenas y motosierras para proteger a una familia.",
        "hashtags": "#Punisher #Hulk #WorldWarHulk #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": PWJ12[0],  "crop": (0.04, 0.12, 0.96, 0.92), "text": "Cuando World War Hulk puso de rodillas a Nueva York, solo un humano se negó a huir."},
            {"src": PWJ12[2],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Frank Castle vio cómo los invasores alienígenas de Sakaar rodeaban a civiles indefensos."},
            {"src": PWJ12[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin superpoderes ni armadura mágica, sacó su arsenal más brutal y cargó contra las bestias."},
            {"src": PWJ12[7],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Empuñando una motosierra encendida partió en dos a las criaturas que acechaban a una niña."},
            {"src": PWJ12[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Luego desató rifles de energía láser rescatando a los sobrevivientes entre la lluvia de fuego."},
            {"src": PWJ12[16], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Aunque cada monstruo podía aplastarlo como papel, Punisher jamás dio ni un paso atrás."},
            {"src": PWJ12[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Demostrando que cuando los Vengadores caen, la voluntad de un solo soldado mantiene viva la fe."},
            {"src": PWJ12[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Porque en el mundo de Punisher, hasta un ejército espacial aprende a temer a la calavera."},
        ],
    },
    {
        "slot": 95,
        "queue_folder": "095_fc_injustice_captain_atom_explota_superman",
        "id": "fc_95_injustice_captain_atom_explota_superman",
        "folder": "fc_95_injustice_captain_atom_explota_superman",
        "title": "¡El Héroe Que Casi Mata a Superman De Una Explosión Nuclear En El Espacio! 💥☀️",
        "character": "Captain Atom Injustice",
        "voice_mode": "referencia",
        "thumb_text": "UNA BOMBA VIVIENTE",
        "thumb_scene_idx": 5,
        "description": "En Injustice #31-#32, el gobierno envió a Captain Atom a detener a Superman. Cuando Wonder Woman perforó su traje, su cuerpo detonó como una supernova.",
        "hashtags": "#Superman #CaptainAtom #WonderWoman #Injustice #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ31_32[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "El gobierno descubrió un arma secreta capaz de matar a Superman sin usar kriptonita."},
            {"src": INJ31_32[14], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Enviaron al héroe nuclear Captain Atom directo hasta la Fortaleza de la Soledad en el Polo."},
            {"src": INJ31_32[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Superman descendió furioso exigiendo saber quién se atrevía a desafiar su imperio en la Tierra."},
            {"src": INJ31_32[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Atom respondió desatando ráfagas atómicas tan brutales que hicieron sangrar al Hombre de Acero."},
            {"src": INJ31_32[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "En segundos llevó al tirano al límite, golpeándolo más fuerte que casi cualquier otro héroe."},
            {"src": INJ31_32[25], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero Wonder Woman intervino por la espalda y atravesó con su espada el traje contenedor."},
            {"src": INJ31_32[27], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Herido de muerte, Captain Atom voló con Superman hasta la órbita para detonar lejos."},
            {"src": INJ31_32[29], "crop": (0.04, 0.04, 0.96, 0.96), "text": "La explosión borró el cielo entero, dejando claro el terror de un mundo sin reglas."},
        ],
    },
    {
        "slot": 96,
        "queue_folder": "096_fc_all_star_kriptonianos_traicionan_clark",
        "id": "fc_96_all_star_kriptonianos_traicionan_clark",
        "folder": "fc_96_all_star_kriptonianos_traicionan_clark",
        "title": "¡Dos Kriptonianos Quitaron a Superman Su Poder... y Pagaron El Peor Precio! ☀️⚡",
        "character": "Bar-El y Lilo All-Star",
        "voice_mode": "referencia",
        "thumb_text": "NUEVO KRYPTÓN",
        "thumb_scene_idx": 0,
        "description": "En All-Star Superman #9, dos sobrevivientes de Kryptón llegaron para conquistar la Tierra y expulsar al moribundo Clark Kent... sin saber su fatal secreto.",
        "hashtags": "#Superman #AllStarSuperman #Krypton #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL09[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "Cuando Superman creía ser el último hijo de Kryptón, aparecieron dos sobrevivientes dorados."},
            {"src": ALL09[3],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Bar-El y Lilo se proclamaron los nuevos dioses de la Tierra y quisieron reemplazar a Clark."},
            {"src": ALL09[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Arrogantes y crueles, despreciaron a los humanos diciendo que la Tierra sería el nuevo Kryptón."},
            {"src": ALL09[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Al intentar frenarlos, el propio Superman fue humillado por su fuerza sin control ni piedad."},
            {"src": ALL09[10], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Estaban listos para destruir ciudades enteras hasta que su cuerpo comenzó a colapsar de golpe."},
            {"src": ALL09[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "La radiación de nuestro sol amarillo mató sus células contaminadas con kriptonita verde."},
            {"src": ALL09[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "En lugar de dejarlos morir, Superman los encerró en la Zona Fantasma buscando salvarlos."},
            {"src": ALL09[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Demostrando que incluso con su propia gente, la compasión define al verdadero héroe."},
        ],
    },
    {
        "slot": 97,
        "queue_folder": "097_fc_secret_wars_hombre_molecula_doom",
        "id": "fc_97_secret_wars_hombre_molecula_doom",
        "folder": "fc_97_secret_wars_hombre_molecula_doom",
        "title": "¡El Verdadero Dios Detrás De Doctor Doom En Secret Wars Que Nadie Recuerda! 👑💎",
        "character": "Molecule Man Secret Wars",
        "voice_mode": "referencia",
        "thumb_text": "UNA HAMBURGUESA",
        "thumb_scene_idx": 4,
        "description": "En Secret Wars #9, God Emperor Doom cayó derrotado no por puños ni magia, sino por una sola hamburguesa guardada por Miles Morales para el Hombre Molécula.",
        "hashtags": "#DoctorDoom #SecretWars #MilesMorales #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": SW9_5[0],  "crop": (0.04, 0.14, 0.96, 0.94), "text": "En Secret Wars, Doctor Doom era un dios absoluto capaz de borrar galaxias con un gesto."},
            {"src": SW9_5[29], "crop": (0.04, 0.14, 0.96, 0.94), "text": "Pero todo su poder cósmico provenía de un hombre oculto en secreto: el Hombre Molécula."},
            {"src": SW9_5[2],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cuando Black Panther y Reed Richards llegaron al castillo final, Doom se creía invencible."},
            {"src": SW9_5[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ni siquiera el mismísimo Guantelete del Infinito lograba derrotar al emperador supremo."},
            {"src": SW9_5[10], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hasta que el Hombre Molécula decidió retirar su poder porque había un detalle increíble:"},
            {"src": SW9_5[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Miles Morales le había regalado una hamburguesa por pura amabilidad horas antes."},
            {"src": SW9_5[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Así cayó el imperio de Battleworld y Reed Richards reconstruyó el multiverso entero."},
            {"src": SW9_5[23], "crop": (0.04, 0.34, 0.96, 0.96), "text": "Probando que a veces el acto más pequeño derrota al tirano más grande de Marvel."},
        ],
    },
    {
        "slot": 98,
        "queue_folder": "098_fc_wwh_gamma_corps_origen_brutal",
        "id": "fc_98_wwh_gamma_corps_origen_brutal",
        "folder": "fc_98_wwh_gamma_corps_origen_brutal",
        "title": "¡Los Cinco Humanos Que Destrozaron Sus Cuerpos Con ADN de Hulk Para Vengarse! 🟢💉",
        "character": "Gamma Corps WWH",
        "voice_mode": "referencia",
        "thumb_text": "CREARON 5 HULKS",
        "thumb_scene_idx": 0,
        "description": "En World War Hulk: Gamma Corps #1, el ejército fusionó el ADN de Hulk, Abominación, Líder y Doc Samson en cinco víctimas rotas por la rabia.",
        "hashtags": "#Hulk #GammaCorps #WorldWarHulk #MarvelComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": GC01[0],  "crop": (0.04, 0.14, 0.96, 0.92), "text": "No solo los villanos odiaban a Hulk: cinco sobrevivientes juraron destruirlo a toda costa."},
            {"src": GC01[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "El general Ryker reclutó a víctimas que perdieron a sus familias en batallas gamma."},
            {"src": GC01[7],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cegados por el dolor, aceptaron convertirse en armas experimentales del gobierno estadounidense."},
            {"src": GC01[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Les inyectaron el ADN combinado de Hulk, Abominación, el Líder y otros monstruos."},
            {"src": GC01[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sus huesos estallaron mutando en cinco bestias imparables entrenadas solo para matar."},
            {"src": GC01[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cuando Hulk regresó a Nueva York, el Gamma Corps bajó del cielo buscando su cabeza."},
            {"src": GC01[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero el verdadero horror llegó al descubrir que habían sido engañados toda su vida."},
            {"src": GC01[27], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sus tragedias jamás fueron culpa de Bruce Banner, sino del propio ejército que los creó."},
        ],
    },
    {
        "slot": 99,
        "queue_folder": "099_fc_injustice_superman_levanta_atlantis",
        "id": "fc_99_injustice_superman_levanta_atlantis",
        "folder": "fc_99_injustice_superman_levanta_atlantis",
        "title": "¡El Día Que Superman Levantó Todo Atlantis y Lo Dejó En Medio Del Desierto! 🌊🏜️",
        "character": "Superman Atlantis Injustice",
        "voice_mode": "referencia",
        "thumb_text": "ATLANTIS EN EL DESIERTO",
        "thumb_scene_idx": 5,
        "description": "En Injustice #12, para doblegar a Aquaman de una vez por todas, Superman y la Liga arrancaron la ciudad entera de Atlantis del fondo marino hasta el desierto del Sahara.",
        "hashtags": "#Superman #Aquaman #Injustice #DCComics #Atlantis #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ12_20[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Esta fue la escena más aterradora del poder total de Superman en todo Injustice."},
            {"src": INJ12_20[3],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cuando Aquaman se negó a rendirse tras la batalla del océano, Clark tomó un atajo cruel."},
            {"src": INJ12_20[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con la ayuda de Shazam, Linterna Verde y Wonder Woman, descendió hasta la ciudad sumergida."},
            {"src": INJ12_20[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ignorando los gritos de millones de atlantes inocentes, rodearon los cimientos del reino."},
            {"src": INJ12_20[12], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Las madres abrazaban a sus hijos viendo cómo el techo de cristal dejaba entrar el cielo."},
            {"src": INJ12_20[14], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Superman levantó Atlantis entera del fondo marino y la dejó caer en medio del desierto."},
            {"src": INJ12_20[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin una gota de agua alrededor, obligó a Aquaman a arrodillarse para salvar a su pueblo."},
            {"src": INJ12_20[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Demostrando que el héroe más grande del mundo había muerto mucho antes de ese día."},
        ],
    },
    {
        "slot": 100,
        "queue_folder": "100_fc_wwh_hercules_amadeus_ayudan_hulk",
        "id": "fc_100_wwh_hercules_amadeus_ayudan_hulk",
        "folder": "fc_100_wwh_hercules_amadeus_ayudan_hulk",
        "title": "¡Los Únicos Héroes Que Se Unieron a Hulk Cuando Todo El Mundo Quería Matarlo! 🟢⚡",
        "character": "Hercules y Amadeus Cho",
        "voice_mode": "referencia",
        "thumb_text": "AMIGOS DE HULK",
        "thumb_scene_idx": 0,
        "description": "En The Incredible Hulk #107-#108, mientras la Tierra entera cazaba a World War Hulk, Hércules y el joven genio Amadeus Cho arriesgaron todo para defenderlo.",
        "hashtags": "#Hulk #Hercules #WorldWarHulk #MarvelComics #AmadeusCho #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": IH107_108[0],  "crop": (0.04, 0.14, 0.96, 0.92), "text": "Cuando todo el planeta Marvel se unió para cazar a Hulk, dos rebeldes cambiaron de bando."},
            {"src": IH107_108[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "El joven genio Amadeus Cho y el poderoso semidiós Hércules sabían la verdad oculta."},
            {"src": IH107_108[6],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Los Illuminati habían traicionado a Bruce Banner mandándolo al espacio sin juicio alguno."},
            {"src": IH107_108[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Enfrentaron a las tropas de S.H.I.E.L.D. y hasta a los mismos Cuatro Fantásticos por lealtad."},
            {"src": IH107_108[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hércules golpeó tan fuerte que abrió paso en medio de la ciudad en llamas."},
            {"src": IH107_108[16], "crop": (0.04, 0.14, 0.96, 0.92), "text": "Pero cuando finalmente encontraron al Hulk de Sakaar, descubrieron que ya no quedaba paz."},
            {"src": IH107_108[24], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Aun así Amadeus gritó que él jamás sería su enemigo ni dejaría que lo mataran solo."},
            {"src": IH107_108[29], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Demostrando que en plena guerra mundial, la verdadera amistad vale más que cualquier ejército."},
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
            print(f"[SKIP] Slot {slot:03d} ({q_folder}) ya listo ({dur:.2f}s, {sz_mb:.1f} MB)", flush=True)
            return dur, sz_mb, "CACHED"

    curated_dir = CURATED_BASE / proj["folder"]
    curated_dir.mkdir(parents=True, exist_ok=True)
    work_dir = PROJECT_ROOT / "work" / f"filmcraft_lote9_slot_{slot:03d}"
    work_dir.mkdir(parents=True, exist_ok=True)

    # 100% Narrador Referencia Cómic (5,907 avg views in Lote 8 — 4.87x ZaZooM!)
    prof_id = PROFILE_REFERENCIA
    v_label = "Narrador Referencia Cómic"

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
            print(f"  [Slot {slot:03d} | {v_label}] Escena {idx}/{len(scenes)}: {sc['text'][:48]}...", flush=True)
            synthesize_voicebox_urgent(sc["text"], out_wav, profile_id=prof_id, is_last=(idx == len(scenes)))
        raw_audios[idx] = out_wav

    if mode == "audio":
        return 0.0, 0.0, "AUDIO_OK"

    print(f"\n=======================================================", flush=True)
    print(f"🎬 [LOTE 9 TOP-1 REFERENCIA SLOT {slot:03d}] {q_folder}", flush=True)
    print(f"   Título: {proj['title']}", flush=True)
    print(f"=======================================================", flush=True)

    raw_durs = [get_media_duration(raw_audios[i]) for i in range(1, len(scenes) + 1)]
    sum_raw = sum(raw_durs)

    target_dur = max(33.5, min(43.0, total_words / (175.0 / 60.0)))
    speed = max(0.98, min(1.16, sum_raw / target_dur))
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
        seq_name=f"Lote9_Slot_{slot:03d}",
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
        "voice_mode": "referencia",
        "editor": "FilmCraft 0.20.1 GPU",
        "produced_at": time.strftime("%Y-%m-%d %H:%M:%S"),
    }
    with open(m_out, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)

    print(f"✅ [SLOT {slot:03d} LISTO] {v_out.name} ({final_dur:.2f}s, {sz_mb:.1f} MB)", flush=True)
    return final_dur, sz_mb, "OK"


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--start", type=int, default=91)
    parser.add_argument("--end", type=int, default=100)
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    selected = [p for p in LOTE_09_PROJECTS if args.start <= p["slot"] <= args.end]
    for proj in selected:
        for i, sc in enumerate(proj["scenes"], start=1):
            p = Path(sc["src"])
            if not p.exists():
                raise FileNotFoundError(f"Missing asset for Slot {proj['slot']} scene {i}: {p}")
    print(f"✓ Verificadas las rutas y 8 viñetas recortadas de {len(selected)} videos (Slots {args.start}-{args.end}).", flush=True)

    if args.check_only:
        for p in selected:
            wc = sum(len(s["text"].split()) for s in p["scenes"])
            print(f"  Slot {p['slot']:03d} | referencia | {len(p['scenes'])} cuts | {wc:3d} words | {p['queue_folder']}")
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
    print(f"RESUMEN LOTE 9 ({mode.upper()} | Slots {args.start}-{args.end} | {elapsed_min:.1f} min)", flush=True)
    print("=" * 78, flush=True)
    for slot, qf, dur, sz, st in summary:
        print(f"Slot {slot:03d} | {dur:6.2f}s | {sz:6.1f} MB | {st:<10} | {qf}", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    main()
