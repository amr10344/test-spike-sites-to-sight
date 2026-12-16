"""Paper Figure 4: notebook 14's fig3ab (repeats) above notebook B's B1 (fine detail), labelled C and D. Writes figures/fig4_history.png."""
from pathlib import Path

from PIL import Image, ImageDraw, ImageFont

figures = Path(__file__).resolve().parent.parent / "figures"
top = Image.open(figures / "fig3ab.png").convert("RGB")
bottom = Image.open(figures / "B1.png").convert("RGB")
width, gap = top.width, 20
bottom = bottom.resize((width, round(bottom.height * width / bottom.width)), Image.LANCZOS)
out = Image.new("RGB", (width, top.height + gap + bottom.height), "white")
out.paste(top, (0, 0))
out.paste(bottom, (0, top.height + gap))
draw, font = ImageDraw.Draw(out), ImageFont.load_default(size=30)
draw.text((8, top.height + 14), "C", fill="black", font=font)
draw.text((width // 2 + 4, top.height + 14), "D", fill="black", font=font)
out.save(figures / "fig4_history.png", dpi=(200, 200))
