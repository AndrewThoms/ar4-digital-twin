"""Measure permitted manufacturer gripper STEP references."""

from pathlib import Path
import json

import FreeCAD as App
import Part

root = Path("/work/.home/gripper-reference")

files = sorted(
    p for p in root.rglob("*")
    if p.suffix.lower() in (".step", ".stp")
)

assert files, "No STEP files found."

results = []

for path in files:

    print("\n" + "=" * 65)
    print("FILE:", path.name)

    try:
        shape = Part.read(str(path))
        bb = shape.BoundBox

        result = {
            "file": str(path.relative_to(root)),
            "valid": shape.isValid(),
            "solids": len(shape.Solids),
            "volume_mm3": shape.Volume,
            "size_mm": [
                bb.XLength,
                bb.YLength,
                bb.ZLength,
            ],
            "bounds_mm": [
                bb.XMin, bb.XMax,
                bb.YMin, bb.YMax,
                bb.ZMin, bb.ZMax,
            ],
            "cylindrical_surfaces": [],
        }

        for face in shape.Faces:

            surface = face.Surface

            if isinstance(surface, Part.Cylinder):

                axis = surface.Axis
                center = surface.Center

                result["cylindrical_surfaces"].append({
                    "diameter_mm": round(
                        2 * surface.Radius, 6
                    ),
                    "axis": [
                        axis.x, axis.y, axis.z
                    ],
                    "center_mm": [
                        center.x, center.y, center.z
                    ],
                })

        results.append(result)

        print("Valid:", result["valid"])
        print("Solids:", result["solids"])

        print(
            "Volume:",
            round(result["volume_mm3"], 3)
        )

        print(
            "Dimensions:",
            [round(v, 4) for v in result["size_mm"]]
        )

        diameters = sorted(set(
            s["diameter_mm"]
            for s in result["cylindrical_surfaces"]
        ))

        print("Cylinder diameters:", diameters)

    except Exception as exc:

        print("ERROR:", exc)

output = Path(
    "/work/agent/gripper_reference_measurements.json"
)

output.write_text(
    json.dumps(results, indent=2)
)

print("\n" + "=" * 65)
print("STEP files found:", len(files))
print("Successfully measured:", len(results))
print("Measurements saved:", output)

assert len(results) == len(files)
