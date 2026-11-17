# Material Symbols (subset)

The UI icons come from Material Symbols, Google's open source icon set.

- Name: Material Symbols Outlined (variable font)
- Upstream: https://github.com/google/material-design-icons (`variablefont/`),
  also published at https://fonts.google.com/icons
- Version: font version 2.981
- License: Apache License 2.0, see [LICENSE](LICENSE)

## Local modifications

`MaterialSymbolsOutlined-subset.woff` is not the upstream file. It was made
from `MaterialSymbolsOutlined[FILL,GRAD,opsz,wght].ttf` with
[`tools/build_icon_font.py`](../../tools/build_icon_font.py), which:

- keeps only the 73 glyphs that the frontend uses,
- removes the ligature tables, because the icons are addressed by code point,
- pins the variation axes to FILL 1, GRAD 0, opsz 24 and wght 500,
- adds a note about these changes to the font's description field, and
- saves the result as WOFF.

The same script writes `frontend/icons.css`. Run it again after adding or
removing an icon in the frontend.
