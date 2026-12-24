"""
Lote 8 Viral Mastery (Receta Top #1 439K + Lote 7 Winner 7.5K — FilmCraft 60FPS Rápido)
======================================================================================
Slots 81 al 90:
- 100% Full-Bleed 9:16 sin bordes borrosos ni códigos de barras (crop exacto por viñeta focal).
- 8 cortes visuales sincronizados (~4.2s por plano) acoplados frase a frase al guion.
- Subtítulos Impact Itálica centrados (y=1000), 1-2 palabras por golpe, Blanco + Amarillo (#FFFF00).
- Voz rápida ~175 WPM (sin silencios muertos ni cola vacía al final) + loudness -11.5 LUFS.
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
    PROFILE_ZAZOOM,
    render_minimal_text_thumb,
)
from scripts.produce_filmcraft_lote_07 import synthesize_voicebox_urgent

SCHEDULED_QUEUE = PROJECT_ROOT / "scheduled_queue"
CURATED_BASE = PROJECT_ROOT / "assets" / "curated_panels"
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


_ALL_DIRS = sorted([d for d in (SRC5 / "060_all_star").iterdir() if d.is_dir()])
ALL12 = _imgs(SRC5 / "060_all_star" / "All Star Superman 012 (2008) (digital) (Minutemen-PhD)")
ALL11 = _imgs(_ALL_DIRS[10])
ALL_BIZ = _imgs(_ALL_DIRS[6])[:18] + _imgs(_ALL_DIRS[7])[:18]

_INJ_DIRS = sorted([d for d in (SRC5 / "048_injustice_y1").iterdir() if d.is_dir()])
INJ05 = _imgs(_INJ_DIRS[4])
INJ10_11 = _imgs(_INJ_DIRS[9]) + _imgs(_INJ_DIRS[10])

_JLA_DIRS = sorted([d for d in (SRC5 / "051_tower_babel").iterdir() if d.is_dir()])
JLA46 = _imgs(_JLA_DIRS[3])

WWH_GR13 = _imgs(SRC5 / "054_wwh" / "15 - WWH - Ghost Rider #13")
WWH03 = _imgs(SRC5 / "054_wwh" / "31 - World War Hulk #03")

_HB_DIRS = sorted([d for d in (SRC5 / "043_hellboy_seed").iterdir() if d.is_dir()])
HB01 = _imgs(_HB_DIRS[0])

_LOBO_DIRS = sorted([d for d in (SRC5 / "052_lobo_90").iterdir() if d.is_dir()])
LOBO34 = _imgs(_LOBO_DIRS[2])[:18] + _imgs(_LOBO_DIRS[3])[:18]


LOTE_08_PROJECTS = [
    {
        "slot": 81,
        "queue_folder": "081_fc_all_star_lex_luthor_ve_como_superman",
        "id": "fc_81_all_star_lex_luthor_ve_como_superman",
        "folder": "fc_81_all_star_lex_luthor_ve_como_superman",
        "title": "¡Cuando Lex Luthor Probó los Poderes de Superman y Lloró Al Ver la Verdad! ☀️😭",
        "character": "Lex Luthor All-Star",
        "voice_mode": "referencia",
        "thumb_text": "LEX POR FIN ENTENDIÓ",
        "thumb_scene_idx": 5,
        "description": "En All-Star Superman #12, Lex Luthor consiguió todos los poderes kriptonianos por un día... y al percibir el universo como Clark Kent, admitió su derrota.",
        "hashtags": "#Superman #LexLuthor #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL12[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "Lex Luthor siempre odió a Superman jurando que él usaría mejor esos poderes divinos."},
            {"src": ALL12[4],  "crop": (0.04, 0.56, 0.96, 0.96), "text": "En su batalla final, Lex bebió un suero que le otorgó visión y fuerza kriptoniana."},
            {"src": ALL12[5],  "crop": (0.04, 0.04, 0.96, 0.52), "text": "Sintiéndose invencible, corrió a destruir a un Superman agonizante frente a todo Metrópolis."},
            {"src": ALL12[10], "crop": (0.04, 0.62, 0.96, 0.98), "text": "Pero el Hombre de Acero disparó radiación de gravedad dejando a Lex con pocos minutos."},
            {"src": ALL12[13], "crop": (0.04, 0.04, 0.96, 0.56), "text": "Entonces ocurrió el milagro: los sentidos de Luthor se abrieron a toda la creación."},
            {"src": ALL12[15], "crop": (0.04, 0.34, 0.96, 0.68), "text": "Escuchó los latidos, átomos y penas del mundo entero, y rompió a llorar en silencio."},
            {"src": ALL12[16], "crop": (0.04, 0.44, 0.96, 0.78), "text": "Pude haber salvado a la humanidad, susurró derrotado. Antes de perder el poder para siempre."},
            {"src": ALL12[20], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Mientras Superman volaba al corazón del Sol demostrando que la grandeza nace en el alma."},
        ],
    },
    {
        "slot": 82,
        "queue_folder": "082_fc_injustice_harley_quinn_green_arrow",
        "id": "fc_82_injustice_harley_quinn_green_arrow",
        "folder": "fc_82_injustice_harley_quinn_green_arrow",
        "title": "¡Cuando Harley Quinn Hizo Reír a Green Arrow En Plena Guerra de Superman! 🏹🃏",
        "character": "Harley Quinn Injustice",
        "voice_mode": "zazoom",
        "thumb_text": "LA CUEVA DEL CARCAJ",
        "thumb_scene_idx": 7,
        "description": "En Injustice #5, Green Arrow secuestró a Harley Quinn para protegerla de la ira de Superman, desatando el diálogo más gracioso de todo el cómic.",
        "hashtags": "#HarleyQuinn #GreenArrow #Injustice #DCComics #Batman #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ05[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Tras la locura del Joker, Harley Quinn se convirtió en la presa favorita de Superman."},
            {"src": INJ05[6],  "crop": (0.04, 0.44, 0.96, 0.96), "text": "Antes de que el tirano la encontrara, Green Arrow la rastreó hasta su escondite secreto."},
            {"src": INJ05[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Harley intentó aplastarlo con su mazo gigante mientras Oliver solo quería sacarla con vida."},
            {"src": INJ05[9],  "crop": (0.42, 0.04, 0.98, 0.96), "text": "Entre disparos y risas locas, el arquero terminó enredándola con su flecha de telaraña."},
            {"src": INJ05[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "La llevó en secreto a su base subterránea esperando mantenerla callada unas horas."},
            {"src": INJ05[14], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero Harley le preguntó cómo llamaba a su guarida, y él dijo: la Flechacueva."},
            {"src": INJ05[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ella se burló diciéndole que debió llamarla el Carcaj, y hasta le dibujó un bigote."},
            {"src": INJ05[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Regalando la única carcajada genuina en medio de la tragedia más oscura de DC."},
        ],
    },
    {
        "slot": 83,
        "queue_folder": "083_fc_all_star_mundo_cubico_bizarro",
        "id": "fc_83_all_star_mundo_cubico_bizarro",
        "folder": "fc_83_all_star_mundo_cubico_bizarro",
        "title": "¡El Planeta Cúbico de Bizarro Donde Ser Héroe Es Un Crimen Mortal! 🟦💥",
        "character": "Bizarro All-Star",
        "voice_mode": "referencia",
        "thumb_text": "MUNDO AL REVÉS",
        "thumb_scene_idx": 3,
        "description": "En All-Star Superman #7-#8, el Hombre de Acero quedó atrapado en el planeta cúbico Bizarro World, donde su sol azul le drenaba toda la vida.",
        "hashtags": "#Superman #Bizarro #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL_BIZ[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "¿Imaginas un planeta cuadrado donde todo lo bueno está prohibido y salvar vidas es ilegal?"},
            {"src": ALL_BIZ[4],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Durante su último año de vida, Superman viajó por accidente hasta el mundo de Bizarro."},
            {"src": ALL_BIZ[18], "crop": (0.04, 0.16, 0.96, 0.94), "text": "Iluminado por un sol azul moribundo, aquel cubo gigante anulaba todos sus poderes kriptonianos."},
            {"src": ALL_BIZ[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Débil y respirando ceniza, descubrió que los ciudadanos construían naves para huir del caos."},
            {"src": ALL_BIZ[20], "crop": (0.04, 0.44, 0.96, 0.96), "text": "Entre escombros apareció Zibarro, un Bizarro inteligente atrapado en una prisión de locos."},
            {"src": ALL_BIZ[23], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Juntos armaron un cohete de chatarra mientras Bizarro intentaba ayudar arruinando todo peor."},
            {"src": ALL_BIZ[31], "crop": (0.04, 0.04, 0.96, 0.68), "text": "Al quedar sin oxígeno ni fuerzas, Superman aceptó morir antes de abandonar a su amigo."},
            {"src": ALL_BIZ[34], "crop": (0.04, 0.04, 0.96, 0.62), "text": "Hasta que el propio Zibarro se sacrificó impulsando la nave para devolverlo a la Tierra."},
        ],
    },
    {
        "slot": 84,
        "queue_folder": "084_fc_jla_batman_expulsado_liga_justicia",
        "id": "fc_84_jla_batman_expulsado_liga_justicia",
        "folder": "fc_84_jla_batman_expulsado_liga_justicia",
        "title": "¡El Día Que La Liga de la Justicia Votó Para Expulsar a Batman Por Traición! 🦇⚖️",
        "character": "Batman Torre Babel",
        "voice_mode": "zazoom",
        "thumb_text": "EXPULSADO DE LA LIGA",
        "thumb_scene_idx": 7,
        "description": "En JLA #46, tras descubrir las trampas mortales contra Aquaman, Flash y Superman diseñadas por Bruce Wayne, la Liga realizó la votación más tensa de DC.",
        "hashtags": "#Batman #LigaDeLaJusticia #Aquaman #Superman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": JLA46[0],  "crop": (0.04, 0.14, 0.96, 0.96), "text": "Después de casi morir por las trampas de Batman, la Liga tomó una decisión brutal."},
            {"src": JLA46[1],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hasta Aquaman sufrió una fobia mortal al agua por culpa de la toxina del miedo."},
            {"src": JLA46[2],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ra's al Ghul solo había robado los planos que Bruce guardó contra sus propios amigos."},
            {"src": JLA46[3],  "crop": (0.42, 0.04, 0.98, 0.96), "text": "Frente a todos, Superman exigió saber por qué su mejor amigo preparó cómo matarlos."},
            {"src": JLA46[5],  "crop": (0.04, 0.04, 0.96, 0.56), "text": "Batman no pidió perdón: dijo que si algún día enloquecían, alguien debía frenarlos."},
            {"src": JLA46[12], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con la confianza rota en mil pedazos, la Atalaya convocó una votación a vida o muerte."},
            {"src": JLA46[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Uno a uno los héroes levantaron la mano decidiendo si Bruce seguía siendo de confianza."},
            {"src": JLA46[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Antes del último voto de Superman, Batman dio la espalda y abandonó la Liga solo."},
        ],
    },
    {
        "slot": 85,
        "queue_folder": "085_fc_injustice_aquaman_ataca_con_ballenas",
        "id": "fc_85_injustice_aquaman_ataca_con_ballenas",
        "folder": "fc_85_injustice_aquaman_ataca_con_ballenas",
        "title": "¡Aquaman Soltó un Ejército de Ballenas Contra Superman y Wonder Woman! 🐋⚡",
        "character": "Aquaman Injustice",
        "voice_mode": "referencia",
        "thumb_text": "GUERRA EN EL OCÉANO",
        "thumb_scene_idx": 1,
        "description": "En Injustice #10-#11, cuando el régimen de Superman violó las leyes del mar, Arthur Curry levantó el océano entero y atacó a la Liga con un ejército de ballenas.",
        "hashtags": "#Aquaman #Superman #WonderWoman #Injustice #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": INJ10_11[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Cuando Superman creyó mandar sobre toda la Tierra, cometió el error de retar al océano."},
            {"src": INJ10_11[12], "crop": (0.04, 0.04, 0.96, 0.62), "text": "Furioso por la intromisión humana, Aquaman tocó la frente de una gigantesca ballena azul."},
            {"src": INJ10_11[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "En segundos detuvo flotas enteras advirtiendo que los mares no obedecían al dictador."},
            {"src": INJ10_11[16], "crop": (0.04, 0.04, 0.96, 0.96), "text": "La guardia atlante emergió del abismo armando la rebelión más feroz de la Tierra."},
            {"src": INJ10_11[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Wonder Woman bajó desde las nubes buscando someterlo en nombre de la nueva ley."},
            {"src": INJ10_11[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ni el lazo de la verdad ni sus golpes frenaron a Arthur protegiendo su reino."},
            {"src": INJ10_11[27], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hasta Shazam y Linterna Verde cayeron en el caos cuando las olas partieron el horizonte."},
            {"src": INJ10_11[34], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Dejando claro que el rey de Atlantis nunca se arrodilla ante un falso dios."},
        ],
    },
    {
        "slot": 86,
        "queue_folder": "086_fc_wwh_ghost_rider_perdona_a_hulk",
        "id": "fc_86_wwh_ghost_rider_perdona_a_hulk",
        "folder": "fc_86_wwh_ghost_rider_perdona_a_hulk",
        "title": "¡Ghost Rider Podía Destruir a Hulk... Pero Decidió Dejarlo Libre Por Justicia! 🔥💀",
        "character": "Ghost Rider WWH",
        "voice_mode": "zazoom",
        "thumb_text": "HULK ERA INOCENTE",
        "thumb_scene_idx": 1,
        "description": "En World War Hulk: Ghost Rider #13, Johnny Blaze chocó contra el Hulk de Sakaar hasta que el demonio Zarathos tomó el control y dictó un veredicto épico.",
        "hashtags": "#GhostRider #Hulk #WorldWarHulk #MarvelComics #Zarathos #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": WWH_GR13[0],  "crop": (0.04, 0.14, 0.96, 0.94), "text": "¿Qué ocurrió cuando Ghost Rider llegó a Manhattan para detener la ira de World War Hulk?"},
            {"src": WWH_GR13[2],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Johnny Blaze se paró frente al coloso verde desatando sus cadenas de fuego infernal."},
            {"src": WWH_GR13[7],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero un solo golpe devastador de Hulk hizo volar por los aires al motociclista maldito."},
            {"src": WWH_GR13[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Inconsciente Johnny en el asfalto, el demonio Zarathos despertó con poder absoluto e ilimitado."},
            {"src": WWH_GR13[12], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hulk rugió dispuesto a pelear contra el mismísimo espíritu de la venganza del infierno."},
            {"src": WWH_GR13[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Mientras Doctor Strange observaba en shock cómo ambos titanes estaban por destruir la ciudad."},
            {"src": WWH_GR13[16], "crop": (0.04, 0.04, 0.96, 0.62), "text": "Pero Zarathos leyó los pecados de los Illuminati y comprendió que Hulk tenía la razón."},
            {"src": WWH_GR13[21], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Dando media vuelta en llamas, dejó que Hulk cobrara la venganza que merecía."},
        ],
    },
    {
        "slot": 87,
        "queue_folder": "087_fc_wwh_hulk_vs_doctor_strange_zom",
        "id": "fc_87_wwh_hulk_vs_doctor_strange_zom",
        "folder": "fc_87_wwh_hulk_vs_doctor_strange_zom",
        "title": "¡Doctor Strange Invocó al Demonio Zom Contra Hulk... y Terminó Con Las Manos Rotas! 🟢🔮",
        "character": "Doctor Strange WWH",
        "voice_mode": "referencia",
        "thumb_text": "DEMONIO CONTRA HULK",
        "thumb_scene_idx": 2,
        "description": "Desesperado en World War Hulk #3, Stephen Strange se fusionó con el aterrador demonio Zom para detener a Bruce Banner, pero pagó el precio más cruel.",
        "hashtags": "#Hulk #DoctorStrange #WorldWarHulk #MarvelComics #Zom #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": WWH03[0],  "crop": (0.04, 0.14, 0.96, 0.92), "text": "Cuando ni los Vengadores pudieron frenar a Hulk, Doctor Strange cruzó la magia prohibida."},
            {"src": WWH03[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Primero intentó calmar la mente de Bruce Banner viajando en forma astral hasta su alma."},
            {"src": WWH03[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero la furia de Sakaar era un abismo tan gigante que hasta los hechizos temblaban."},
            {"src": WWH03[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Desesperado, Strange rompió sus propios límites e invocó a los entes más oscuros."},
            {"src": WWH03[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "A punto de morir en la arena, decidió fingir clemencia bajando la guardia un segundo."},
            {"src": WWH03[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Hulk atrapó sus dos brazos sin piedad y le rompió las manos al Hechicero Supremo."},
            {"src": WWH03[20], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Sin poder trazar un solo conjuro más, Strange invocó al demonio Zom como última arma."},
            {"src": WWH03[34], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Aun así cayó vencido, probando que ninguna magia negra supera la rabia de un padre roto."},
        ],
    },
    {
        "slot": 88,
        "queue_folder": "088_fc_hellboy_rasputin_invocacion_1944",
        "id": "fc_88_hellboy_rasputin_invocacion_1944",
        "folder": "fc_88_hellboy_rasputin_invocacion_1944",
        "title": "¡La Oscura Noche de 1944 En Que Rasputín Invocó a Hellboy Para Acabar El Mundo! 🔴🔥",
        "character": "Hellboy Origen 1944",
        "voice_mode": "zazoom",
        "thumb_text": "INVOCACIÓN DE 1944",
        "thumb_scene_idx": 1,
        "description": "En Seed of Destruction #1, el hechicero Grigori Rasputín abrió un portal apocalíptico en Escocia en 1944 para traer a Anung Un Rama a la Tierra.",
        "hashtags": "#Hellboy #Rasputin #MikeMignola #DarkHorse #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": HB01[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "En diciembre de mil novecientos cuarenta y cuatro ocurrió el ritual más oscuro del siglo."},
            {"src": HB01[5],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "El siniestro hechicero Rasputín abrió un portal en las ruinas heladas de una iglesia escocesa."},
            {"src": HB01[6],  "crop": (0.42, 0.04, 0.98, 0.96), "text": "Su misión era traer al demonio profetizado capaz de liberar a los dioses del apocalipsis."},
            {"src": HB01[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Mientras el rayo partía la noche, una bestia roja con mano de piedra apareció en silencio."},
            {"src": HB01[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero los soldados aliados interrumpieron el ritual y rescataron al pequeño demonio asustado."},
            {"src": HB01[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Criado con amor por el profesor Bruttenholm, creció aprendiendo a ser más humano que nadie."},
            {"src": HB01[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Años después los dragones cósmicos reclamaron su brazo derecho para destruir el universo."},
            {"src": HB01[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero Hellboy levantó su pistola y juró que jamás obedecería al destino que le impusieron."},
        ],
    },
    {
        "slot": 89,
        "queue_folder": "089_fc_all_star_superman_contra_solaris",
        "id": "fc_89_all_star_superman_contra_solaris",
        "folder": "fc_89_all_star_superman_contra_solaris",
        "title": "¡Lex Luthor y Un Sol Viviente Envenenaron La Tierra... y Superman Se Sacrificó! ☀️⚔️",
        "character": "Solaris All-Star",
        "voice_mode": "referencia",
        "thumb_text": "SOL CONTRA SUPERMAN",
        "thumb_scene_idx": 2,
        "description": "En All-Star Superman #11, el malvado sol viviente Solaris tiñó nuestra estrella de rojo mortal mientras Lex Luthor ejecutaba su plan maestro.",
        "hashtags": "#Superman #Solaris #LexLuthor #AllStarSuperman #DCComics #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": ALL11[0],  "crop": (0.04, 0.16, 0.96, 0.94), "text": "Para acabar de una vez con Superman, Lex Luthor creó la peor arma imaginable: un sol vivo."},
            {"src": ALL11[3],  "crop": (0.04, 0.04, 0.96, 0.50), "text": "Bautizado como Solaris, el tirano cósmico volvió rojo el cielo quitándole todo poder a Clark."},
            {"src": ALL11[9],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Casi ciego y débil como un mortal, Superman se puso un traje de gravedad antigravitacional."},
            {"src": ALL11[11], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Se lanzó directo contra el fuego ardiente de una estrella viva dispuesta a calcinarlo."},
            {"src": ALL11[13], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Solaris lo quemó con llamaradas imposibles asegurando que por fin reemplazaría al verdadero sol."},
            {"src": ALL11[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Pero Superman soportó el infierno nuclear usando el ingenio de su cerebro kriptoniano."},
            {"src": ALL11[19], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Atrapó la explosión de Solaris y la congeló entera salvando a la Tierra de la extinción."},
            {"src": ALL11[22], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Solo para aterrizar frente a un Lex Luthor que acababa de obtener los poderes divinos."},
        ],
    },
    {
        "slot": 90,
        "queue_folder": "090_fc_lobo_expulsado_cielo_infierno",
        "id": "fc_90_lobo_expulsado_cielo_infierno",
        "folder": "fc_90_lobo_expulsado_cielo_infierno",
        "title": "¡El Tipo Más Salvaje de DC! El Día Que Lobo Arrasó Con Todo Sin Que Nadie Puda Frenarlo 💀🏍️",
        "character": "Lobo DC",
        "voice_mode": "zazoom",
        "thumb_text": "INDESTRUCTIBLE EN DC",
        "thumb_scene_idx": 0,
        "description": "El cazarrecompensas czarniano más brutal de los cómics: en The Last Czarnian, Lobo humilló ejércitos, cadenas y dioses demostrando por qué ni la muerte lo quiere.",
        "hashtags": "#Lobo #DCComics #Superman #TheLastCzarnian #ComicsNarrados #Reels #Shorts",
        "scenes": [
            {"src": LOBO34[0],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Nadie en todo el universo de DC está tan loco como el cazarrecompensas llamado Lobo."},
            {"src": LOBO34[8],  "crop": (0.04, 0.04, 0.96, 0.96), "text": "Después de extinguir a su propio planeta natal, viajó por la galaxia rompiendo toda regla."},
            {"src": LOBO34[15], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Decenas de enemigos intentaron encerrarlo con cadenas espaciales creyendo haberlo capturado."},
            {"src": LOBO34[17], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Solo les tomó dos segundos descubrir que el hombre principal destroza el acero a puñetazos."},
            {"src": LOBO34[18], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Con una sonrisa demente y un puro encendido, Lobo convirtió cada misión en un caos total."},
            {"src": LOBO34[20], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Ni el Cielo ni el Infierno se atreven a reclamar su alma cuando llega a pelear."},
            {"src": LOBO34[26], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Capaz de regenerarse de una sola gota de sangre, aplasta ejércitos enteros por pura diversión."},
            {"src": LOBO34[35], "crop": (0.04, 0.04, 0.96, 0.96), "text": "Por algo hasta los seres más poderosos del cosmos rezan para jamás cruzarse con él."},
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
    work_dir = PROJECT_ROOT / "work" / f"filmcraft_lote8_slot_{slot:02d}"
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
    print(f"🎬 [LOTE 8 TOP-1 FORMULA SLOT {slot:02d}] {q_folder}", flush=True)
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
        seq_name=f"Lote8_Slot_{slot:02d}",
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
    parser.add_argument("--start", type=int, default=81)
    parser.add_argument("--end", type=int, default=90)
    parser.add_argument("--audio-only", action="store_true")
    parser.add_argument("--check-only", action="store_true")
    args = parser.parse_args()

    selected = [p for p in LOTE_08_PROJECTS if args.start <= p["slot"] <= args.end]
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
    print(f"RESUMEN LOTE 8 ({mode.upper()} | Slots {args.start}-{args.end} | {elapsed_min:.1f} min)", flush=True)
    print("=" * 78, flush=True)
    for slot, qf, dur, sz, st in summary:
        print(f"Slot {slot:02d} | {dur:6.2f}s | {sz:6.1f} MB | {st:<10} | {qf}", flush=True)
    print("=" * 78, flush=True)


if __name__ == "__main__":
    main()
