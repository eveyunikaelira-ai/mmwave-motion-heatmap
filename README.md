# mmwave-motion-heatmap

Maps human motion using mmWave radar readings rendered as a real-time 2D heatmap.

## Requirements

- Python 3.9+
- `matplotlib`
- `numpy`
- `pyserial`

Install dependencies with:

```bash
pip install matplotlib numpy pyserial
```

## Usage

The radar is expected to stream one comma-separated line per frame containing
`rows * cols` magnitude values in row-major order.

```bash
python heatmap.py /dev/ttyACM0 --baud 115200 --rows 12 --cols 16 --cmap inferno
```

Arguments:

- `port`: Serial port for the radar (e.g., `/dev/ttyACM0` or `COM3`).
- `--baud`: Baud rate (default `115200`).
- `--rows`, `--cols`: Dimensions of the grid (default `12x16`).
- `--cmap`: Matplotlib colormap (default `inferno`).
- `--vmin`, `--vmax`: Optional fixed color scale bounds; auto-scales if omitted.
- `--timeout`: Serial read timeout in seconds (default `1.0`).

Press `Ctrl+C` to stop the visualization.
