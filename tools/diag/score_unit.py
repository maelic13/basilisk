"""Printed scores back to the search's internal units.

Builds from 1.12.0 on print an evaluation as 100 v / a(m), with a(m) set by the
root's material (`src/win_rate.h`), so that +100 wins half the games. Earlier
builds printed v itself. The readers' score limits were set in internal units;
turning the newer scores back keeps one set of limits for both, and a band
means the same advantage in every read.

The constants were fitted again for 1.13.0. A game played by 1.12.0, or by a build
before 1.13.0's release, needs that build's source, or its scores come back about 5%
low: `git show v1.12.0:src/win_rate.cpp > FILE`, then `--win-rate-source FILE`.
"""

from __future__ import annotations

import pathlib
import sys

REPO = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(REPO / "tools"))
import numpy as np  # noqa: E402
import wdl_fit  # noqa: E402

SOURCE = REPO / "src" / "win_rate.cpp"
# From here up a printed cp is a tablebase result, which is never scaled
# (`format_info_line`, src/search_root.cpp).
TABLEBASE_PRINTED = 20000 - 128


class WinRateScale:
    """The scale of the engine built from `source`."""

    def __init__(self, source: pathlib.Path = SOURCE) -> None:
        self.source = pathlib.Path(source)
        self.even, _ = wdl_fit.source_constants(self.source.read_text(encoding="utf-8"))

    def internal(self, printed: int, material: int) -> int:
        """`printed` in internal units, to about one: the engine rounded it."""
        if abs(printed) >= TABLEBASE_PRINTED:
            return printed
        return round(printed * float(np.polyval(self.even, wdl_fit.scaled(material))) / 100.0)
