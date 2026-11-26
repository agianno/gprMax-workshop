"""Plot one or more merged antenna B-scans side by side.

Usage:
    python tools/plot_antenna_bscan.py good_merged.h5 [bad_merged.h5 ...]
                                       [--component Ey] [--rx 1]
                                       [--remove-mean] [--save figure.png]

By default the data are plotted as they are: no processing, no gain. With
--remove-mean the mean trace is subtracted from every trace, which removes
the direct signal between transmitter and receiver. On a short scan the mean
also contains part of the target response, so use it with care.
"""

import argparse
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np

p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
p.add_argument("files", nargs="+")
p.add_argument("--component", default="Ey")
p.add_argument("--rx", type=int, default=1)
p.add_argument("--remove-mean", action="store_true")
p.add_argument("--save", default=None)
args = p.parse_args()

fig, axes = plt.subplots(1, len(args.files), figsize=(6 * len(args.files), 5), sharey=True, squeeze=False)
for ax, fn in zip(axes[0], args.files):
    with h5py.File(fn, "r") as f:
        data = f[f"rxs/rx{args.rx}/{args.component}"][...]
        dt = f.attrs["dt"]
    if args.remove_mean:
        data = data - data.mean(axis=1, keepdims=True)
    limit = np.abs(data).max()
    ax.imshow(
        data,
        aspect="auto",
        cmap="seismic",
        vmin=-limit,
        vmax=limit,
        extent=[0, data.shape[1], data.shape[0] * dt * 1e9, 0],
    )
    ax.set_title(Path(fn).stem, fontsize=9)
    ax.set_xlabel("Trace number")
axes[0][0].set_ylabel("Time [ns]")
fig.tight_layout()
if args.save:
    fig.savefig(args.save, dpi=150)
    print(f"Saved {args.save}")
else:
    plt.show()
