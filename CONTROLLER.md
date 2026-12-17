# Last District • Controller Lab 0.2 alpha 1
Based on v0.1 bd6f265. Extract all and launch LastDistrict.exe beside LastDistrict.pck. This standalone Windows x64 course uses temporary geometry. No story, shooting or jump. Original Port.tscn remains available in the editor. The lab uses its own user directory and orbit.cfg. It never loads or writes campaign checkpoints.

1. Enter captures the mouse. Esc pauses or resumes. X exits while paused. Switch windows and verify that focus loss opens the menu.
2. WASD runs relative to camera yaw. Hold Ctrl to walk or Shift to sprint. Move diagonally, turn the camera 90 degrees and check W follows the new direction. R resets the course.
3. Follow the gold dashes through the two-metre orange corridor. Slide along a teal wall diagonally and turn past its edge. Test the three low obstacles to the left.
4. Orbit near a wall, look up and down and walk away. Check for clipping, sudden jumps and vibration. The dummy hides at very close camera distances.
5. Hold right mouse to aim. Q swaps shoulders. Check the reticle and avatar direction during rotation. Release to widen the view. Minus and equals adjust sensitivity. I inverts Y. Restart to check persistence.
6. Report GPU, Windows version, frame rate, location and reproduction steps. Capture a short video of any jitter.

## Engineering
Yard.tscn is the entry point. yard.gd registers InputMap actions and manages focus, temporary StaticBody3D geometry and UI. runner.gd uses a capsule and move_and_slide at physics ticks. orbit.gd sweeps a sphere across the entire shoulder offset, retracts immediately and eases back out. Physics interpolation is enabled.

Run godot --headless --fixed-fps 60 --script course_test.gd in a debug editor binary. Repeat with 30 and 120. Require PASS and no script errors. Synthetic fixed FPS does not measure GPU performance. Native Windows, physical mouse feel, visual interpolation and clipping require manual review.
