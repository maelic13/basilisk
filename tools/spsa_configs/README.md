# Registered tune surfaces

A surface is `config_<name>.json`: for each coordinate its seed (`value`), range and
`step`, the unit of "a step" in every reading. `tools/colosseum.py spsa --surface
<name>` makes the runner's tune file from it for each run, and
`python tools/spsa_surface.py <name> --ceiling 6000` shows that file with the seeds that
lack two steps of room. Two files beside a surface are optional: `fixed_<name>.json`,
the options both arms hold beside those of `tools/project.json`, and
`clock_<name>.json`, another control than `3+0.03`.

The surfaces come from the engine's own tables. Never edit one:

```powershell
python tools/generate_spsa_surface.py                     # the search tables' surfaces
python tools/generate_spsa_surface.py --check
python tools/generate_spsa_surface.py --rule7c <surface>  # one tune's surface
```

The step is `max(2, round((max - min) / 16))`. A tune is one run under PLAN rule 7c to a
registered ceiling, the perturbation twice the step where the seed has the room and
graded down to one step where it has not; the production shape is 15 slots × 30 games
an iteration at `r_end` 0.00155.

`config_b67.json`, `config_c6.json`, `config_c85.json` and `config_d1.json` with
`fixed_d1.json` are the surfaces of finished tunes (BAS-S61, BAS-E69, BAS-S69, BAS-S74),
kept as they were fitted. The engine has moved on, so they are not generated again.
`<name>_surface.txt` lists what each chose, and `d1_clock_options.h` keeps the clock's
options as they were then, for the tests. The clock's seeds were not the engine's
defaults, which `engine_default` states.
