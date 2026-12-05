from pathlib import Path
import FreeCAD as App
import Part

root = Path("/work/.home/gripper-reference")

def load(name):
    return Part.read(str(next(root.rglob(name + ".STEP"))))

carriage = load("AR4_SG1_carriage")
jaw1 = load("AR4_SG1_jaw1")
jaw2 = load("AR4_SG1_jaw2")

jaw1.translate(App.Vector(0, -15.475, 9.175))

jaw2.rotate(
    App.Vector(0, 0, 0),
    App.Vector(0, 0, 1),
    180
)
jaw2.translate(App.Vector(0, 9.675, 9.175))

print("Travel | Jaw1 overlap | Jaw2 overlap | Mutual overlap")

clear = []

for i in range(31):
    q = i * 0.5

    a = jaw1.copy()
    b = jaw2.copy()

    a.translate(App.Vector(-q, 0, 0))
    b.translate(App.Vector(q, 0, 0))

    v1 = carriage.common(a).Volume
    v2 = carriage.common(b).Volume
    v3 = a.common(b).Volume

    print(f"{q:5.1f} | {v1:12.4f} | {v2:12.4f} | {v3:12.4f}")

    if max(v1, v2, v3) < 0.01:
        clear.append(q)

print("Collision-free positions:", clear)
