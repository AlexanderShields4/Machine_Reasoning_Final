# Design notes

## What the reference material showed
Sources: the Tsuro article on Wikipedia and its tile diagrams, two Wikimedia Commons photos of the
board in play, the Tsuro FAQ on RPGGeek, and the published rules.

- Ports sit at one third and two thirds along each side; paths are smooth curves. A path that
  starts and ends on the same side is a small semicircle.
- The Wikipedia diagrams break a line where another passes over it. That makes crossings readable,
  so the viewer does the same.
- Tiles have rounded corners with thin gaps between them, and the 48 start points are marked as
  ticks on the board border.
- Markers are stones that sit on the edge points between squares, not inside squares.

The published game's look (gold board, dragon and ink-brush art, calligraphy) is not used.

## Direction
Paths as route lines. The board is quiet slate; tile paths are fine pale lines; each player's
travelled trail is drawn over them as a bold coloured route. That is the one strong element; the
rest of the interface stays plain so the trails carry the game.

- Colour means only "which player". Orange `#E69F00` and sky blue `#56B4E9` come from the
  Okabe–Ito palette, which stays distinct under the common forms of colour blindness.
- The board is the same slate in light and dark themes so games look identical in both.
- One typeface (Schibsted Grotesk), bundled with the app. Sentence case throughout.
- The newest tile is outlined in the colour of the player who placed it.
- Stepping forward one move draws the new part of each trail, then the marker fades in at its new
  point. Jumps and scrubbing do not animate. Reduced-motion settings turn animation off.

## Tile drawing
Each path is one cubic Bézier. Control points push straight in from each port: opposite sides use
a long reach (straights stay straight, offsets become S-curves), adjacent sides use a quarter-arc
reach based on each port's distance from the shared corner, and same-side pairs use a short reach
that makes a round U-turn. See `src/render/geometry.ts`.
