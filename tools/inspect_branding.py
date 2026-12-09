"""Inspect the newly added Hawadeet Business branding assets."""

from pathlib import Path
from PIL import Image

def inspect():
    p = Path("media/branding/Final Logo - No background.png")
    if p.exists():
        im = Image.open(p)
        print("Transparent Logo Size:", im.size, "Mode:", im.mode)
    
    p2 = Path("media/branding/Final Logo.png")
    if p2.exists():
        im2 = Image.open(p2)
        print("Full Logo Size:", im2.size, "Mode:", im2.mode)

    p3 = Path("media/branding/Cover photo.png")
    if p3.exists():
        im3 = Image.open(p3)
        print("Cover Photo Size:", im3.size, "Mode:", im3.mode)

if __name__ == "__main__":
    inspect()

