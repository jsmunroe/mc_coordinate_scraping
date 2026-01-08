import cv2
import numpy as np
import glob
import csv
import os
import re

# -----------------------------
# CONFIGURATION
# -----------------------------
frames_folder = "frames"          # Folder with your cropped frames
templates_folder = "templates"    # Folder with digit templates
output_csv = "coords.csv"

# Digits / symbols to recognize
symbols = ['0','1','2','3','4','5','6','7','8','9','-',',']

# Threshold for template matching (tune if necessary)
match_threshold = 0.05

# -----------------------------
# LOAD TEMPLATES
# -----------------------------
templates = {}
for s in symbols:
    path = os.path.join(templates_folder, f"{s}.png")
    img = cv2.imread(path, cv2.IMREAD_GRAYSCALE)
    if img is None:
        raise Exception(f"Template {s}.png not found in {templates_folder}")
    _, img = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    templates[s] = img

# -----------------------------
# HELPER FUNCTION
# -----------------------------
def recognize_number(img):
    """
    Recognizes a number string from a cropped image using template matching.
    img: grayscale, binary image
    """
    # Threshold image to binary
    _, img_bin = cv2.threshold(img, 127, 255, cv2.THRESH_BINARY)
    
    # Split into digits (assuming monospaced font)
    # Detect contours to get each digit
    contours, _ = cv2.findContours(img_bin, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    
    # Sort contours left to right
    contours = sorted(contours, key=lambda c: cv2.boundingRect(c)[0])
    
    number = ""
    for c in [0, 30, 60, 90, 120, 150, 180, 210, 240, 269, 299, 329, 359]:
        x = c
        w = 29
        digit_img = img_bin[:, x:x+w]

        best_score = float('-inf')
        best_symbol = None
        for s, tpl in templates.items():
            res = cv2.matchTemplate(digit_img, tpl, cv2.TM_CCOEFF_NORMED)
            score = res.max()
            if score > best_score:
                best_score = score
                best_symbol = s

        if best_symbol is not None:
            number += best_symbol
    return number

# -----------------------------
# PROCESS FRAMES
# -----------------------------
frame_files = sorted(glob.glob(os.path.join(frames_folder, "*.png")))
last_coords = [2403,86,-4805]  # Default starting coords

with open(output_csv, "w", newline="") as f:
    writer = csv.writer(f)
    writer.writerow(["Time", "X", "Y", "Z"])

    for t, frame_file in enumerate(frame_files):
        img = cv2.imread(frame_file, cv2.IMREAD_GRAYSCALE)
        if img is None:
            continue

        # Assume X, Y, Z are separated by commas; split horizontally
        # You may need to adjust these crop numbers depending on your HUD
        width = img.shape[1]
        digit_width = width // 13  # 13 characters
        coordsText = recognize_number(img)

        try:
            match = re.match(r'(-?[0-9]+),(-?[-0-9]+),(-?[0-9]+)', coordsText)
            
            # Carry forward last known coords if needed
            if match is None:
                coords = last_coords
            else:
                coords = [int(match.group(1)), int(match.group(2)), int(match.group(3))]
                last_coords = coords
        except ValueError:
            coords = last_coords

        writer.writerow([t, *coords])
        print(f"Processed {t+1}/{len(frame_files)}", end="\r")

print("\nDone! CSV written to", output_csv)
