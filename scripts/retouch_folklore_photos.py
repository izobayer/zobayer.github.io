"""Apply only per-channel tone curves to original workshop photos.

No synthesis, resampling, sharpening, smoothing, geometry or facial retouching.
Run with two source paths. Output dimensions equal source dimensions.
"""
from pathlib import Path
import sys
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]


def tone_curve(gamma, shift):
    values = []
    for value in range(256):
        x = value / 255
        balanced = max(0, min(1, x + shift * 4 * x * (1 - x)))
        values.append(round(255 * balanced ** gamma))
    return values


def correct(source, output, gamma, shifts):
    with Image.open(source) as original:
        rgb = original.convert('RGB')
        lut = sum((tone_curve(gamma, shift) for shift in shifts), [])
        result = rgb.point(lut)
        assert result.size == rgb.size
        # Every output pixel must equal its original pixel transformed by the LUT.
        assert result.tobytes() == bytes(
            lut[(index % 3) * 256 + value]
            for index, value in enumerate(rgb.tobytes())
        )
        result.save(output)
        print(f'Saved {output.name}: {result.size}; original pixel positions preserved.')


if __name__ == '__main__':
    correct(sys.argv[1], ROOT / 'assets/images/bangladesh-folklore-workshop-2026-light-corrected.png', .80, (-.015, -.005, .055))
    correct(sys.argv[2], ROOT / 'assets/images/bangladesh-folklore-workshop-2026-audience-light-corrected.png', .88, (0, 0, 0))
