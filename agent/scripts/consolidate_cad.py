"""Promote selected CAD prototypes to final link filenames."""

from pathlib import Path
import shutil

repo = Path(__file__).resolve().parents[2]
cad = repo / "cad"
prototypes = cad / "prototypes"

selected = {
    0: "link-0-prototype",
    1: "link-1-prototype",
    2: "link-2-assembly-prototype",
    3: "link-3-revised-prototype",
    4: "link-4-revised-prototype",
    5: "link-5-prototype",
    6: "link-6-prototype",
}

# Verify all source files before copying.
for name in selected.values():
    for extension in (".FCStd", ".stl"):
        source = prototypes / (name + extension)
        assert source.is_file(), source
        assert source.stat().st_size > 0, source

for link, name in selected.items():

    for extension in (".FCStd", ".stl"):

        source = prototypes / (name + extension)
        destination = cad / f"link-{link}{extension}"

        shutil.copy2(source, destination)

        print(
            source.name,
            "->",
            destination.name
        )

print("\nSUCCESS: Seven structural CAD links consolidated.")
