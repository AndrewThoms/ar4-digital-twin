from pathlib import Path
import FreeCAD
import Part

root = Path("/work/.home/gripper-reference")

for name in ["AR4_SG1_carriage", "AR4_SG1_center_bar"]:
    shape = Part.read(str(next(root.rglob(name + ".STEP"))))

    print("\nComponent:", name)

    for face in shape.Faces:
        s = face.Surface

        if isinstance(s, Part.Cylinder):
            if abs(s.Axis.z) > 0.99:
                if abs(abs(s.Center.x) - 33) < 0.1:
                    print(
                        "Diameter:", round(2*s.Radius, 4),
                        "Center:", s.Center,
                        "Z bounds:",
                        face.BoundBox.ZMin,
                        face.BoundBox.ZMax
                    )
