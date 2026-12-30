# Small physical tests

Made by `node blender/small-tests.mjs`, never by hand.

## Does air reach the radiators?

Straight from ahead, in cubes of 2.5 mm: how much of each has nothing in front, and what covers the rest. Air bends around things, so a covered part still gets some. But 0% free, with the grille on top of the list, means a grille with a closed sheet behind its slats.

- `condenser`: **0% free**. Covered by `front-lower-grille` 39%, `front-lower-panel` 33%, `front-plate` 26%, `front-bumper` 2%
- `radiator`: **0% free** behind the condenser, which lets air through. Covered by `front-lower-grille` 36%, `front-plate` 24%, `front-lower-panel` 19%, `front-bumper` 18%, `grille` 3%
- `inverter-radiator`: **0% free** behind the condenser, which lets air through. Covered by `front-bumper` 63%, `front-lower-grille` 14%, `grille` 13%, `front-lower-panel` 8%, `front-plate` 2%

## Are the chains as long as their way?

Their ways were worked out from the number of links, so a fit only says that nobody broke it since.

- `timing-chain-run`: 140 links of 8 mm are 1120.0 mm, its way is 1120.0 mm. Fits
- `oil-pump-chain-run`: 52 links of 6.35 mm are 330.2 mm, its way is 330.2 mm. Fits
