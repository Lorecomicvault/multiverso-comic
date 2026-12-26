import argparse
import json
import subprocess
from pathlib import Path
from PIL import Image, ImageDraw

q = Path("scheduled_queue")
parser = argparse.ArgumentParser()
parser.add_argument("--start", type=int, default=91)
parser.add_argument("--end", type=int, default=100)
args = parser.parse_args()

dirs = sorted(
    [
        d
        for d in q.glob("*_fc_*")
        if d.is_dir()
        and (d / "video.mp4").exists()
        and (d / "metadata.json").exists()
        and d.name[:3].isdigit()
        and args.start <= int(d.name[:3]) <= args.end
    ]
)

print(f"Encontrados {len(dirs)} slots FilmCraft Lote 9 ({args.start}-{args.end}):")
frames0 = []
frames_mid = []
for d in dirs:
    mp4 = d / "video.mp4"
    probe = json.loads(
        subprocess.check_output(
            [
                "ffprobe",
                "-v",
                "error",
                "-show_entries",
                "stream=codec_name,width,height,r_frame_rate,sample_rate",
                "-show_entries",
                "format=duration,size",
                "-of",
                "json",
                str(mp4),
            ],
            text=True,
        )
    )
    vs = [s for s in probe["streams"] if "width" in s][0]
    aus = [s for s in probe["streams"] if "sample_rate" in s]
    aud_info = f"{aus[0]['codec_name']} {aus[0]['sample_rate']}Hz" if aus else "NO_AUDIO"
    dur = float(probe["format"]["duration"])
    sz = int(probe["format"]["size"]) / (1024 * 1024)
    print(f"  {d.name:<50s} | {vs['width']}x{vs['height']} {vs['r_frame_rate']}fps | {aud_info} | {dur:.2f}s | {sz:.1f}MB")

    f0 = Path(f"output/tmp_{d.name[:6]}_0.jpg")
    fm = Path(f"output/tmp_{d.name[:6]}_m.jpg")
    f0.parent.mkdir(parents=True, exist_ok=True)
    subprocess.run(["ffmpeg", "-y", "-ss", "0.25", "-i", str(mp4), "-vframes", "1", str(f0)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    subprocess.run(["ffmpeg", "-y", "-ss", f"{dur/2:.2f}", "-i", str(mp4), "-vframes", "1", str(fm)], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    frames0.append((d.name[:24], f0))
    frames_mid.append((d.name[:24], fm))


def sheet(items, out_path):
    cols = 5
    rows = max(1, (len(items) + cols - 1) // cols)
    W, H = 260, 462
    canvas = Image.new("RGB", (cols * W, rows * H), (18, 18, 22))
    draw = ImageDraw.Draw(canvas)
    for i, (lbl, fp) in enumerate(items):
        if fp.exists():
            with Image.open(fp) as im:
                im = im.resize((W - 8, H - 24))
                canvas.paste(im, ((i % cols) * W + 4, (i // cols) * H + 20))
            draw.text(((i % cols) * W + 6, (i // cols) * H + 3), lbl, fill=(255, 220, 60))
            fp.unlink(missing_ok=True)
    canvas.save(out_path, "JPEG", quality=88)


sheet(frames0, f"output/audit_lote9_{args.start}_{args.end}_frame0.jpg")
sheet(frames_mid, f"output/audit_lote9_{args.start}_{args.end}_mid.jpg")
print(f"Saved output/audit_lote9_{args.start}_{args.end}_frame0.jpg & output/audit_lote9_{args.start}_{args.end}_mid.jpg")
