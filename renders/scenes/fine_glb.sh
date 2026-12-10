#!/bin/sh
# The film-pose tower meshed at 0.02 mm chord tolerance and 5 degrees, for close-up scene renders.
# Run after `cad run tower/assembly.py`. Output is large, so it is gitignored.
cad model export 779589b8-2e53-5887-939d-bd5cf21852d2 renders/scenes/tower_film_fine.glb --tolerance 0.02 --angle 5
