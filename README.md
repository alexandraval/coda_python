# coda-port

Python translation workspace for CODA MATLAB scripts.

## Translated so far

- `update 12-13-2023/create_downsampled_tif_images.m`
  - Python module: `coda_port.create_downsampled_tif_images`
  - Includes helper behavior equivalent to `get_mpp_of_image.m` for NDPI/SVS/SCN metadata parsing.

## Install (editable)

```bash
cd coda_python
python -m pip install -e .
```

## Run

```bash
coda-create-downsampled-tif \
  --path "/path/to/slides" \
  --ds 1 2 10 \
  --subfolders 10x 5x 1x
```

Equivalent module run:

```bash
python -m coda_port.create_downsampled_tif_images \
  --path "/path/to/slides" \
  --ds 1 2 10 \
  --subfolders 10x 5x 1x
```

## Notes

- This mirrors MATLAB logic: it uses the largest pyramid layer from each slide and nearest-neighbor resizing.
- Large slides require significant RAM.
- MPP extraction currently supports:
  - NDPI: from TIFF `XResolution` (same formula as MATLAB)
  - SVS/SCN: from `ImageDescription` MPP string
