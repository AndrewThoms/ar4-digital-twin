from pathlib import Path
import FreeCAD as App
import Part

root = Path("/work/.home/gripper-reference")

def load(name):
    return Part.read(str(next(root.rglob(name + ".STEP"))))

carriage = load("AR4_SG1_carriage")
bar = load("AR4_SG1_center_bar")
jaw1 = load("AR4_SG1_jaw1")
jaw2 = load("AR4_SG1_jaw2")

bar.translate(App.Vector(0, -2.9, 12.332103917))

jaw1.translate(App.Vector(0, -15.475, 9.175))

jaw2.rotate(App.Vector(), App.Vector(0, 0, 1), 180)
jaw2.translate(App.Vector(0, 9.675, 9.175))

print("Bar-carriage overlap:", bar.common(carriage).Volume)

for q in [0, 7.25, 14.5]:

    a = jaw1.copy()
    b = jaw2.copy()

    a.translate(App.Vector(-q, 0, 0))
    b.translate(App.Vector(q, 0, 0))

    print("\nTravel:", q)
    print("Jaw1-bar overlap:", a.common(bar).Volume)
    print("Jaw2-bar overlap:", b.common(bar).Volume)
    print("Jaw1-carriage overlap:", a.common(carriage).Volume)
    print("Jaw2-carriage overlap:", b.common(carriage).Volume)
    print("Jaw1-jaw2 overlap:", a.common(b).Volume)
    print("Jaw separation:", a.distToShape(b)[0])
