import time
import threading
from PIL import Image, ImageSequence, ImageEnhance, ImageFilter
from rich.live import Live
from rich_pixels import Pixels
from rich.console import Console
from rich.text import Text
from rich.panel import Panel
from otherAgent import __app_name__
import datetime
import secrets
import os
import typer

console = Console()

def check_file_not_exists(variabel):
    if not variabel.exists():   
        console.print(
            Panel(
                Text("Please run otherAgent setup first"),
                title="Error",
                border_style="red",
                expand=False,
                padding=(1, 2)
            )
        )
        raise typer.Exit()

def enhance(img):
    r, g, b, a = img.split()
    rgb = Image.merge("RGB", (r, g, b))
    rgb = ImageEnhance.Contrast(rgb).enhance(1.3)
    rgb = ImageEnhance.Color(rgb).enhance(1.2)
    rgb = rgb.filter(ImageFilter.UnsharpMask(radius=1, percent=150))
    r, g, b = rgb.split()
    return Image.merge("RGBA", (r, g, b, a))

def prepare_frames(path="loading.gif", width=32, batas_putih=245):
    gif = Image.open(path)

    raw = []
    for f in ImageSequence.Iterator(gif):
        img = f.convert("RGBA")
        img.putdata([
            (r, g, b, 0) if r > batas_putih and g > batas_putih and b > batas_putih else (r, g, b, a)
            for r, g, b, a in img.getdata()
        ])
        raw.append(img)

    boxes = [i.getchannel("A").getbbox() for i in raw]
    boxes = [b for b in boxes if b]
    box = (
        min(b[0] for b in boxes), min(b[1] for b in boxes),
        max(b[2] for b in boxes), max(b[3] for b in boxes),
    )
    raw = [i.crop(box) for i in raw]

    w, h = raw[0].size
    raw = [i.crop((0, 0, w, h)) for i in raw]

    w, h = raw[0].size
    height = round(width * h / w)

    return [
        Pixels.from_image(i.resize((width, height), Image.LANCZOS))
        for i in raw
    ]

def loading(frames, function, *args):
    res = {}

    def generate():
        try:
            res["data"] = function(*args)
        except Exception as e:
            res["error"] = e

    t = threading.Thread(target=generate, daemon=True)
    t.start()

    i = 0
    with Live(console=console, refresh_per_second=15, transient=True) as live:
        while t.is_alive():
            live.update(frames[i % len(frames)])
            time.sleep(0.08)
            i += 1

    t.join()

    if "error" in res:
        raise res["error"]
    return res["data"]

def create_session():
    ts = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
    session_id = f"ses_{ts}_{secrets.token_hex(3)}"

    return {
        session_id: {
            "directory": os.getcwd(),
            "created_at": ts,
            "updated_at": ts,
            "Title": None,
            "summary": "",
            "summary_up_to": 0, 
            "messages": []
        }
    }
