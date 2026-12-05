"""Calculate AR4 assembly frames at zero joint positions."""

from twin_tools import dh
import numpy as np

rows = [
    dh.row(f"joints/j{n}.md")
    for n in range(1, 7)
]

q = [0.0] * 6

frames = dh.frames(rows, q)

np.set_printoptions(
    precision=5,
    suppress=True
)

print("=== LINK PLACEMENTS ===")

for n, frame in enumerate(frames):

    print(f"\nLink {n}")
    print("Position (mm):", frame[:3, 3] * 1000)
    print("Rotation:")
    print(frame[:3, :3])

print("\n=== JOINT AXES ===")

for n, (origin, axis) in enumerate(
    dh.axes(frames), start=1
):

    print(f"\nJ{n}")
    print("Origin (mm):", origin * 1000)
    print("Axis:", axis)

print("\nSUCCESS: Seven DH frames calculated.")
