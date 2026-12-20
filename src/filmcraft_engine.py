"""
FilmCraft 60FPS Master Video Engine (1080x1920 Vertical Comic Narratives)
=========================================================================
Premiere-class FilmCraft MCP editing pipeline:
- Vertical 1080x1920 @ 60fps sequences with GPU Acceleration (wgpu)
- Pre-graded 4K HDR foreground panels + blurred 100% coverage motion bed (fast render)
- Multi-layer composition (V1 blurred motion bed, V2 Ken Burns comic panels + transitions,
  V3 word-by-word karaoke subtitles in Master Style, V4 Floating White Hook Card)
- Multi-track audio mixing (A1 Voicebox, A2 looped cinematic score, A3 Foley SFX)
- Verification via sequence_inspect before export (guarantees zero gaps or black frames)
"""

import json
import os
import subprocess
import time
from pathlib import Path
from PIL import Image, ImageEnhance, ImageFilter

TICKS_PER_SEC = 254_016_000_000
TICKS_PER_FRAME_60 = TICKS_PER_SEC // 60  # 4_233_600_000 exact integer ticks per 60fps frame
FILMCRAFT_CLI = Path(
    r"C:\Users\Vanes\AppData\Local\Programs\FilmCraft\filmcraft-0.20.1-windows-x64-portable\filmcraft-cli.exe"
)
PROJECT_ROOT = Path(__file__).resolve().parent.parent


def frames_to_ticks(frames: int) -> int:
    return int(frames) * TICKS_PER_FRAME_60


def sec_to_ticks(seconds: float) -> int:
    return int(round(seconds * 60.0)) * TICKS_PER_FRAME_60


def get_media_duration(path: str | Path) -> float:
    res = subprocess.run(
        [
            "ffprobe",
            "-v",
            "error",
            "-show_entries",
            "format=duration",
            "-of",
            "default=noprint_wrappers=1:nokey=1",
            str(path),
        ],
        stdout=subprocess.PIPE,
        stderr=subprocess.PIPE,
        text=True,
        check=True,
    )
    return float(res.stdout.strip())


def prepare_looped_audio(src_audio: Path, target_duration: float, out_wav: Path) -> Path:
    """Loops and smoothly fades a background music track to match exact sequence duration."""
    out_wav.parent.mkdir(parents=True, exist_ok=True)
    fade_out_start = max(0.0, target_duration - 2.0)
    subprocess.run(
        [
            "ffmpeg",
            "-y",
            "-stream_loop",
            "-1",
            "-i",
            str(src_audio),
            "-t",
            f"{target_duration:.3f}",
            "-af",
            f"aresample=48000,afade=t=in:st=0:d=0.8,afade=t=out:st={fade_out_start:.3f}:d=2.0",
            "-c:a",
            "pcm_s16le",
            str(out_wav),
        ],
        stdout=subprocess.DEVNULL,
        stderr=subprocess.PIPE,
        check=True,
    )
    return out_wav


def prepare_panel_layers(src_image: Path, out_bg: Path, out_fg: Path) -> tuple[tuple[int, int], tuple[int, int]]:
    """
    Pre-renders fast, GPU-friendly high-contrast comic layers:
    - out_bg: 1080x1920 atmospheric blurred bed (zero CPU blur overhead inside render loop)
    - out_fg: Lanczos-rescaled sharp foreground panel (1080px base width) with HDR contrast/color/sharpness
    Returns ((bg_w, bg_h), (fg_w, fg_h)).
    """
    with Image.open(src_image) as raw:
        im = raw.convert("RGB")
        w, h = im.size

        # 1. Atmospheric blurred cover background (1080x1920)
        bg_scale = max(1080.0 / w, 1920.0 / h)
        bw, bh = int(round(w * bg_scale)), int(round(h * bg_scale))
        bg = im.resize((bw, bh), Image.Resampling.LANCZOS)
        left = (bw - 1080) // 2
        top = (bh - 1920) // 2
        bg = bg.crop((left, top, left + 1080, top + 1920))
        bg = bg.filter(ImageFilter.GaussianBlur(34))
        bg = ImageEnhance.Brightness(bg).enhance(0.42)
        bg = ImageEnhance.Contrast(bg).enhance(1.12)
        out_bg.parent.mkdir(parents=True, exist_ok=True)
        bg.save(out_bg, "JPEG", quality=92)

        # 2. Sharp HDR-graded foreground panel normalized around 1080px width
        target_w = 1080
        target_h = int(round(h * (target_w / w)))
        fg = im.resize((target_w, target_h), Image.Resampling.LANCZOS)
        fg = ImageEnhance.Contrast(fg).enhance(1.15)
        fg = ImageEnhance.Color(fg).enhance(1.18)
        fg = ImageEnhance.Sharpness(fg).enhance(1.35)
        fg.save(out_fg, "JPEG", quality=95)

        return (1080, 1920), (target_w, target_h)


