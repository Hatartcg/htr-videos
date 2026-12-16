# crop the card out of each official wallpaper for ep48 (written to fetch/, not committed)
from PIL import Image
import os
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../fetch/")
for n in ["lucario", "absol", "garchomp", "glimmora"]:
    Image.open(R + f"n48_{n}.jpg").crop((622, 72, 1298, 1018)).save(R + f"n48_gen_{n}_card.png")
