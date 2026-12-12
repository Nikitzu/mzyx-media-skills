"""Write a 3D LUT (.cube) that maps HDR (PQ or HLG) to SDR BT.709 for ffmpeg's lut3d.

Homebrew ffmpeg has no zscale, so this stands in for
zscale=t=linear,tonemap=hable,zscale=t=bt709. It converts the transfer curve only,
like that chain: a BT.2020 to 709 gamut matrix oversaturated real DJI footage.

uv run --with numpy python hdr-to-sdr-lut.py --transfer pq --peak 1000 out.cube
"""
import argparse
import numpy as np

def pq_to_nits(e):
    m1, m2, c1, c2, c3 = 0.1593017578125, 78.84375, 0.8359375, 18.8515625, 18.6875
    p = np.power(np.clip(e, 0, 1), 1 / m2)
    return 10000 * np.power(np.maximum(p - c1, 0) / (c2 - c3 * p), 1 / m1)

def hlg_to_nits(e, peak):
    a, b, c = 0.17883277, 0.28466892, 0.55991073
    e = np.clip(e, 0, 1)
    scene = np.where(e <= 0.5, e * e / 3, (np.exp((e - c) / a) + b) / 12)
    return peak * np.power(scene, 1.2)

def hable(x):
    a, b, c, d, e, f = 0.15, 0.50, 0.10, 0.20, 0.02, 0.30
    return (x * (a * x + c * b) + d * e) / (x * (a * x + b) + d * f) - e / f

def bt709_oetf(l):
    l = np.clip(l, 0, 1)
    return np.where(l < 0.018, 4.5 * l, 1.099 * np.power(l, 0.45) - 0.099)

ap = argparse.ArgumentParser()
ap.add_argument("--transfer", choices=["pq", "hlg"], required=True)
ap.add_argument("--peak", type=float, default=1000, help="mastering peak in nits")
ap.add_argument("--size", type=int, default=33)
ap.add_argument("out")
args = ap.parse_args()

n = args.size
grid = np.linspace(0, 1, n)
nits = pq_to_nits(grid) if args.transfer == "pq" else hlg_to_nits(grid, args.peak)
x = nits / 100
y = bt709_oetf(hable(x) / hable(args.peak / 100))
with open(args.out, "w") as f:
    f.write(f"LUT_3D_SIZE {n}\n")
    for bi in range(n):
        for gi in range(n):
            for ri in range(n):
                f.write(f"{y[ri]:.6f} {y[gi]:.6f} {y[bi]:.6f}\n")
print(f"{args.out}: {args.transfer} peak {args.peak:g} nits, 203 nits -> {float(bt709_oetf(hable(np.array(2.03)) / hable(args.peak / 100))):.3f}")
