# Contributing

Ideas, bug reports and pull requests are welcome.

## Never upload

- 3D models, textures or other game files (`.glb`, `mm-hq` sets)
- Save files, or your `config.json`
- Other people's car codes without their permission

Pull requests with any of these are closed.

## Sharing a car to learn from

Open an issue with the code (`SGV2-...` or `SGT3...`) of a car **you** built, its style, and its kind if you know it, such as `street, JDM`. Issues are public, so change the plate first if you don't want it seen.

The project keeps only counts from it: stance numbers, part names and what was left stock. Drift, off-road, rat rod and every style without cars yet help most: track, rally, luxury, lowrider, donk, retro, stealth and police.

## Help with 3D, without sending models

Game models can't be shared here, but what you measure and see can:

- **Have 3D files?** Open **3D files > Check borrowed parts on this PC's 3D files**, press **Start**, then **Download report**. It holds only names and numbers.
- **Tried a borrowed wide body in the game?** Post a screenshot with the car, style and seed.
- **Missing a car in 3D?** **Keep 3D models** saves the ones you open in the official Save Garage, on your own PC only.

[Send a report or screenshot](https://github.com/Barryhuynh03/SAVECAR_Builder/issues/new?template=fit-report.yml). Please don't attach or link `.glb` files or `mm-hq` sets. Those issues are closed.

## Reporting a bug

Open an issue with the car, the style, the **seed** and the version shown at the top of the page. The seed lets others make the same build again. If the game showed something else than the 3D view, a screenshot helps most.

## Changing how a style looks

| To change | Edit |
|---|---|
| Rims, tyres, suspension, materials of a style | `savecar_builder/style_rules.py` |
| The kinds within a style, such as JDM or Euro | `savecar_builder/kinds.py` |
| Colours | `savecar_builder/paint.py` |
| Page texts and translations | `savecar_builder/web/i18n.js` |

Run the tests before you send a pull request. The [guide](docs/guide.md#tests) says how.

## Using this work elsewhere

You may, under the GPL-3.0 and the terms in [NOTICE](NOTICE). In short:

1. Keep the line `SAVECAR_builder by Barryhuynh03 (https://github.com/Barryhuynh03/SAVECAR_Builder)` in your README and in your program's credits.
2. Say that yours is a modified version.
3. Publish your source under the GPL-3.0 too.
4. Keep Save Garage's notice as well: parts of this work come from it.

If a feature from here goes into Save Garage or another project, please also list Barryhuynh03 as a contributor. That is a request, not a licence term.
