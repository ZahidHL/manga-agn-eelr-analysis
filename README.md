# MaNGA AGN–EELR Analysis

Python tools to study the **host galaxies and extended emission-line regions (EELRs) of AGN** using
integral-field spectroscopy from [SDSS-IV MaNGA](https://www.sdss4.org/surveys/manga/).
Starting from an original MaNGA datacube and its AGN/host spectral decomposition, the code:

- compares the **original, host-galaxy and AGN spectra** of any spaxel,
- fits **Hα, Hβ, [O III] λ5007 and [N II] λ6583** spaxel by spaxel and builds **flux, velocity, velocity-dispersion and S/N maps**,
- builds a **spatially resolved BPT diagram** and classifies each spaxel as star-forming, composite or AGN.

<!-- After running the scripts, copy a few figures to docs/images/ and show them here, e.g.:
![Hα maps](docs/images/manga-11863-3703_host_Ha_flux_velocity.png)
![BPT](docs/images/manga-8615-3701_bpt_map.png)
-->

## Repository structure

```
├── src/mangatools/        # reusable package
│   ├── io.py              # config + FITS reading
│   ├── lines.py           # emission-line definitions (windows, bounds)
│   ├── fitting.py         # Gaussian fit of one line in one spectrum
│   ├── maps.py            # spaxel-by-spaxel maps (optional multiprocessing)
│   ├── bpt.py             # Kewley+01 / Kauffmann+03 lines and classification
│   └── plotting.py        # figures
├── scripts/               # command-line entry points
│   ├── plot_spectra_decomposition.py
│   ├── map_original_cube.py
│   ├── map_host_galaxy.py
│   └── run_bpt.py
├── configs/               # one YAML per object (redshift, file names)
├── data/                  # FITS files go here (not tracked by git) - see data/README.md
└── images/           # example figures for this README
```

## Installation

```bash
git clone https://github.com/ZahidHL/manga-agn-eelr-analysis.git
cd manga-agn-eelr-analysis
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -e .
```

Requires Python ≥ 3.9 (numpy, scipy, matplotlib, astropy, pyyaml).

## Data

The FITS cubes are too large for GitHub. See [`data/README.md`](data/README.md) for where to download the
MaNGA LOGCUBEs (SDSS DR17) and which files each script expects. The `_EELR.fits` (host) and `_QSO.fits` (AGN)
cubes are the output of the AGN/host decomposition and must share the grid of the LOGCUBE.

## Usage

Run all commands from the repository root. Each object is described by a config in `configs/`:

```yaml
name: manga-8615-3701
z: 0.06179544
manga_file: manga-8615-3701-LOGCUBE.fits
host_file: manga-8615-3701_EELR.fits
agn_file: manga-8615-3701_QSO.fits
```

```bash
# Original vs host vs AGN spectrum of a spaxel (default: image centre)
python scripts/plot_spectra_decomposition.py --config configs/manga-8615-3701.yaml --x 20 --y 18
```
<p align="center">
  <img src="images/s.png" alt="Original vs host vs AGN spectrum of a spaxel (default: image centre)" width="600">
</p>

```bash
# Line maps from the original cube / from the host (EELR) cube
python scripts/map_original_cube.py --config configs/manga-8615-3701.yaml --n-jobs -1
python scripts/map_host_galaxy.py   --config configs/manga-8615-3701.yaml --n-jobs -1
```
<p align="center">
  <img src="images/o_ha.png" alt=" map from the original cube" width="400">
  <img src="images/h_ha.png" alt=" map from the host (EELR) cube" width="400">
</p>

```bash
# Spatially resolved BPT diagram of the host cube
python scripts/run_bpt.py --config configs/manga-8615-3701.yaml --n-jobs -1 --min-sn 3
```
<p align="center">
  <img src="images/bpt_h.png" alt="BPT diagram of the host cube" width="600">
</p>

Common options: `--data-dir`, `--outdir` (default `outputs/`), `--show` (display figures), `--n-jobs` (`-1` = all cores).
Figures are saved as PNG in `outputs/`.

To add a new object, copy one of the YAML files in `configs/` and edit `name`, `z` and the file names.

## Method

- **Rest frame**: wavelengths are divided by `(1 + z)`; velocities are relative to the line's rest wavelength, `v = c (μ − λ₀) / λ₀`.
- **Line fit**: single Gaussian + constant continuum (`scipy.optimize.curve_fit`) inside a window around each line, with bounds on centre and width. A spaxel is fitted only if the peak exceeds 3× the noise.
- **Maps** (`map_*` scripts): noise = std of the first 15 pixels of the window; S/N = peak / noise.
- **BPT** (`run_bpt.py`): robust noise (sigma-clipped sliding windows), S/N from the fit covariance, and all four lines required above `--min-sn`. Classification:
  star-forming below Kauffmann et al. (2003) (and `log([N II]/Hα) < 0.05`), AGN above Kewley et al. (2001) or beyond its asymptote (`> 0.47`), composite in between.

## Limitations

- One Gaussian component per line (no broad/narrow decomposition, no [N II] doublet deblending of Hα).
- No dust-extinction correction of Hα/Hβ; BPT ratios use nearby lines so the effect is small.
- Spaxels are fitted independently (no spatial binning, no covariance between neighbouring spaxels).

## References

- Bundy et al. 2015, ApJ, 798, 7 - MaNGA survey overview
- Baldwin, Phillips & Terlevich 1981, PASP, 93, 5 - BPT diagram
- Kewley et al. 2001, ApJ, 556, 121
- Kauffmann et al. 2003, MNRAS, 346, 1055

## License

MIT - see [LICENSE](LICENSE).
