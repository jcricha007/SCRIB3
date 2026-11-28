"""Exercise the installed bundle with temporary artwork and machine settings."""

from pathlib import Path
from tempfile import TemporaryDirectory
from threading import Event
import tkinter as tk

from PIL import Image, ImageDraw

from scrib3 import branding, presets
from scrib3.app import Studio
from scrib3.lettering import lettering
from scrib3.raster import trace_image
from scrib3.route_compare import run_vpype
from scrib3.vector_io import read_drawing, write_drawing


def main():
    with TemporaryDirectory(prefix="SCRIB3 check ") as folder:
        root = tk.Tk()
        root.withdraw()
        try:
            branding.set_window_icon(root)
            splash = branding.show_splash(root)
            assert splash is not None, "Splash artwork did not load"
            studio = Studio(root, Path(folder) / "preset.json")
            splash.destroy()
            root.deiconify()
            studio.show_board()
            root.update()
            assert root.winfo_viewable() and studio.board_window.winfo_viewable()
            assert studio.source and studio.board_editor.board.marks and presets.builtin()

            target = Path(folder) / "lettering.dxf"
            write_drawing(target, lettering("SCRIB3"), studio.sheet)
            assert read_drawing(target), "DXF round trip returned no strokes"
            image = Image.new("RGB", (16, 16), "white")
            ImageDraw.Draw(image).line((2, 8, 13, 8), fill="black")
            strokes, _ = trace_image(image)
            assert strokes, "Raster trace returned no strokes"

            sample = (((90, 0), (100, 0)), ((0, 0), (10, 0)), ((50, 0), (60, 0)))
            assert run_vpype(sample, (0, 0), Event()).improved, "Route worker failed"
            studio.shutdown()
        finally:
            root.destroy()
    print("SCRIB3 bundle check passed", flush=True)
