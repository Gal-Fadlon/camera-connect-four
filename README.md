# Playing Connect Four through a camera

A person drops a disc into a physical board. To play the next turn, the computer has to locate the board again, distinguish occupied holes from empty ones, recognize a new position and name a legal column. The camera faces the player, so its leftmost column is the player's rightmost. Getting that convention wrong produces perfectly plausible moves on the wrong side of the board.

This Python and OpenCV prototype uses the board itself as a reference. Its blue frame supplies the geometry. The two disc colors identify the players. A still-image mode exposes the perception result independently of the game loop.

![The eight discs read from the example photograph in player coordinates, followed by the frame vote and move policy](assets/architecture.svg)

## How a photograph becomes a move

1. **Find the playing surface.** Threshold blue in HSV, erode and dilate the mask, then take the bounding rectangle of its largest contour. Resize that rectangle and trim the border. This normalization assumes that the board is fairly upright.
2. **Recover the grid from the openings.** Invert the blue mask and look for 42 hole contours. Group centroids into six rows by height, then sort each row from right to left in camera coordinates. Reject a frame if the points deviate too far from their row or column alignment.
3. **Assign a piece to a cell.** A yellow band and two red hue bands produce candidate discs. Filter by area relative to the openings, then assign each accepted centroid to the nearest hole. The resulting matrix uses 0 for empty, 1 for yellow and 2 for red.
4. **Commit to a turn.** Live mode takes the most frequent *whole matrix* among five accepted observations. The strongest opponent simulates a red drop in each legal column to look for a win, then a yellow drop to look for a threat. If neither exists it picks a legal column at random. The player places the computer's disc.

## Check the photograph against the output

![Processing the supplied photograph with OpenCV, showing the blue-frame mask, 42 opening centers and the eight detected discs](assets/board-detection.png)

The still-image command below returns these three occupied rows, shown from top to bottom in player coordinates. The three rows above them contain only zeros.

```text
2 1 0 0 0 0 0
1 1 2 0 0 0 0
1 2 2 0 0 0 0
```

The live prototype evaluation reported over 99% move-detection accuracy under changes in illumination and camera angle. The evaluation gives no trial count or frame labels, so the photograph above is the independently repeatable check. A steep camera angle can break the row-alignment test. A hand hiding an opening can keep a frame from entering the vote.

![Three physical setups showing the lighting and viewpoint variation used in the demonstration](assets/viewpoints.jpg)

The grid extraction and five-observation vote are in [main.py](src/main.py). The legal columns, simulated drops and four-in-a-row checks are in [game_logic.py](src/game_logic.py).

## Run

```bash
python -m pip install -r requirements.txt
python src/main.py --image assets/board.png
python src/main.py --camera 0 --level 3
```

The image command runs offline on the included photograph. Camera mode opens an OpenCV window. Press **q** to exit. For spoken moves, install the optional packages with `python -m pip install -r requirements-voice.txt` and add `--voice`. Speech synthesis sends move text to Google Text-to-Speech.
