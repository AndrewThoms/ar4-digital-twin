from pathlib import Path
import FreeCAD as App
import Part

root = Path("/work/.home/gripper-reference")

def load(name):
    path = next(root.rglob(name + ".STEP"))
    return Part.read(str(path))

carriage = load("AR4_SG1_carriage")

for name in ["AR4_SG1_jaw1", "AR4_SG1_jaw2"]:

    original = load(name)

    for angle in [0, 180]:

        jaw = original.copy()

        jaw.rotate(
            App.Vector(0, 0, 0),
            App.Vector(0, 0, 1),
            angle
        )

        if angle == 0:
            y = -15.475
        else:
            y = 9.675

        jaw.translate(App.Vector(0, y, 9.175))

        clear = []

        for i in range(-60, 61):

            x = i * 0.5

            moved = jaw.copy()
            moved.translate(App.Vector(x, 0, 0))

            bounds = moved.BoundBox

            if bounds.XMin < -36 or bounds.XMax > 36:
                continue

            overlap = carriage.common(moved).Volume

            if overlap < 0.01:
                clear.append(x)

        print("\nJaw:", name)
        print("Rotation:", angle)
        print("Clear positions:", clear)

        if clear:
            print("Minimum X:", min(clear))
            print("Maximum X:", max(clear))
            print("Candidate span:", max(clear)-min(clear))
