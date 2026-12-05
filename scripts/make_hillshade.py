"""Make a hillshade PNG for one puzzle area from Copernicus GLO-30 tiles.

Usage (from the repo root, with the virtual environment active):
    python scripts/make_hillshade.py

Input:  the raw 1-degree tiles in data/raw/ (not in Git; see README).
Output: images/everest-hillshade.png (committed; this is what the page shows).
"""
import warnings
from pathlib import Path

import numpy as np
import rasterio
import rasterio.errors
from rasterio.merge import merge
from rasterio.transform import from_origin
from rasterio.warp import reproject, transform as warp_points, Resampling

# ---- Settings for this area -------------------------------------------------
CENTRE_LON, CENTRE_LAT = 86.9250, 27.9881   # Mount Everest summit
SIZE_M = 30_000         # the square is 30 km on each side
PIXEL_M = 30            # 30 m pixels, matching the source data -> 1000 x 1000
UTM = "EPSG:32645"      # UTM zone 45N: a metric grid, so pixels are square
AZIMUTH = 45            # sun direction, degrees clockwise from north
ALTITUDE = 45           # sun height above the horizon, degrees

RAW_DIR = Path("data/raw")
OUT_PNG = Path("images/everest-hillshade.png")


def load_dem_in_utm():
    """Mosaic the raw tiles and resample them onto a square metric grid."""
    # Where is the centre in metres (UTM)? The output grid is built around it.
    xs, ys = warp_points("EPSG:4326", UTM, [CENTRE_LON], [CENTRE_LAT])
    half = SIZE_M / 2
    left, top = xs[0] - half, ys[0] + half
    n = SIZE_M // PIXEL_M
    dst_transform = from_origin(left, top, PIXEL_M, PIXEL_M)

    # Read only a little more than we need from the tiles (in degrees).
    pad = 0.25
    bounds = (CENTRE_LON - pad, CENTRE_LAT - pad, CENTRE_LON + pad, CENTRE_LAT + pad)
    tiles = sorted(RAW_DIR.glob("Copernicus_DSM_COG_10_*_DEM.tif"))
    if not tiles:
        raise SystemExit(f"No tiles found in {RAW_DIR}/")
    srcs = [rasterio.open(t) for t in tiles]
    mosaic, mosaic_transform = merge(srcs, bounds=bounds, nodata=np.nan)
    src_crs = srcs[0].crs
    for s in srcs:
        s.close()

    # Start with "no data" everywhere, so any gap is detectable afterwards.
    dem = np.full((n, n), np.nan, dtype="float32")
    reproject(
        source=mosaic[0], destination=dem,
        src_transform=mosaic_transform, src_crs=src_crs,
        dst_transform=dst_transform, dst_crs=UTM,
        src_nodata=np.nan, dst_nodata=np.nan,
        resampling=Resampling.bilinear,
    )
    missing = np.isnan(dem).mean()
    if missing > 0:
        raise SystemExit(
            f"{missing:.1%} of the area has no data. Is a tile missing from "
            f"{RAW_DIR}/? Found: {[t.name for t in tiles]}"
        )
    return dem


def hillshade(dem, cell, azimuth, altitude):
    """Horn's method (the same maths as GDAL's gdaldem hillshade).

    Returns brightness 0..1 for a sun at the given azimuth and altitude.
    """
    z = np.pad(dem, 1, mode="edge")
    # The 3x3 neighbours of every pixel:  a b c / d e f / g h i
    a, b, c = z[:-2, :-2], z[:-2, 1:-1], z[:-2, 2:]
    d, f = z[1:-1, :-2], z[1:-1, 2:]
    g, h, i = z[2:, :-2], z[2:, 1:-1], z[2:, 2:]

    # Height change per metre eastwards and northwards (rows run southwards).
    dz_east = ((c + 2 * f + i) - (a + 2 * d + g)) / (8 * cell)
    dz_north = ((a + 2 * b + c) - (g + 2 * h + i)) / (8 * cell)

    # Unit vector pointing up out of the ground surface (east, north, up).
    nx, ny, nz = -dz_east, -dz_north, np.ones_like(dem)
    length = np.sqrt(nx**2 + ny**2 + nz**2)

    # Unit vector pointing towards the sun.
    az, alt = np.radians(azimuth), np.radians(altitude)
    sx, sy, sz = np.sin(az) * np.cos(alt), np.cos(az) * np.cos(alt), np.sin(alt)

    # Brightness = how directly the surface faces the sun; shadow = 0.
    return np.clip((nx * sx + ny * sy + nz * sz) / length, 0, 1)


def main():
    dem = load_dem_in_utm()
    print(f"Elevation: {dem.min():.0f} to {dem.max():.0f} m, grid {dem.shape}")
    shade = hillshade(dem, PIXEL_M, AZIMUTH, ALTITUDE)
    grey = (shade * 255).round().astype("uint8")

    OUT_PNG.parent.mkdir(exist_ok=True)
    # A plain PNG has no map coordinates; rasterio warns about that. Expected.
    warnings.filterwarnings("ignore", category=rasterio.errors.NotGeoreferencedWarning)
    with rasterio.open(OUT_PNG, "w", driver="PNG", width=grey.shape[1],
                       height=grey.shape[0], count=1, dtype="uint8") as out:
        out.write(grey, 1)
    print(f"Wrote {OUT_PNG} ({OUT_PNG.stat().st_size / 1e6:.1f} MB)")


if __name__ == "__main__":
    main()
