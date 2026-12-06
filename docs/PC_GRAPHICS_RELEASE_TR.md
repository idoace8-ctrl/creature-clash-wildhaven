# Foundation 0.8 — PC graphics profile update

Published release: `v080-pc-graphics`

The browser build now selects a graphics profile automatically:
- Phones keep the original Foundation 0.8 rendering defaults.
- Desktop browsers receive a capability-based Performance, Balanced, or Quality profile.
- The in-game graphics menu allows Automatic, Phone, or Computer selection.
- Desktop quality is reduced gradually after sustained low frame rates and can recover after performance stabilizes.

This update is delivered through the same browser game URL. The original `v080` release remains available as the rollback source.

The new package was validated with the project's automated test suite, TypeScript type-check, and Vite production build before Pages deployment.
