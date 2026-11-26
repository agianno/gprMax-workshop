"""Overlay A-scans from several gprMax output files.

Usage:
    python tools/compare_ascans.py a.h5 b.h5 [c.h5 ...] [--component Ez]
                                   [--rx 1] [--normalise] [--tmax 4e-9]
                                   [--save figure.png]

Each trace is read from /rxs/rx<N>/<component> and plotted against its own
time axis (the 'dt' attribute of the file), so files with different time
steps can be compared. To pick a different receiver for one file, add
":N" to its name, e.g.  s3_gssi1500_freespace.h5:2
"""

import argparse
from pathlib import Path

import h5py
import matplotlib.pyplot as plt
import numpy as np


def read_trace(filename, component="Ez", rx=1):
    """Returns (time in s, trace) for one receiver of one output file."""
    with h5py.File(filename, "r") as f:
        dt = f.attrs["dt"]
        data = f[f"rxs/rx{rx}/{component}"][...]
    if data.ndim > 1:  # merged B-scan file: take the first trace
        data = data[:, 0]
    return np.arange(data.size) * dt, data


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("files", nargs="+")
    p.add_argument("--component", default="Ez")
    p.add_argument("--rx", type=int, default=1)
    p.add_argument("--normalise", action="store_true", help="scale each trace to unit peak")
    p.add_argument("--tmax", type=float, default=None, help="upper time limit in seconds")
    p.add_argument("--save", default=None, help="write the figure to this file instead of showing it")
    args = p.parse_args()

    fig, ax = plt.subplots(figsize=(9, 4.5))
    for fn in args.files:
        rx = args.rx
        if ":" in fn and fn.rsplit(":", 1)[1].isdigit():  # per-file receiver number
            fn, rx = fn.rsplit(":", 1)[0], int(fn.rsplit(":", 1)[1])
        t, d = read_trace(fn, args.component, rx)
        if args.normalise:
            d = d / np.max(np.abs(d))
        ax.plot(t * 1e9, d, label=Path(fn).stem, lw=1.4)
    ax.set_xlabel("Time [ns]")
    ax.set_ylabel(f"{args.component}" + (" (normalised)" if args.normalise else " [V/m]"))
    if args.tmax:
        ax.set_xlim(0, args.tmax * 1e9)
    ax.grid(alpha=0.3)
    ax.legend(fontsize=8)
    fig.tight_layout()
    if args.save:
        fig.savefig(args.save, dpi=150)
        print(f"Saved {args.save}")
    else:
        plt.show()


if __name__ == "__main__":
    main()
