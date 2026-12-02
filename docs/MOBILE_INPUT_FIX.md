# Mobile input correction — sprint pointer ownership

**Date:** 2 December 2026

The sprint button previously set sprint to false on every window-level `pointerup` or `pointercancel`. On a touchscreen, releasing a second finger used for the movement joystick could therefore cancel sprint while the sprint finger was still held.

The CI overlay now tracks the pointer ID that pressed sprint. Only the matching pointer-up/cancel releases that hold. Window blur still clears all held input to avoid a stuck sprint state after focus loss.

Automated coverage checks:
- A joystick pointer cannot release a sprint pointer.
- A second pointer cannot take over an active sprint hold.
- The matching pointer-up/cancel releases sprint.
- Focus loss clears the active pointer.

This is a targeted input fix. It does not constitute a physical Android device test.
