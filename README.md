# Playing Connect Four through a camera

## The problem

A person drops a disc into a physical board. To play the next turn, the computer has to locate the board again, distinguish occupied holes from empty ones, recognize a new position and name a legal column. The camera faces the player, so its leftmost column is the player's rightmost. Getting that convention wrong produces perfectly plausible moves on the wrong side of the board.

This Python and OpenCV prototype uses the board itself as a reference. Its blue frame supplies the geometry. The two disc colors identify the players. A still-image mode exposes the perception result independently of the game loop.

Consider a yellow disc dropping into column three. A camera may see a hand, the disc in flight and several frames of the settled position. A turn-taking system needs one answer about the settled board. A color detector alone could count the right number of discs yet assign the new piece to the wrong column or announce the same move on every frame. The game needs an interface between perception and play that preserves *where* every piece landed and *when* the position changed.

For this prototype that interface is a six-by-seven integer array. A successful turn means detecting enough geometry to construct the array, matching the observed colors to its cells, and making a legal choice from the player's point of view. The human physically drops discs for both sides. The software supplies perception, turn tracking and the opponent's decision.

## Perception and game-loop architecture

![The eight discs read from the example photograph in player coordinates, followed by the frame vote and move policy](assets/architecture.svg)

## How a photograph becomes a move

1. **Find the playing surface.** Threshold blue in HSV, erode and dilate the mask, then take the bounding rectangle of its largest contour. Resize that rectangle and trim the border. This normalization assumes that the board is fairly upright.
2. **Recover the grid from the openings.** Invert the blue mask and look for 42 hole contours. Group centroids into six rows by height, then sort each row from right to left in camera coordinates. Reject a frame if the points deviate too far from their row or column alignment.
3. **Assign a piece to a cell.** A yellow band and two red hue bands produce candidate discs. Filter by area relative to the openings, then assign each accepted centroid to the nearest hole. The resulting matrix uses 0 for empty, 1 for yellow and 2 for red.
4. **Commit to a turn.** Live mode takes the most frequent *whole matrix* among five accepted observations. The strongest opponent simulates a red drop in each legal column to look for a win, then a yellow drop to look for a threat. If neither exists it picks a legal column at random. The player places the computer's disc.

### Why infer the openings before looking for the pieces?

The openings are visible on an empty board, halfway through a game and after the final move. They provide the same reference geometry in all three cases. The disc contours alone cannot do that. For example, four touching red detections near the bottom of the crop tell the program very little about the spacing of the three empty columns above and to the side. Detecting the holes first also gives the color filter a size reference that changes with the size of the board in the image.

The implementation takes contour moments to find each center. A colored component must be within half the mean opening area of that reference size before it can occupy a cell. The nearest-center calculation then turns a continuous image measurement into a discrete move. Red uses two hue intervals because red hues occur on both ends of OpenCV's HSV scale. The rectangle used to normalize the board comes from the outer contour's bounding box. A tilted face can therefore still have tilted rows after resizing.

### From a stable matrix to an opponent

The live loop compares a voted matrix with the previously processed one. Repeated observations of the same board produce one announcement. On a changed position it checks for four in a row horizontally, vertically or on either diagonal, then checks whether there are any legal columns left. When yellow has one more disc than red, the computer is due to move. With equal counts the program prompts the human. This count rule assumes yellow starts and the players take turns.

A simulated drop scans the chosen column upward from the bottom and fills the first empty cell. That detail matters when testing a threat. A line that could be completed halfway up an empty column is unavailable until pieces below it provide support. Level 1 samples a legal column, level 2 also checks for an immediate win, and level 3 adds the one-move defensive simulation. It can miss a threat that requires looking two turns ahead.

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

### Results under controlled image perturbations

A controlled check used the included photograph as its own reference. Multiplying its pixel values by 0.8 produced an accepted matrix that differed from the reference. Multipliers of 0.6 and 1.2 caused the grid check to reject the frame. At the original brightness, rotating the same crop by either +2° or −2° with bilinear resampling and replicated border pixels also produced a rejection. The size of the image was held fixed throughout.

Those outcomes distinguish two failure modes a live user would experience differently. Rejected frames delay the five-observation vote. An accepted but incorrect board can enter the vote and influence a move. These are perturbations of one small photograph. The live evaluation and this still-image check used different inputs and measure different things.

## Run

```bash
python -m pip install -r requirements.txt
python src/main.py --image assets/board.png
python src/main.py --camera 0 --level 3
```

The image command runs offline on the included photograph. Camera mode opens an OpenCV window. Press **q** to exit. For spoken moves, install the optional packages with `python -m pip install -r requirements-voice.txt` and add `--voice`. Speech synthesis sends move text to Google Text-to-Speech.
