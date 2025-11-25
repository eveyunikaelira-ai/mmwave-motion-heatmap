"""Real-time mmWave radar heatmap visualization using matplotlib and pyserial.

The script assumes the radar outputs comma-separated magnitude values for each
cell in a 2D grid. Each line should contain ``rows * cols`` values ordered
row-major (all columns of row 0, then row 1, etc.).
"""

from __future__ import annotations

import argparse
import sys
from typing import Iterable, Optional

import matplotlib.pyplot as plt
import numpy as np
import serial


def parse_args(argv: Optional[Iterable[str]] = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Visualize mmWave radar readings as a live 2D heatmap.",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("port", help="Serial port (e.g., /dev/ttyACM0 or COM3)")
    parser.add_argument("--baud", type=int, default=115200, help="Serial baud rate")
    parser.add_argument("--rows", type=int, default=12, help="Number of rows in the grid")
    parser.add_argument("--cols", type=int, default=16, help="Number of columns in the grid")
    parser.add_argument(
        "--cmap",
        default="inferno",
        help="Matplotlib colormap to use for the heatmap",
    )
    parser.add_argument(
        "--vmin",
        type=float,
        default=None,
        help="Lower bound for color scaling (auto if omitted)",
    )
    parser.add_argument(
        "--vmax",
        type=float,
        default=None,
        help="Upper bound for color scaling (auto if omitted)",
    )
    parser.add_argument(
        "--timeout",
        type=float,
        default=1.0,
        help="Serial read timeout (seconds)",
    )
    return parser.parse_args(argv)


def open_serial(port: str, baud: int, timeout: float) -> serial.Serial:
    try:
        return serial.Serial(port, baudrate=baud, timeout=timeout)
    except serial.SerialException as exc:  # pragma: no cover - hardware dependent
        raise SystemExit(f"Could not open serial port {port}: {exc}")


def read_frame(ser: serial.Serial, expected_points: int) -> np.ndarray:
    """Read a single line of comma-separated values and reshape into a grid."""

    while True:
        line = ser.readline()
        if not line:
            continue
        try:
            raw = line.decode(errors="ignore").strip()
            if not raw:
                continue
            tokens = raw.replace("\t", ",").replace(" ", ",").split(",")
            values = [float(tok) for tok in tokens if tok]
            if len(values) != expected_points:
                continue
            return np.array(values, dtype=float)
        except ValueError:
            # Skip malformed line and keep listening
            continue


def frame_generator(ser: serial.Serial, rows: int, cols: int) -> Iterable[np.ndarray]:
    expected_points = rows * cols
    while True:
        flat = read_frame(ser, expected_points)
        yield flat.reshape(rows, cols)


def main(argv: Optional[Iterable[str]] = None) -> int:
    args = parse_args(argv)
    ser = open_serial(args.port, args.baud, args.timeout)

    fig, ax = plt.subplots()
    initial = np.zeros((args.rows, args.cols))
    image = ax.imshow(initial, cmap=args.cmap, vmin=args.vmin, vmax=args.vmax)
    cbar = fig.colorbar(image, ax=ax)
    cbar.set_label("Signal Strength")
    ax.set_title("mmWave Radar Heatmap")
    ax.set_xlabel("X (columns)")
    ax.set_ylabel("Y (rows)")

    gen = frame_generator(ser, args.rows, args.cols)

    def update(frame: np.ndarray):  # pragma: no cover - visual side effect
        image.set_data(frame)
        if args.vmin is None or args.vmax is None:
            image.set_clim(vmin=np.min(frame), vmax=np.max(frame))
        return (image,)

    try:
        _ = plt.animation.FuncAnimation(fig, update, gen, blit=True, interval=10)
        plt.show()
    except KeyboardInterrupt:  # pragma: no cover - manual interrupt
        pass
    finally:
        ser.close()
    return 0


if __name__ == "__main__":  # pragma: no cover - script entry point
    sys.exit(main())
