# Spiral winding direction

Continuation of the study [Tadaki et al.](https://doi.org/10.1093/mnras/staa1880), using galaxy images from the DES and Pan-STARRS (PS1) surveys. The scripts cover image preparation, visual classification, and CNN training.

## Scripts

- `cutouts.py` — Downloads galaxy image cutouts from PS1, DES, or DSS, fits a Sersic profile, masks nearby sources, and saves processed images with quality flags.
- `utilities.py` — A collection of snippets for inspecting images, listing and checking downloaded cutouts, finding missing images, and handling classification labels. Run selected snippets as needed; it is not designed to run as one script.
- `mosaic.py` — Builds a multi-page PDF mosaic of survey images, Sersic models, and residuals, with any processing flags noted.
- `select_traintest.py` — Randomly selects unflagged DES cutouts that also have PS1 counterparts, renames and copies them for classification, and creates horizontally flipped examples for a subset.
- `PS1_i_traintest.py` — Matches the selected sample to corresponding survey images (currently configured for DES i-band) and copies or flips those images into the classification set.
- `combine_classifications.py` — Combines multiple visual classifiers' labels, writes agreed labels, and creates a PDF for disagreements or unclear classifications, including flipped-image checks.
- `DES_r_PS1_i_mosaic.py` — Combines visual classification records and creates a PDF mosaic pairing the selected cutouts with their DES counterparts and labels.
- `augment.py` — Organizes agreed training examples by winding-direction class, then balances the classes with rotated, zoomed, and flipped image augmentations.
- `CNN.py` — Trains a convolutional neural network to classify images as non-spiral, S-winding, or Z-winding using `train/` and `val/` folders.
- `newCNN.py` — Trains and evaluates a CNN for S-, Z-, and E-class galaxies using augmented training cutouts and a human-classified validation set; also runs predictions.
