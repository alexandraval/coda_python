from __future__ import annotations

import argparse
import re
import time
from pathlib import Path

import numpy as np
from skimage.transform import resize
import tifffile


def get_mpp_of_image(slide_path: Path) -> float:
    """Translate MATLAB get_mpp_of_image.m behavior for NDPI/SVS/SCN slides."""
    suffix = slide_path.suffix.lower()

    with tifffile.TiffFile(slide_path) as tf:
        first_page = tf.pages[0]
        tags = first_page.tags

        if suffix == ".ndpi":
            xres_tag = tags.get("XResolution")
            if xres_tag is None:
                raise ValueError(f"Missing XResolution tag in {slide_path.name}")
            xres = float(xres_tag.value)
            # MATLAB: (1 ./ XResolution) * 10000
            return (1.0 / xres) * 10000.0

        if suffix in {".svs", ".scn"}:
            desc_tag = tags.get("ImageDescription")
            if desc_tag is not None:
                desc = str(desc_tag.value)
                matlab_style = re.search(r"\|MPP\s*=\s*([0-9]*\.?[0-9]+)", desc)
                if matlab_style:
                    return float(matlab_style.group(1))
                generic = re.search(r"\bMPP\b\s*[=:]\s*([0-9]*\.?[0-9]+)", desc)
                if generic:
                    return float(generic.group(1))

    raise ValueError(
        f"Could not determine micron-per-pixel (MPP) for {slide_path.name}. "
        "Expected NDPI XResolution or SVS/SCN ImageDescription MPP metadata."
    )


def _largest_page_index(slide_path: Path) -> int:
    with tifffile.TiffFile(slide_path) as tf:
        areas = [p.imagelength * p.imagewidth for p in tf.pages]
        return int(np.argmax(areas))


def _imresize_nearest(image: np.ndarray, scale: float) -> np.ndarray:
    if scale <= 0:
        raise ValueError(f"Scale must be > 0, got {scale}")

    new_h = max(1, int(np.ceil(image.shape[0] * scale)))
    new_w = max(1, int(np.ceil(image.shape[1] * scale)))

    resized = resize(
        image,
        (new_h, new_w, image.shape[2]) if image.ndim == 3 else (new_h, new_w),
        order=0,
        preserve_range=True,
        anti_aliasing=False,
    )
    return resized.astype(image.dtype, copy=False)


def create_downsampled_tif_images(pth: str | Path, ds: list[float], subfolders: list[str]) -> None:
    """
    Python translation of create_downsampled_tif_images.m.

    Args:
        pth: Folder containing input slides (.ndpi, .svs, .scn).
        ds: Desired output resolutions in micron/pixel (e.g., [1, 2, 10]).
        subfolders: Output folder names aligned with ds (e.g., ["10x", "5x", "1x"]).
    """
    base = Path(pth)
    if not base.exists() or not base.is_dir():
        raise ValueError(f"Input folder does not exist: {base}")
    if not ds:
        raise ValueError("ds must not be empty")
    if len(ds) != len(subfolders):
        raise ValueError("ds and subfolders must have the same length")

    print("creating downsampled tif images")

    slides = sorted(base.glob("*.ndpi"))
    if not slides:
        slides = sorted(base.glob("*.svs"))
    if not slides:
        slides = sorted(base.glob("*.scn"))
    if not slides:
        raise ValueError("No slides found in this folder.")

    print("Number of slides found:")
    print(len(slides))

    primary_output = base / subfolders[0]
    terminal_output = base / subfolders[-1]
    primary_output.mkdir(parents=True, exist_ok=True)

    ds0 = float(ds[0])

    for idx, slide in enumerate(slides, start=1):
        start = time.time()
        mpp = get_mpp_of_image(slide)
        out_name = f"{slide.stem}.tif"

        print(f"downsampling image {idx} of {len(slides)}: {slide.name}")

        if (primary_output / out_name).exists() and (terminal_output / out_name).exists():
            print("   PREVIOUSLY LOADED")
            continue

        page_index = _largest_page_index(slide)
        with tifffile.TiffFile(slide) as tf:
            image = tf.pages[page_index].asarray()

        fx = ds0 / mpp
        scale_to_ds0 = 1.0 / fx
        image_ds0 = _imresize_nearest(image, scale_to_ds0)

        tifffile.imwrite(primary_output / out_name, image_ds0)

        for target_ds, folder in zip(ds[1:], subfolders[1:]):
            out_dir = base / folder
            out_dir.mkdir(parents=True, exist_ok=True)

            scale = ds0 / float(target_ds)
            image_rescaled = _imresize_nearest(image_ds0, scale)
            tifffile.imwrite(out_dir / out_name, image_rescaled)

        print(f"  Finished in {round(time.time() - start)} seconds.")


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Create downsampled TIF images from NDPI/SVS/SCN slides."
    )
    parser.add_argument("--path", required=True, help="Folder containing slide files")
    parser.add_argument(
        "--ds",
        required=True,
        nargs="+",
        type=float,
        help="Target resolutions in micron/pixel (e.g. --ds 1 2 10)",
    )
    parser.add_argument(
        "--subfolders",
        required=True,
        nargs="+",
        help="Output subfolders aligned with ds (e.g. --subfolders 10x 5x 1x)",
    )
    return parser.parse_args()


def main() -> None:
    args = _parse_args()
    create_downsampled_tif_images(args.path, args.ds, args.subfolders)


if __name__ == "__main__":
    main()
