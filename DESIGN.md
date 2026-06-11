# Design

## Theme
A high-performance, motorsport-inspired stealth dark mode theme. The workspace is a pure black canvas with glowing cyber-neon accents in F1 Racing Red and Speed Orange, mimicking the telemetry panels of a high-end racing vehicle.

## Palette
All color values are defined using OKLCH for precision.

```css
:root {
  /* Architectural Surfaces */
  --bg: oklch(0 0 0);                  /* Stealth Black #000000 */
  --surface: oklch(0.12 0.01 25);       /* Dark Grey cockpit panel */
  --surface-hover: oklch(0.16 0.01 25); /* Slightly lighter active cockpit panel */
  --border: oklch(0.20 0.01 25);        /* Muted industrial border */
  --border-focus: oklch(0.55 0.22 25);  /* Glowing F1 Red border */

  /* Brand Colors */
  --primary: oklch(0.55 0.22 25);       /* F1 Racing Red */
  --primary-glow: oklch(0.55 0.22 25 / 0.15);
  --accent: oklch(0.65 0.20 45);        /* Speed Orange */
  --accent-glow: oklch(0.65 0.20 45 / 0.15);

  /* Typography / Ink */
  --ink: oklch(0.98 0 0);               /* White Hot typography */
  --ink-muted: oklch(0.70 0.01 25);     /* Muted dashboard labels (passes 4.5:1) */

  /* States */
  --state-success: oklch(0.65 0.18 140); /* Glowing Green (Optimal status) */
  --state-warning: oklch(0.65 0.20 45);  /* Glowing Orange (Heavy status) */
  --state-danger: oklch(0.55 0.22 25);   /* Glowing Red (Redesign status) */
}
```

## Typography
We use a high-readability sans-serif font stack (e.g., system-ui, Inter) that reflects terminal-like speed and precision. No display fonts in labels or buttons.

- **Stack**: `system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, Helvetica, Arial, sans-serif`
- **Scale**: Fixed rem scale for UI stability.
  - Heading 1: `1.875rem` (30px), bold, tracked tight (`-0.02em`)
  - Heading 2: `1.5rem` (24px), bold
  - Heading 3: `1.25rem` (20px), semibold
  - Body Text: `1rem` (16px), regular
  - Small / Labels: `0.875rem` (14px), medium

## Layout
- **Container**: A clean dashboard frame with a top header and a two-column layout.
- **Left Column**: Telemetry charts, interactive upload, parameter knobs, and calculation options.
- **Right Column**: Interactive Three.js 3D Tensor canvas rendering floating nodes.
- **Responsive Behavior**: Collapses to a single-column layout on mobile viewports.

## Motion & Transitions
Transitions are snappier than brand marketing flows, keeping the user in the analytical cockpit.
- **Default Transition**: `150ms cubic-bezier(0.16, 1, 0.3, 1)` (ease-out-expo)
- **Active State Hover**: Smooth scale-up and glowing box-shadow transitions.
- **Reduced Motion**: Under `@media (prefers-reduced-motion: reduce)` or via the global UI switch, all particle spins, collapses, and scale transitions are replaced by instant crossfades.