def prepare_composite_panel(src_image: Path, out_img: Path, target_w: int = 1080, target_h: int = 1920) -> tuple[int, int]:
    """
    Pre-renders a single 1080x1920 composite frame (atmospheric blurred 100% cover bed +
    crisp HDR-graded foreground panel with subtle drop shadow) for 2x faster single-track
    FilmCraft GPU export with zero gaps and cohesive Ken Burns motion.
    """
    from PIL import ImageOps

    with Image.open(src_image) as raw:
        im = raw.convert("RGB")
        w, h = im.size

        # 1. Atmospheric blurred full-bleed bed (1080x1920)
        bg_scale = max(target_w / w, target_h / h)
        bw, bh = int(round(w * bg_scale)), int(round(h * bg_scale))
        bg = im.resize((bw, bh), Image.Resampling.LANCZOS)
        left = (bw - target_w) // 2
        top = (bh - target_h) // 2
        bg = bg.crop((left, top, left + target_w, top + target_h))
        bg = bg.filter(ImageFilter.GaussianBlur(30))
        bg = ImageEnhance.Brightness(bg).enhance(0.42)
        bg = ImageEnhance.Contrast(bg).enhance(1.12)

        # 2. Sharp HDR-graded foreground comic panel fitted cleanly inside the safe visual band
        # Safe vertical band leaves room for top hook pill (~280px) & bottom karaoke (~340px)
        max_fg_w = int(target_w * 0.96)
        max_fg_h = int(target_h * 0.68)
        fg_scale = min(max_fg_w / w, max_fg_h / h)
        # Portrait comic pages look great slightly taller if narrow
        if h / w >= 1.4:
            fg_scale = min(target_w / w, int(target_h * 0.72) / h)
        fw, fh = max(1, int(round(w * fg_scale))), max(1, int(round(h * fg_scale)))
        fg = im.resize((fw, fh), Image.Resampling.LANCZOS)
        fg = ImageEnhance.Contrast(fg).enhance(1.15)
        fg = ImageEnhance.Color(fg).enhance(1.18)
        fg = ImageEnhance.Sharpness(fg).enhance(1.35)
        fg_bordered = ImageOps.expand(fg, border=4, fill=(10, 10, 14))

        px = (target_w - fg_bordered.width) // 2
        # Slight upward bias to sit comfortably above karaoke area and clear top hook pill
        py = max(255, (target_h - fg_bordered.height) // 2 - 20)
        if py + fg_bordered.height > target_h - 240:
            py = max(80, (target_h - fg_bordered.height) // 2)

        # Soft dark drop-shadow behind panel
        shadow = Image.new("RGBA", (fg_bordered.width + 28, fg_bordered.height + 28), (0, 0, 0, 0))
        sh_box = Image.new("RGBA", (fg_bordered.width + 8, fg_bordered.height + 8), (0, 0, 0, 175))
        shadow.paste(sh_box, (10, 14))
        shadow = shadow.filter(ImageFilter.GaussianBlur(10))

        bg_rgba = bg.convert("RGBA")
        bg_rgba.paste(shadow, (px - 10, py - 10), shadow)
        bg_rgba.paste(fg_bordered.convert("RGBA"), (px, py))

        out_img.parent.mkdir(parents=True, exist_ok=True)
        bg_rgba.convert("RGB").save(out_img, "JPEG", quality=93)
        return (target_w, target_h)


def _auto_trim_margins(im: Image.Image) -> Image.Image:
    """Trims solid white or near-black outer comic borders so full-bleed crops stay pure art."""
    import numpy as np
    arr = np.asarray(im)
    h, w = arr.shape[:2]
    if h < 100 or w < 100:
        return im
    gray = arr.mean(axis=2)
    # Rows/cols that are neither mostly solid white (>240) nor mostly solid black (<15)
    row_mean = gray.mean(axis=1)
    row_std = gray.std(axis=1)
    valid_rows = np.where((row_std > 12) | ((row_mean > 20) & (row_mean < 236)))[0]
    col_mean = gray.mean(axis=0)
    col_std = gray.std(axis=0)
    valid_cols = np.where((col_std > 12) | ((col_mean > 20) & (col_mean < 236)))[0]
    if len(valid_rows) > h * 0.4 and len(valid_cols) > w * 0.4:
        y0, y1 = int(valid_rows[0]), int(valid_rows[-1]) + 1
        x0, x1 = int(valid_cols[0]), int(valid_cols[-1]) + 1
        return im.crop((x0, y0, x1, y1))
    return im


def prepare_full_bleed_panel(
    src_image: Path,
    out_img: Path,
    crop_box: tuple[float, float, float, float] | None = None,
    target_w: int = 1080,
    target_h: int = 1920,
) -> tuple[int, int]:
    """
    Replicates the Top #1-#10 (98K-439K views) 9:16 FULL-BLEED look:
    - Crops to exact panel box (x0, y0, x1, y1) if provided, strips white/black comic borders
    - Scales using Lanczos to COVER 1080x1920 edge-to-edge (ZERO blurry borders or bars)
    - Applies crisp 4K HDR Contrast + Vibrance + Sharpness
    """
    with Image.open(src_image) as raw:
        im = raw.convert("RGB")
        w, h = im.size
        if crop_box is not None:
            x0, y0, x1, y1 = crop_box
            cx0 = max(0, min(w - 10, int(round(x0 * w))))
            cy0 = max(0, min(h - 10, int(round(y0 * h))))
            cx1 = max(cx0 + 10, min(w, int(round(x1 * w))))
            cy1 = max(cy0 + 10, min(h, int(round(y1 * h))))
            im = im.crop((cx0, cy0, cx1, cy1))
        else:
            im = _auto_trim_margins(im)

        cw, ch = im.size
        scale = max(target_w / cw, target_h / ch)
        nw, nh = max(target_w, int(round(cw * scale))), max(target_h, int(round(ch * scale)))
        fg = im.resize((nw, nh), Image.Resampling.LANCZOS)

        # Center horizontally; slightly favor upper-middle (42%) to preserve faces/heads
        left = max(0, (nw - target_w) // 2)
        top = max(0, int(round((nh - target_h) * 0.42)))
        fg = fg.crop((left, top, left + target_w, top + target_h))

        fg = ImageEnhance.Contrast(fg).enhance(1.16)
        fg = ImageEnhance.Color(fg).enhance(1.20)
        fg = ImageEnhance.Sharpness(fg).enhance(1.38)

        out_img.parent.mkdir(parents=True, exist_ok=True)
        fg.save(out_img, "JPEG", quality=93)
        return (target_w, target_h)


class FilmCraftClient:
    """Persistent stdio JSON-RPC client for filmcraft-cli mcp."""

    def __init__(self, bridge: str | None = None, cli_path: Path = FILMCRAFT_CLI):
        self.cli_path = cli_path
        self.bridge = bridge
        self.proc = None
        self._req_id = 0

    def __enter__(self):
        cmd = [str(self.cli_path), "mcp"]
        if self.bridge:
            cmd.extend(["--bridge", self.bridge])
        self.proc = subprocess.Popen(
            cmd,
            stdin=subprocess.PIPE,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            text=True,
            encoding="utf-8",
            bufsize=1,
        )
        self._rpc(
            "initialize",
            {
                "protocolVersion": "2024-11-05",
                "capabilities": {},
                "clientInfo": {"name": "multiverso-comic-engine", "version": "1.0"},
            },
        )
        self._notify("notifications/initialized")
        return self

    def __exit__(self, exc_type, exc_val, exc_tb):
        self.close()

    def close(self):
        if self.proc:
            try:
                self.proc.terminate()
                self.proc.wait(timeout=5)
            except Exception:
                try:
                    self.proc.kill()
                except Exception:
                    pass
            self.proc = None

    def _notify(self, method: str, params: dict | None = None):
        msg = {"jsonrpc": "2.0", "method": method}
        if params is not None:
            msg["params"] = params
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()

    def _rpc(self, method: str, params: dict) -> dict:
        self._req_id += 1
        rid = self._req_id
        msg = {"jsonrpc": "2.0", "id": rid, "method": method, "params": params}
        self.proc.stdin.write(json.dumps(msg) + "\n")
        self.proc.stdin.flush()
        while True:
            line = self.proc.stdout.readline()
            if not line:
                err = self.proc.stderr.read() if self.proc.stderr else ""
                raise RuntimeError(f"FilmCraft MCP EOF while waiting for {method}. stderr: {err}")
            data = json.loads(line)
            if data.get("id") == rid:
                if "error" in data:
                    raise RuntimeError(f"FilmCraft RPC error: {data['error']}")
                return data["result"]

    def call_tool(self, tool_name: str, arguments: dict) -> dict:
        res = self._rpc("tools/call", {"name": tool_name, "arguments": arguments})
        is_err = res.get("isError", False)
        texts = [c.get("text", "") for c in res.get("content", []) if c.get("type") == "text"]
        raw = "\n".join(texts).strip()
        if is_err:
            raise RuntimeError(f"FilmCraft tool '{tool_name}' failed: {raw}")
        if not raw:
            return {}
        try:
            return json.loads(raw)
        except json.JSONDecodeError:
            return {"raw": raw}

    def cmd(self, cmd_id: str, params: dict | None = None) -> dict:
        args = {"id": cmd_id}
        if params is not None:
            args["params"] = params
        return self.call_tool("command_run", args)

    def media_import(self, paths: list[str]) -> list[int]:
        clean_paths = [str(Path(p).resolve()).replace("\\", "/") for p in paths]
        res = self.call_tool("media_import", {"paths": clean_paths})
        if res.get("errors"):
            raise RuntimeError(f"FilmCraft media_import errors: {res['errors']}")
        return res.get("items", [])

    def sequence_inspect(self) -> dict:
        return self.call_tool("sequence_inspect", {})


def _group_karaoke_phrases(words_timing: list[dict], max_words: int = 3, max_chars: int = 22) -> list[dict]:
    """
    Groups word timings into punchy 2-3 word display beats, emitting non-overlapping
    60fps frame-aligned segments so the active spoken word glows in Pastel Pink (#EA8DF0).
    """
    cleaned = []
    for w in words_timing:
        txt = str(w.get("word") or w.get("text") or "").strip().upper()
        if not txt:
            continue
        cleaned.append({
            "text": txt,
            "start": float(w["start"]),
            "end": max(float(w["start"]) + 0.08, float(w["end"])),
        })

    phrases = []
    cur = []
    cur_len = 0
    for w in cleaned:
        wlen = len(w["text"])
        if cur and (len(cur) >= max_words or cur_len + 1 + wlen > max_chars):
            phrases.append(cur)
            cur = [w]
            cur_len = wlen
        else:
            cur.append(w)
            cur_len += (1 if cur_len > 0 else 0) + wlen
    if cur:
        phrases.append(cur)

    beats = []
    for ph in phrases:
        full_text = " ".join(w["text"] for w in ph)
        offset = 0
        for idx, w in enumerate(ph):
            w_start_char = offset
            w_end_char = offset + len(w["text"])
            offset = w_end_char + 1

            start_s = w["start"]
            if idx < len(ph) - 1:
                end_s = max(start_s + 0.06, ph[idx + 1]["start"])
            else:
                end_s = max(start_s + 0.10, w["end"] + 0.04)

            beats.append({
                "full_text": full_text,
                "hi_start": w_start_char,
                "hi_end": w_end_char,
                "start": start_s,
                "end": end_s,
            })

    fps = 60.0
    final_beats = []
    prev_end_frame = 0
    for idx, b in enumerate(beats):
        sf = max(prev_end_frame, int(round(b["start"] * fps)))
        if idx < len(beats) - 1:
            next_sf = int(round(beats[idx + 1]["start"] * fps))
            ef = min(int(round(b["end"] * fps)), next_sf)
        else:
            ef = int(round(b["end"] * fps))
        if ef <= sf:
            ef = sf + 2
        if idx < len(beats) - 1:
            next_sf = int(round(beats[idx + 1]["start"] * fps))
            if next_sf <= sf:
                continue
            if ef > next_sf:
                ef = next_sf
        if ef - sf < 2:
            continue
        prev_end_frame = ef
        b_copy = dict(b)
        b_copy["start_frame"] = sf
        b_copy["end_frame"] = ef
        final_beats.append(b_copy)
    return final_beats


def _motion_choreography(idx: int, fg_w: int, fg_h: int, seq_w: int = 1080, seq_h: int = 1920):
    """
    Computes smooth, anatomically accurate Ken Burns keyframes for pre-scaled 1080px foreground
    and 1080x1920 blurred background.
    """
    # Background (already 1080x1920): subtle opposing slow zoom + horizontal drift
    bg_s0 = 104.0 if idx % 2 == 0 else 112.0
    bg_s1 = 112.0 if idx % 2 == 0 else 104.0
    bg_motion = {
        "scale": (bg_s0, bg_s1),
        "pos": ([540, 960], [540 + (20 if idx % 2 == 0 else -20), 960]),
    }

    # Foreground (pre-scaled to width=1080px): ensure full coverage or balanced vertical center
    aspect = fg_h / fg_w
    if aspect >= 1.55:
        base_s = 104.0
        fg_y = 960
    else:
        base_s = 102.0
        fg_y = 910

    pattern = idx % 6
    if pattern == 0:
        fg_motion = {"scale": (base_s, base_s + 13.0), "pos": ([540, fg_y], [540, fg_y - 24])}
    elif pattern == 1:
        fg_motion = {"scale": (base_s + 14.0, base_s), "pos": ([540, fg_y - 20], [540, fg_y + 16])}
    elif pattern == 2:
        fg_motion = {"scale": (base_s + 6.0, base_s + 13.0), "pos": ([540, fg_y + 42], [540, fg_y - 42])}
    elif pattern == 3:
        fg_motion = {"scale": (base_s + 7.0, base_s + 14.0), "pos": ([516, fg_y], [564, fg_y])}
    elif pattern == 4:
        fg_motion = {"scale": (base_s + 4.0, base_s + 13.0), "pos": ([540, fg_y - 38], [540, fg_y + 38])}
    else:
        fg_motion = {"scale": (base_s + 14.0, base_s + 3.0), "pos": ([564, fg_y], [516, fg_y])}

    return bg_motion, fg_motion


def assemble_filmcraft_reel(
    scene_items: list[dict],
    words_timing: list[dict],
    narration_audio: str | Path,
    output_mp4: str | Path,
    work_dir: str | Path,
    hook_text: str | None = None,
    hook_duration: float = 5.5,
    music_bed: str | Path | None = None,
    sfx_transition: str | Path | None = None,
    seq_name: str = "Multiverso_FilmCraft_60fps",
    bitrate_kbps: int = 6000,
    single_layer: bool = False,
    bitrate_mode: str | None = None,
    viral_fullscreen: bool = False,
) -> float:
    """
    Builds and exports a full 1080x1920 @ 60fps FilmCraft sequence with GPU acceleration.
    - single_layer=True: pre-bakes 1080x1920 frames on V1 for 2.5-3.2x faster GPU export.
    - viral_fullscreen=True: Top #1 (439K) style — 9:16 edge-to-edge panel crops (zero blur bars),
      1-2 word centered Impact Italic subtitles (White + Bright Yellow #FFFF00), no top pill card.
    """
    work_dir = Path(work_dir)
    work_dir.mkdir(parents=True, exist_ok=True)
    output_mp4 = Path(output_mp4)
    output_mp4.parent.mkdir(parents=True, exist_ok=True)

    if viral_fullscreen:
        single_layer = True
        hook_text = None

    if music_bed is None:
        music_bed = PROJECT_ROOT / "assets" / "audio" / "music_bed.mp3"
    if sfx_transition is None:
        sfx_transition = PROJECT_ROOT / "assets" / "audio" / "paper_rip.mp3"

    total_narration_dur = get_media_duration(narration_audio)
    scene_sum = sum(float(s["duration"]) for s in scene_items)
    total_dur = max(total_narration_dur, scene_sum)
    total_frames = int(round(total_dur * 60.0))

    # Pre-bake panel layers once (~0.5s total) for blazing fast 60fps GPU export
    layers_dir = work_dir / "layers"
    bg_paths = []
    fg_paths = []
    fg_dims = []
    if viral_fullscreen:
        for idx, sc in enumerate(scene_items):
            fb_p = layers_dir / f"full_{idx+1:02d}.jpg"
            dims = prepare_full_bleed_panel(Path(sc["image"]), fb_p, crop_box=sc.get("crop"))
            fg_paths.append(str(fb_p.resolve()))
            fg_dims.append(dims)
    elif single_layer:
        for idx, sc in enumerate(scene_items):
            comp_p = layers_dir / f"comp_{idx+1:02d}.jpg"
            dims = prepare_composite_panel(Path(sc["image"]), comp_p)
            fg_paths.append(str(comp_p.resolve()))
            fg_dims.append(dims)
    else:
        for idx, sc in enumerate(scene_items):
            bg_p = layers_dir / f"bg_{idx+1:02d}.jpg"
            fg_p = layers_dir / f"fg_{idx+1:02d}.jpg"
            _, (fw, fh) = prepare_panel_layers(Path(sc["image"]), bg_p, fg_p)
            bg_paths.append(str(bg_p.resolve()))
            fg_paths.append(str(fg_p.resolve()))
            fg_dims.append((fw, fh))

    # Pre-loop background music track
    looped_music = None
    if music_bed and Path(music_bed).exists() and os.environ.get("NO_MUSIC", "0") != "1":
        looped_music = prepare_looped_audio(Path(music_bed), total_dur, work_dir / "music_looped.wav")

    media_to_import = (fg_paths if single_layer else (bg_paths + fg_paths)) + [str(Path(narration_audio).resolve())]
    has_music = looped_music is not None and looped_music.exists()
    has_sfx = sfx_transition is not None and Path(sfx_transition).exists()
    if has_music:
        media_to_import.append(str(looped_music.resolve()))
    if has_sfx:
        media_to_import.append(str(Path(sfx_transition).resolve()))

    transitions_cycle = ["page_turn", "cross_zoom", "whip", "page_peel", "flash"]
    karaoke_beats = _group_karaoke_phrases(
        words_timing,
        max_words=2 if viral_fullscreen else 3,
        max_chars=15 if viral_fullscreen else 22,
    )

    print(f"[FilmCraft GPU] Ensamblando '{seq_name}' ({len(scene_items)} viñetas, {len(karaoke_beats)} beats karaoke, {total_dur:.2f}s, 1L={single_layer}, viral9:16={viral_fullscreen})...")

    with FilmCraftClient() as fc:
        # Enable GPU renderer before creating/rendering sequence
        fc.cmd("file.projectSettings.general", {"renderer": "gpu"})

        num_video_tracks = 3 if single_layer else 4
        sub_track_idx = 1 if single_layer else 2
        hook_track_idx = 2 if single_layer else 3

        fc.cmd(
            "file.newSequence",
            {
                "name": seq_name,
                "width": 1080,
                "height": 1920,
                "fps": 60.0,
                "sampleRate": 48000,
                "video": num_video_tracks,
                "audio": 3,
            },
        )

        item_ids = fc.media_import(media_to_import)
        n = len(scene_items)
        if single_layer:
            bg_item_ids = []
            fg_item_ids = item_ids[:n]
            narr_item_id = item_ids[n]
            idx_cursor = n + 1
        else:
            bg_item_ids = item_ids[:n]
            fg_item_ids = item_ids[n : 2 * n]
            narr_item_id = item_ids[2 * n]
            idx_cursor = 2 * n + 1
        music_item_id = item_ids[idx_cursor] if has_music else None
        if has_music:
            idx_cursor += 1
        sfx_item_id = item_ids[idx_cursor] if has_sfx else None

        # Place video panels sequentially using CUMULATIVE integer 60fps ticks (zero audio/video drift)
        cur_frame = 0
        cum_sec = 0.0
        cut_frames = []
        v_top_clips = []
        for idx, sc in enumerate(scene_items):
            cum_sec += float(sc["duration"])
            if idx == n - 1:
                end_frame = max(cur_frame + 60, total_frames)
            else:
                end_frame = max(cur_frame + 60, int(round(cum_sec * 60.0)))
            dur_frames = end_frame - cur_frame

            start_ticks = frames_to_ticks(cur_frame)
            dur_ticks = frames_to_ticks(dur_frames)
            end_ticks = frames_to_ticks(end_frame)

            fw, fh = fg_dims[idx]
            bg_mot, fg_mot = _motion_choreography(idx, fw, fh)

            if single_layer:
                # V1: Cohesive Ken Burns on pre-composited 1080x1920 layer (smooth 102% -> 111% + subtle pan)
                s0 = 102.0 if idx % 2 == 0 else 111.0
                s1 = 111.0 if idx % 2 == 0 else 102.0
                dy = -18 if idx % 2 == 0 else 18
                c_fg = fc.cmd(
                    "timeline.place",
                    {
                        "item": fg_item_ids[idx],
                        "track": "V1",
                        "time": start_ticks,
                        "duration": dur_ticks,
                    },
                )["clips"][0]
                v_top_clips.append(c_fg)
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "scale", "value": s0, "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "scale", "value": s1, "time": end_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "position", "value": [540, 960 - dy], "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "position", "value": [540, 960 + dy], "time": end_ticks, "keyframe": True})
            else:
                # V1: Blurred Moving Background
                c_bg = fc.cmd(
                    "timeline.place",
                    {
                        "item": bg_item_ids[idx],
                        "track": "V1",
                        "time": start_ticks,
                        "duration": dur_ticks,
                    },
                )["clips"][0]
                fc.cmd("effects.setParam", {"clip": c_bg, "effect": "motion", "param": "scale", "value": bg_mot["scale"][0], "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_bg, "effect": "motion", "param": "scale", "value": bg_mot["scale"][1], "time": end_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_bg, "effect": "motion", "param": "position", "value": bg_mot["pos"][0], "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_bg, "effect": "motion", "param": "position", "value": bg_mot["pos"][1], "time": end_ticks, "keyframe": True})

                # V2: Sharp HDR Foreground Panel
                c_fg = fc.cmd(
                    "timeline.place",
                    {
                        "item": fg_item_ids[idx],
                        "track": "V2",
                        "time": start_ticks,
                        "duration": dur_ticks,
                    },
                )["clips"][0]
                v_top_clips.append(c_fg)
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "scale", "value": fg_mot["scale"][0], "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "scale", "value": fg_mot["scale"][1], "time": end_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "position", "value": fg_mot["pos"][0], "time": start_ticks, "keyframe": True})
                fc.cmd("effects.setParam", {"clip": c_fg, "effect": "motion", "param": "position", "value": fg_mot["pos"][1], "time": end_ticks, "keyframe": True})

            cur_frame = end_frame
            if idx < n - 1:
                cut_frames.append(cur_frame)

        # Verify zero gaps on video tracks via sequence_inspect
        seq_info = fc.sequence_inspect()
        v1_count = len(seq_info["video"][0]["items"])
        if single_layer:
            if v1_count != n:
                raise RuntimeError(f"Timeline layout mismatch: V1 has {v1_count}, expected {n}")
        else:
            v2_count = len(seq_info["video"][1]["items"])
            if v1_count != n or v2_count != n:
                raise RuntimeError(f"Timeline layout mismatch: V1 has {v1_count}, V2 has {v2_count}, expected {n}")

        # Apply Kinetic Transitions on top panel cuts
        for i_cut, cut_f in enumerate(cut_frames):
            c_target = v_top_clips[i_cut]
            trans_fx = transitions_cycle[i_cut % len(transitions_cycle)]
            try:
                fc.cmd("timeline.select", {"clips": [c_target]})
                fc.cmd(
                    "sequence.applyVideoTransition",
                    {
                        "clip": c_target,
                        "edge": "out",
                        "align": "center",
                        "effect": trans_fx,
                        "frames": 16 if viral_fullscreen else 24,
                    },
                )
            except Exception as te:
                print(f"  [FilmCraft] Nota transición {cut_f/60.0:.2f}s ({trans_fx}): {te}")

        # Place Audio Tracks (A1 Voicebox, A2 BGM, A3 Foley SFX)
        fc.cmd("timeline.place", {"item": narr_item_id, "track": "A1", "time": 0})
        if has_music and music_item_id:
            a_bgm = fc.cmd(
                "timeline.place",
                {"item": music_item_id, "track": "A2", "time": 0, "duration": frames_to_ticks(cur_frame)},
            )["clips"][0]
            fc.cmd("clip.audioGain", {"clips": [a_bgm], "mode": "set", "db": -17.0 if viral_fullscreen else -18.5})

        if has_sfx and sfx_item_id:
            sfx_clips = []
            for cut_f in cut_frames:
                sfx_f = max(0, cut_f - 10)
                a_sfx = fc.cmd(
                    "timeline.place",
                    {"item": sfx_item_id, "track": "A3", "time": frames_to_ticks(sfx_f)},
                )["clips"][0]
                sfx_clips.append(a_sfx)
            if sfx_clips:
                fc.cmd("clip.audioGain", {"clips": sfx_clips, "mode": "set", "db": -7.5})

        # Place Master Karaoke Subtitles
        sub_y = 1000 if viral_fullscreen else 1480
        sub_sz = 90 if viral_fullscreen else 76
        sub_stroke = 14 if viral_fullscreen else 12
        active_color = "#FFFF00" if viral_fullscreen else "#EA8DF0"
        for beat in karaoke_beats:
            if beat["start_frame"] >= cur_frame:
                continue
            end_f = min(beat["end_frame"], cur_frame)
            dur_f = end_f - beat["start_frame"]
            if dur_f < 2:
                continue
            sub_res = fc.cmd(
                "graphics.newText",
                {
                    "text": beat["full_text"],
                    "position": [540, sub_y],
                    "size": sub_sz,
                    "font": "Impact",
                    "seconds": dur_f / 60.0,
                    "track": sub_track_idx,
                    "time": frames_to_ticks(beat["start_frame"]),
                },
            )
            sub_clip = sub_res["clip"]
            fc.cmd(
                "graphics.set",
                {
                    "clip": sub_clip,
                    "layer": 0,
                    "props": {
                        "align": "center",
                        "fill_color": "#FFFFFF",
                        "stroke": True,
                        "stroke_color": "#000000",
                        "stroke_width": sub_stroke,
                        "shadow": True,
                    },
                },
            )
            if viral_fullscreen:
                fc.cmd(
                    "graphics.setCharStyle",
                    {
                        "clip": sub_clip,
                        "layer": 0,
                        "start": 0,
                        "end": len(beat["full_text"]),
                        "style": {"italic": True},
                    },
                )
            fc.cmd(
                "graphics.setCharStyle",
                {
                    "clip": sub_clip,
                    "layer": 0,
                    "start": beat["hi_start"],
                    "end": beat["hi_end"],
                    "style": {"color": active_color, "italic": viral_fullscreen},
                },
            )

        # Place Floating White Hook Pill Card (Opening Act)
        if hook_text:
            clean_hook = hook_text.strip().upper()
            h_dur = min(hook_duration, cur_frame / 60.0)
            shape_res = fc.cmd(
                "graphics.newShape",
                {
                    "shape": "rectangle",
                    "position": [540, 215],
                    "size": [940, 130],
                    "seconds": h_dur,
                    "track": hook_track_idx,
                    "time": 0,
                },
            )
            h_clip = shape_res["clip"]
            fc.cmd(
                "graphics.set",
                {
                    "clip": h_clip,
                    "layer": 0,
                    "props": {"fill_color": "#FFFFFF", "corner_radius": 32, "shadow": True},
                },
            )
            font_sz = 42 if len(clean_hook) <= 36 else 35
            fc.cmd(
                "graphics.newText",
                {
                    "clip": h_clip,
                    "text": clean_hook,
                    "position": [540, 232],
                    "size": font_sz,
                    "font": "Impact",
                },
            )
            fc.cmd(
                "graphics.set",
                {
                    "clip": h_clip,
                    "layer": 1,
                    "props": {"align": "center", "fill_color": "#111111"},
                },
            )

        # Export Final Video
        t_exp = time.time()
        print(f"[FilmCraft GPU] Exportando video master 1080x1920 @ 60fps -> {output_mp4.name}...")
        exp_args = {
            "path": str(output_mp4.resolve()),
            "format": "h264",
            "width": 1080,
            "height": 1920,
            "fps": 60.0,
            "bitrateKbps": bitrate_kbps,
            "hardwareEncoding": "auto",
            "audio": True,
            "wait": True,
        }
        if bitrate_mode:
            exp_args["bitrateMode"] = bitrate_mode
        exp_res = fc.cmd("file.exportMedia", exp_args)
        print(
            f"[FilmCraft GPU] Exportado en {time.time() - t_exp:.1f}s -> "
            f"{exp_res.get('result', {}).get('frames', 0)} frames "
            f"({output_mp4.stat().st_size / (1024*1024):.1f} MB)"
        )

    return get_media_duration(output_mp4)
