# Neon graphic theme — source-of-truth reference specification

This document is part of the implementation contract. Do not treat the reference as a request to recolor the stock Happ+/JSON screen.

## Mode separation
- `mode=graphic` and `mode=json` are mutually exclusive rendering modes.
- `graphic_theme_id=neon` selects the independent Neon main-screen layout.
- `mode=json` must use the original Happ+ layout and JSON styling only.
- Preserve the saved JSON configuration when switching modes. Never clear or overwrite the user's saved JSON payload as a side effect of selecting Neon.
- Neon may reuse existing connection, server-selection, subscription, and settings actions/data, but must not inherit the JSON screen's visual card hierarchy.

## Extracted reference assets
The extraction script `tools/extract_neon_reference.py` creates these files in `theme-assets/neon/`:

| Asset | Meaning | Intended use |
|---|---|---|
| `background.png` | Clean dark navy-to-purple/teal background | Full main-screen background |
| `power_rings.png` | Transparent cyan/purple outer neon ring | Ring artwork around power control |
| `power_face.png` | Diagnostic dark center disk | Reference only; keep live power state native |
| `power_button.png` | Transparent ring crop | Ring overlay only, not a complete button |
| `server_card_1.png` … `server_card_5.png` | Five individual reference server-card shells | Card backgrounds; do not stretch one card across all rows |
| `server_card_shells.png` | Combined server card shell extraction | Inspection/reference |
| `subscription_card.png` | Subscription card shell | Card background only; no text baked in |
| `crop_top_controls.png` | Top settings/palette/add controls | Layout and spacing reference |
| `crop_power_button.png` | Power control region | Position, size and ring reference |
| `crop_section_header.png` | Section header region | Vertical spacing reference |
| `crop_subscription_cards.png` | Subscription block | Card proportions and text placement reference |
| `crop_server_cards.png` | Server list region | Row height, spacing and selection treatment reference |
| `preview.png` | Background + power face + ring composite | Visual sanity check |

## Required screen composition
1. Top row: settings control at upper left; palette and add controls at upper right.
2. Large centered power control below the top row. Use the extracted transparent ring artwork. Keep the actual power action, connected/disconnected state, and connected-time text live and native.
3. Subscription information in its own dark rounded card below the power area. Keep quota, expiry, subscription ID, and actions as live text/views; no divider may cross text.
4. Server list below the subscription card. Each row has its own rounded dark shell, flag/name/subtitle, and chevron. Selected state uses a cyan accent, never a white stripe. Use per-card extracted shells as visual references/assets, not a generic JSON row treatment.
5. The list must stop above the bottom action/control region. It must not overlap or cover the AI/helper or other bottom buttons. Verify on a real device at the reference aspect ratio and a smaller viewport.
6. Background remains visible between the power control, subscription card, and server list; preserve the reference's generous vertical spacing.

## Hard acceptance criteria
- With Neon selected, the screenshot must visibly have its own layout and card composition, not the stock JSON screen with a background and ring painted over it.
- Switching back to JSON restores the original JSON screen and saved JSON content.
- Selecting Neon does not change JSON colors, values, or stored content.
- Power, server selection, subscription actions, settings, and add controls remain functional.
- Capture screenshots in both modes and compare against the reference before calling the implementation complete.

## Important implementation boundary
Extracted PNGs are visual source assets, not proof that the screen is implemented. A successful APK build is not visual validation. Do not claim completion without checking the actual installed screen.
