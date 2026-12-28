# Frontend Verification — 2026-11-30

Environment: headless Google Chrome 158 via the Chrome DevTools Protocol,
against a temporary local API on `127.0.0.1:8034` with the real embedding index
and host Ollama (`llama3.2:1b`).

No frontend code was changed for this verification.

## Viewports

Each viewport loaded `http://127.0.0.1:8034/widget/` with the real layout.

| Viewport | Overflow | Welcome | Composer | Send | Suggestions |
|---|---:|---|---|---|---:|
| 360x800 | 0 px | yes | yes | yes | 4 |
| 390x844 | 0 px | yes | yes | yes | 4 |
| 768x1024 | 0 px | yes | yes | yes | 4 |
| 1280x800 | 0 px | yes | yes | yes | 4 |
| 1440x900 | 0 px | yes | yes | yes | 4 |

Overflow is `max(documentElement.scrollWidth, body.scrollWidth) - innerWidth`.

Screenshots: `viewport_360.png`, `viewport_390.png`, `viewport_768.png`,
`viewport_1280.png`, `viewport_1440.png` in this directory.

## Mobile drawer (390px)

| Check | Result |
|---|---|
| Open button sets `drawer-open` | yes |
| Scrim becomes visible | yes |
| `aria-expanded` becomes `true` | yes |
| Focus moves into the sidebar | yes |
| Escape closes the drawer | yes |
| Escape hides the scrim | yes |
| `aria-expanded` returns to `false` | yes |
| Escape restores focus to the open button | yes |
| Scrim click closes the drawer | yes |

## Chat and actions (1280px)

| Check | Result |
|---|---|
| Question sent and streamed | yes |
| One user message and one assistant message | yes |
| Citation chips rendered | 5 |
| Source card rendered | 1 |
| Action buttons | Copy, Helpful, Not helpful, Regenerate |
| Helpful toggles `aria-pressed="true"` | yes |
| Regenerate completes without error | yes |
| New Conversation clears messages and restores the welcome screen | yes |
| Stop interrupts generation | yes (`Response interrupted. Retry`) |
| Retry completes the interrupted answer | yes |
| Copy reports `Copied` / `Answer copied.` | yes |
| Browser page errors or uncaught exceptions | 0 |

## Limitations

- The check used headless Chrome, not a physical mobile device or Safari.
- Visual inspection covered the welcome screen at three widths; chat and action
  behavior were verified through DOM state, not pixel screenshots.
- The admin dashboard was checked separately through HTTP status codes.
