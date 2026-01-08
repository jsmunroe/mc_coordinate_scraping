import csv, glob, re
from PIL import Image
import pytesseract

pytesseract.pytesseract.tesseract_cmd = r"C:\Program Files\Tesseract-OCR\tesseract.exe"

pattern = re.compile(r'^-?\d+,\s*-?\d+,\s*-?\d+$')

files = sorted(glob.glob("frames/*.png"))
last = None

with open("coords.csv", "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Time", "Coords"])

    for t, file in enumerate(files):
        img = Image.open(file)

        img = Image.open("frames/frame_0001.png")
        img = img.resize((img.width*4, img.height*4), Image.NEAREST)

        text = pytesseract.image_to_string(
            img,
            config=(
                "--psm 7 "
                "-l eng "
                "-c tessedit_char_whitelist=0123456789,- "
                "-c classify_bln_numeric_mode=1 "
                "-c load_system_dawg=0 "
                "-c load_freq_dawg=0 "
            )
        ).strip()

        if pattern.match(text):
            last = text
            writer.writerow([t, text])
        elif last:
            writer.writerow([t, last])

        print(f"{t+1}/{len(files)}", end="\r")

print("\nDone.")
