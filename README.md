# Camera Connect Four

Play on a physical Connect Four board while a webcam reads the position and a computer opponent calls its next column. The only visual inputs are the blue board and its red and yellow discs. The application can also read a single photograph offline.

![From a webcam image of the physical board to a game matrix and spoken move](assets/system-overview.jpg)

## From pixels to a move

1. Threshold blue in HSV, clean the mask with erosion and dilation, and crop the largest blue region.
2. Normalize the crop, identify the centers of the 42 openings and check the alignment of the six rows and seven columns. Map red and yellow disc centroids to their nearest openings.
3. In camera mode, choose the most frequent complete matrix among five accepted frames. The strongest opponent looks for an immediate win, then blocks an immediate loss before choosing among legal columns.

Matrix columns follow the player's side of the physical board, which is mirrored relative to the camera. Yellow is 1, red is 2, and an empty opening is 0.

## Results

The included crop from the physical prototype decodes into **four yellow and four red discs**. The original live evaluation reported **over 99% move-detection accuracy** across changes in lighting and viewing angle. The report gives no trial count or labeled frame set for that figure. Severe tilt, occlusion or colors outside the fixed HSV ranges can prevent a frame from yielding a board.

![Three physical board setups used to examine illumination and camera angle](assets/viewpoints.jpg)

## Run

```bash
python -m pip install -r requirements.txt
python src/main.py --image assets/board.png
python src/main.py --camera 0 --level 3
```

The first command after installation needs no camera. Camera mode opens an OpenCV window; press **q** to exit. For spoken moves, install the optional packages with `python -m pip install -r requirements-voice.txt` and add `--voice`. Speech synthesis sends move text to Google Text-to-Speech.
