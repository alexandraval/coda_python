# Translation Status

Scope: MATLAB scripts in `/Users/alexandravaldepenas/Desktop/CODA/update 12-13-2023`.

## Completed

- `create_downsampled_tif_images.m` -> `src/coda_port/create_downsampled_tif_images.py`
- `get_mpp_of_image.m` behavior implemented inside the same Python module.

## Next Candidates

- `cell_detection.m`
- `calculate_image_registration.m`
- `apply_image_registration.m`
- `build_cell_volume.m`
- `build_tissue_volume.m`
- `calculate_tissue_ws.m`
- `deconvolve_histological_images.m`
- `register_cell_coordinates.m`

## Notes

- Utility functions in `image registration base functions/`, `segmentation base functions/`, and `cell_detection_base_functions/` should be ported as shared Python modules before translating higher-level pipelines.
