# V4 — Shopono Resonance edition (2026-12-05)

User requested faithful reuse of the previously built [Resonance Motion Study](https://github.com/isina-nej/resonance-motion-study) rather than the independent green Orbit layout. Reused the authored HTML structure, CSS composition and WebGL/audio modules; adapted copy, logo and six original SVG commerce illustrations, plus desktop custom cursor, pointer tilt, progress, click/hover/section sounds and motion controls. Audio is opt-in. Persian RTL changes typography necessarily. Previous Orbit version remains in Git history. Standalone path [frontend/public/landing/index.html](../../frontend/public/landing/index.html); current Next homepage and backend unchanged. No production claims, personal data or real checkout. No merge/deploy. Local: serve frontend/public/landing with python3 -m http.server 3005. CI: npm test, npm run build, npm run test:e2e. Browser and hardware acceptance pending.

## Audio and pointer refinement
Default audio intent replaces opt-in; playback follows browser activation constraints and user mute. Hidden tabs mute; visible tabs attempt resume. Copper arrow with contextual halo, Persian card label, smaller hero parallax and rate-limited scroll tones. Keep reduced-motion and manual pause accessibility. Browser acceptance pending.

## Scroll choreography
New local scroll-motion module batches geometry reads and CSS writes in requestAnimationFrame. Native scrolling, reversible progress, hero orbit expansion and text parallax, chapter rail, colored chapter glows, heading masks, body and feature reveals, staggered gallery images/titles, internal artwork rotation/parallax, alternating service rows and CTA scale. Separate nested transforms avoid pointer tilt conflict. Reduced-motion and pause remain supported. Two-line height-aware hero and equal gallery grid; font upgrade still pending. No new dependencies. Browser scroll/pause test authored, not executed.

## Differentiated interaction sound
Procedural two-tone crystal hover profiles, filtered noise scroll sweep with velocity-dependent gain and direction-dependent filter, idle fade, separate click and chapter cues, master compressor and bounded event rates. Original synthesis, no downloads or dependency. Default audio intent, mute and browser gesture constraints unchanged. Listening acceptance pending.

## Jet scroll audio
Signed scroll velocity drives a bounded wind envelope and turbine pitch (85–505 Hz). Idle fades both layers. Pending activation button explicitly starts audio instead of muting; trusted gestures retry resume even if earlier autoplay is pending. No autoplay bypass. User-reported silence not independently reproduced. Listening and browser acceptance pending.

## Rain and distant thunder
Replaces jet profile with soft filtered stereo procedural rain. Dead zone through 450 px/s, bounded intensity above it, randomized thunder cooldown (first 8–15 seconds, subsequent 14–26 seconds) and high-speed gate. Slow or idle scroll fades rain and cancels thunder; section cue gated by speed. No external audio, dependencies or changes to animation. Listening acceptance pending.

## Idle silence
Removed continuously running ambient drone and associated scroll filter updates. Rain starts only above the existing 450 px/s threshold; below threshold or after 180 ms idle it fades and the source stops after a further 260 ms. Hover/click retained; section entry sound removed. Audio enabled does not imply continuous background playback. Regression authored; actual listening pending.

## Night Walk pinned hero
The hero now wraps a native sticky viewport in a 280svh desktop / 240svh mobile stage. Original procedural Canvas 2D artwork uses layered city silhouettes, lamps, reflections, rain, a hunched articulated walker moving left to right, and gait-driven splashes. All scene state is derived from scroll progress; reverse scroll reverses the scene. The pin releases at the end of the stage. No wheel interception, no new audio, dependencies or remote assets. Reduced motion, explicit pause, unavailable canvas and short viewports avoid the extended pin. DPR capped at 1.5, redraws scheduled on scroll/resize rather than a permanent loop. Unit and browser acceptance authored; execution pending.

## Synchronized steps and portrait art direction
Both feet use a stance/swing trajectory, grounded at their alternating contact boundaries. Scroll crossing emits a footstep event at the latest visible contact per rendered frame, including reverse traversal; idle, resize, reduced-motion and offscreen rendering do not emit. Short synthesized heel/splash buffers vary by step and side, use the existing audio mute/activation gate, and stop on mute. Fast jumps do not replay all skipped contacts. Mobile uses a distinct narrow perspective alley, amber doorway, larger figure relative to width and 12 steps, with 200svh pin for portrait-height screens. Desktop uses 24 contact boundaries. No new dependencies or remote audio. Runtime/listening acceptance pending.

## Adaptive navigation and independent pages
Shared morphing header transitions from wide cinematic layout to floating glass capsule at 64px scroll (returns at 24px or below). Desktop links, dedicated mobile disclosure with Escape/outside dismissal, active route, audio and motion controls. Four standalone documents: templates (six local original illustrations and filters), features (development-labelled capabilities and FAQ), about (principles and roadmap), start (local-only brief, text download, existing /request/ and /contact/ links). Each has dedicated original composition and viewport reveals; no real registration, payment or submission. Homepage Night Walk/audio modules retained. New unit/browser cases authored; acceptance pending.
