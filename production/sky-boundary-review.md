# Authored sky boundaries in Study 06

Independent source and picture review found visible sky/cloud boundaries around local 14 and 20 seconds (roughly 74 and 80 seconds in the full film). These are existing scenery limitations, not a new Blender 4.5 or production-render regression.

The supplied storyboard page 7, middle panel F342, already shows the large diagonal sky boundary seen in the production F337/F342 views. The source constructs five finite horizontal Stratus planes in `Shandao-Complete/tools/mountain.py`, lines 752–755. Its material, lines 641–649, varies opacity and camera distance but does not fade the lateral rectangle edges.

For F481, projecting cloud layer j=3's far edge (world y=-18, z=36) through the authored camera places the boundary at image y=145.1 on the left and y=66.8 on the right, matching the observed straight blue boundary. The inherited original sky is also a finite cyclorama, rather than an enclosing sky volume.

The approved take is preserved. More samples would not remove geometric edges. Extending or fading these surfaces would be a separate artwork-polish revision, followed by another wide-camera and loop check. No assets were changed and no additional render was launched for this finding.
