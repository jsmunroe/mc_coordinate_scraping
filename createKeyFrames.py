import csv
import DaVinciResolveScript as dvr

# -----------------------------
# CONFIG
# -----------------------------
CSV_PATH = r"coords.2025-03-08 20-30-18.csv"  # path to CSV file
TRANSFORM_NAME = "Transform1"
FPS = 30                 # timeline FPS
PER_SECOND = True        # one CSV row per second

# -----------------------------
# CONNECT TO FUSION
# -----------------------------
resolve = dvr.scriptapp("Resolve")
fusion = resolve.Fusion()
comp = fusion.GetCurrentComp()

if not comp:
    raise RuntimeError("No Fusion composition open")

# -----------------------------
# FIND TRANSFORM NODE
# -----------------------------
transform = comp.FindTool(TRANSFORM_NAME)
if not transform:
    raise RuntimeError(f"Transform '{TRANSFORM_NAME}' not found")

# -----------------------------
# READ CSV
# -----------------------------
with open(CSV_PATH, newline="") as f:
    rows = list(csv.DictReader(f))

# -----------------------------
# WRITE KEYFRAMES
# -----------------------------
transform.Center = comp.Path()
for i, row in enumerate(rows):
    frame = 216221 + i * FPS if PER_SECOND else i

    x = float(row["X"])
    y = float(row["Z"])

    # Move playhead
    comp.SetAttrs({"COMPN_CurrentTime": frame})

    # Set Center (this creates a keyframe)
    transform.Center[frame] = [x, y]
    #transform.SetInput("Center", {"X": x, "Y": y})

print("✔ Transform Center keyframes written")
