"""Capture a silent preview of the English invoice example and AgentServeSim.

Build MSRA26.html first. Run this file with Python Playwright, Chromium and
FFmpeg installed. BROWSER_BIN can point to an existing Chromium executable.
"""
import os
import subprocess
import tempfile
from pathlib import Path

from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parent
# Find scenes by their actual role or title. Inserting a context scene before
# a method changes its numerical offsets without changing its decisions.
SHOTS = [
    ("One request", "first", 0),
    ("One request", "What can Alice", 0),
    ("One request", "The server can serve Bob", 0),
    ("One request", "output", 0),
    ("One request", "Keep or evict", 1),
    ("One request", "The database returns", 1),
    ("One request", "output", 1),
    ("One request", "compare", 1),
    ("AgentServeSim", "first", 0),
    ("AgentServeSim", "Set the protection deadline", 0),
    ("AgentServeSim", "Reclaim space", 0),
    ("AgentServeSim", "Reclaim space", 1),
    ("AgentServeSim", "Prepare the second call", 1),
    ("AgentServeSim", "compare", 1),
]


def make_preview():
    with tempfile.TemporaryDirectory() as tmp, sync_playwright() as p:
        opts = {"headless": True}
        if os.getenv("BROWSER_BIN"):
            opts.update(executable_path=os.environ["BROWSER_BIN"],
                        args=["--single-process", "--no-zygote", "--disable-gpu"])
        browser = p.chromium.launch(**opts)
        page = browser.new_page(viewport={"width": 1280, "height": 720}, reduced_motion="reduce")
        errors = []
        page.on("pageerror", lambda e: errors.append(str(e)))
        page.goto((ROOT / "MSRA26.html").as_uri())
        page.wait_for_selector("#film", state="visible")
        page.evaluate("document.fonts.ready")
        for n, shot in enumerate(SHOTS):
            page.evaluate("""([key, target, preset]) => {
                const c = lesson.chapters.find(chapter => chapter.key === key);
                if (!c) throw Error("Unknown lecture topic " + key);
                const step = target === "first" ? 0 : c.scenes.findIndex(
                    s => s.kind === target || s.name.startsWith(target)
                );
                if (step < 0) throw Error("Unknown scene " + target + " for " + key);
                lesson.jump(c.id, step);
                if (!c.m?.v[preset]) throw Error("Missing preset for " + key);
                lesson.changeInputs(c.m.v[preset], preset, step);
            }""", shot)
            assert page.locator("#ccband").inner_text().strip()
            page.screenshot(path=str(Path(tmp) / f"{n:02}.png"), animations="disabled")
        browser.close()
        assert not errors, errors
        subprocess.run([
            "ffmpeg", "-loglevel", "error", "-y", "-framerate", "1/4",
            "-i", str(Path(tmp) / "%02d.png"), "-vf",
            "scale=960:-1:flags=lanczos,split[x][z];[x]palettegen=stats_mode=diff[p];"
            "[z][p]paletteuse=dither=none", "-loop", "0", str(ROOT / "preview.gif")
        ], check=True)


if __name__ == "__main__":
    make_preview()
