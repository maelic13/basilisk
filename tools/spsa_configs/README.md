# Generated search SPSA surface

`config_search.json`, `colosseum/search.tune.toml`, and
`colosseum/search.run.toml` are generated from `src/search_params.h`:

```powershell
python tools/generate_spsa_surface.py
python tools/generate_spsa_surface.py --check
```

The generator preserves X-macro order and derives the integer step as
`max(2, round((max - min) / 16))`. The checked-in surfaces carry one step at
2,000 iterations, the shape of the blocks already played; they are kept so
those registrations name an exact surface. Never edit a generated surface.

A tune under PLAN rule 7c is one run to a registered ceiling. Its tune file is
generated for that ceiling, the perturbation twice the step where the seed has
the room and graded down to one step where it has not:

```powershell
python tools/generate_spsa_surface.py --rule7c <surface> --ceiling 6000 `
  --output tools/spsa_configs/colosseum/<tune>.rule7c.tune.toml
./tools/spsa_colosseum.ps1 -Engine <engine.exe> -ExpectBench <bench> `
  -Tune tools/spsa_configs/colosseum/<tune>.rule7c.tune.toml `
  -Seed <seed> -Dir tools/results/<tune>
```

The clock's surface carries its own run file, because its tune holds options off
their defaults on both arms. `d1_surface.txt` names every clock option of the
header once, as fitted, `SET` at a value or `FIXED`, and the generator refuses a
file that leaves one out:

```powershell
python tools/generate_spsa_surface.py --rule7c d1 --ceiling 6000
python tools/generate_spsa_surface.py --rule7c d1 --ceiling 6000 --check
```

It writes `colosseum/d1.rule7c.tune.toml` and `colosseum/d1.run.toml`; the tune
names the second with `-RunFile`. That fit is finished and its result is in the
header, so the generator now refuses its surface, as it should:
`d1_clock_options.h` keeps the options as they were then, for the tests.

The production shape is 15 slots × 30 games per iteration at `r_end` 0.00155,
read at 2,000 iterations and every 1,000 after it by `tools/spsa_read.py`.
The generated JSON holds the same surface; the finished
blocks' readings were taken against it.
