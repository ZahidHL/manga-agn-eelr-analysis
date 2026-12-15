# Data

FITS files are **not** tracked by git (see `.gitignore`). Put them in this folder.

## Original MaNGA cubes

Download the `LOGCUBE` of each object from SDSS DR17:

```
https://data.sdss.org/sas/dr17/manga/spectro/redux/v3_1_1/<PLATE>/stack/manga-<PLATE>-<IFU>-LOGCUBE.fits.gz
```

For example, plate `8615`, IFU `3701`:
`.../v3_1_1/8615/stack/manga-8615-3701-LOGCUBE.fits.gz`.
You can keep the `.gz` extension; just make the file name match the one in `configs/*.yaml`.

## Decomposed cubes

`<name>_EELR.fits` (host galaxy + extended emission-line region) and `<name>_QSO.fits`
(AGN/quasar component) are products of the AGN/host spectral decomposition. They must have
shape `(n_wavelength, ny, nx)` with the **same wavelength grid and spatial shape** as the LOGCUBE,
and the data in the primary HDU.

## Expected layout

```
data/
├── manga-8615-3701-LOGCUBE.fits
├── manga-8615-3701_EELR.fits
├── manga-8615-3701_QSO.fits
├── manga-11863-3703-LOGCUBE.fits
└── manga-11863-3703_EELR.fits
```
