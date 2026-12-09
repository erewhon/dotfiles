Copy of `mods/herdr-md/` from herdr-md by ryanthedev, https://github.com/ryanthedev/herdr-md,
commit 0feca76. MIT licensed: see LICENSE (marked.js has its own, marked.LICENSE.md).

Changed here, in `main.js` only, each place marked `dotfiles:`:
- Linux stand-ins for macOS tools: `xdg-open` for `open`, ImageMagick `identify` for `sips`.
  (`pbcopy` is left as is: these dotfiles ship a `pbcopy` in ~/.local/bin on Linux.)
- Journal mode, `props: { journal: true }`: the viewer follows today's work journal of the focused
  pane's project and shows it newest entry first. The layout's Journal column uses it.
