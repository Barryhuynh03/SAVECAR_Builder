# SAVECAR_builder: guide

**Version 0.0.13.** Design a GTA VI car on your PC, see it in 3D, and take it into the game as a share code.

SAVECAR_builder is an add-on for [Save Garage](https://github.com/NotHGM/save-garage), the GTA VI save editor. You pick a car, change its parts by hand or let a style build it, and get an `SGV2` code. Save Garage imports that code into your save.

> **Unofficial.** This is not Save Garage. It uses Save Garage's engine and a modified version of its 3D viewer, and NotHGM does not make, check or support it.
> Based on Save Garage by NotHGM (https://github.com/NotHGM/save-garage)

## Features

### Tune by hand
- One row per part, in groups: body, wheels, paint, interior, lights, engine and more.
- Search with or without accents, by other names of a part ("muffler", "wing"), by colour ("gold rims") or by hash, best match first. Pinned favourites, undo, redo and reset.
- The car's colour comes first under Paint. Long colour lists have swatches and groups by hue.
- New here? **Try it on any car** on the empty page picks a car and tunes it.
- Rims sorted by kind: street, race, high end, muscle, lowrider, donk, off-road, steel and others.
- Point at a part or a car name to see it in a small 3D window, with the part's hash. A click copies the hash.
- **Wheels** has sliders for ride height, wheel spacing, camber and tyre width, for the whole car or front and rear apart, and six quick stances. A note says when you go further than players do.
- **Body** has a button for the full bulletproof set. The three parts are also in lists of their own.
- **Car specs** shows the stock car's numbers and compares it with another car.

### The 3D view's background
- **Background**, under the car: a tuning **workshop** in the afternoon or in the evening, a small **garage** or plain **black**. Your choice is kept.
- The workshop needs the most of a graphics card, black the least. On a phone or with little memory the garage comes first, and black takes over if the graphics memory runs out.
- A long van or truck gets a larger garage.

### Click a part in the 3D view
- Point at the car: the part under the mouse lights up and says its name and what is on it now.
- Left-click it and its list opens beside the car. In a narrow window, such as on a phone, press **Change part** first.
- Doors, wings, bumpers and the body open the body paint, headlights and tail lights their tint.
- **Hide** it to look behind it. This changes the picture only, never the code.
- **Back to stock** or **Take off the car** changes the build itself. Undo brings it back.

### The camera follows the part
- Open a part in the list and the camera flies to it, and the part lights up for a moment. Colours, stance and places with nothing fitted yet work too.
- Close the part and the camera goes back to where it was, unless you turned the car yourself.
- **Follow part**, under the car, turns this on and off. Your choice is kept.

### Springs and steering
- **Steer**, under the car, turns the front wheels right, then left, then straight. The arms, dampers and the steering wheel move with them.
- With another ride height or quick stance the body drops onto its new springs and settles. How soft depends on the kind of suspension the car has.
- Both are only for looking and never go into a code. A system set to reduced motion skips the movement.

### Compare with stock
- **Compare with stock**, under the car, shows the stock car on the left of a line and your build on the right. Drag the line, or use the arrow keys.
- You can keep changing parts while it is open. **Esc**, the same button or another camera view closes it.
- It needs a car with a high-quality set or a model kept by Save Garage.

### Random builds by style
- Street, drift, track, drag, off-road, rally, VIP, lowrider, donk, retro, show car, murdered out, police and rat rod.
- Each style has its own rules for rims, tyres, ride height, camber, body kit, materials and colours, and knows which kinds of car it suits.
- One colour scheme per car, by the usual rules of colour harmony: the paint first, then black, grey, metal and carbon, then one accent that goes with the paint (the same hue, a neighbour, the opposite on the colour wheel, a third of the wheel away, or gold and bronze). The accent stays small: calipers, stitching and one place outside. The line under the button says which harmony it is.
- One set of materials per car, so one build does not mix five kinds of carbon.
- Three or four **kinds** within a style, such as OEM Plus, JDM, Euro and Street Racer. Each press gives another kind, and a batch goes through all of them.
- **Example cars**: paste the SGV code of a car you like and random builds of that style follow its stance, wheels and parts. Only names and numbers are kept, never the code or the plate. It can be turned off.
- Camber, wheel spacing, tyre width and ride height, front and rear, on every road car, and a 75° steering angle.
- The tool has also learned from 24 cars that players shared: what they change in each style, and what they leave stock.
- Wide bodies: the '90 Elegy, '88 Comet and Dubsta wear theirs in the styles it suits. Growler, Animus, Lowline, V-STR, Carbonizzare, Coquette D10, Vectre, APOC, Feroci, Woodland, Hellion, Aleutian and Granger can borrow one when borrowing is on. A few more offer one in the **Body Kit** list, for a pick by hand. Borrowed ones are experimental.
- Lock the parts you like and build the rest again, or make up to 15 cars at once.

### Police and emergency cars
- 95 cars on 17 models: the game's own 43 police and rescue cars, and 52 with another department's livery.
- All 80 police liveries are named by department. The department's light set goes with its livery.
- Police Riot, Granger, Blast and one Ambulance have no plain build in Save Garage. They are built on their police version.
- A **Police** tab holds the livery, light set, light bar, siren, scanner and Police spec. It links to photos of the liveries on GTA Wiki.
- The Montagne's police versions cannot be refuelled or modded in the game (reported by another player).

### Borrow parts from other cars
- Up to 4 or 8 parts per random build, from at most two or three similar cars.
- Suggestions: parts of other cars that suit the chosen style, with the reason.
- 4,062 parts are measured on 157 cars: the list says how many centimetres a part is off, the best first. **Find a better fit** lists parts of the same kind that sit better.
- **Fitted by players** marks a part of another car that the game kept on this one.
- A check over your own 3D files says which borrowed parts sit right, as a report you can save.
- Take a spoiler, diffuser or other part from another car, if your car has a slot for it.
- The game places a part by its mount point and a code cannot move it. SAVECAR_builder measures the 3D files of both cars, warns when a part would hang in the wrong place, and random builds skip those parts.

### Famous cars
- Every named build of the game that Save Garage knows, 267 in all, on one page: press **Famous cars** at the top.
- Search by the name of the build or the car, or filter by kind and class. **Copy code** takes it as it is; **Open** lets you tune on from there.
- With 3D files of your own, **View in 3D** shows the build itself, beside the list.
- A picture marked **3D picture** was taken in the tool. **Photo of the plain car** means there is no picture of that build yet.
- Aircraft are left out: a code would park one in a garage, and the game may refuse such a save.

### Ready-made versions and codes
- Start from ready-made versions of a car that Save Garage knows, and change any part. Everything else stays.
- 1,687 factory builds of the game for 213 cars are in the same list.
- Read and make Save Garage studio codes (`SGT3`) as well.
- Import `SGV1` and `SGV2` codes from other people: one, several, or a whole chat message.
- Saved builds are kept in a file on your PC, with a backup of the state before the last change.

### Languages
Vietnamese, English, Spanish, Simplified Chinese, Portuguese and French. Part names stay in English, as in the game. Better wording is welcome.

## Install (Windows)

You need **Save Garage 1.59.0 or later** (tested with 1.67.0 and 1.68.0). It brings the engine and Python; nothing else has to be installed.

Follow the [step-by-step install guide with pictures](install.md). In short: install the `.exe` version of Save Garage, copy `savecar_builder` and `SAVECAR_builder.bat` into its `app` folder (`%LOCALAPPDATA%\Programs\Save Garage\app`), and run `SAVECAR_builder.bat`.

**Back up your save before you import a code**, and try one car first.

Coming from **Car Builder**, this tool's first name? Your saved builds and learned cars are copied over at the first start. To keep your list of 3D sources too, copy `config.json` from the old `car_builder` folder into `savecar_builder`.

## 3D files

No 3D models are included. Without them you can still tune cars and make codes, and many vehicles show a picture instead. Use the **3D files** button to add a folder or `.zip`:

| Kind of file | What you see |
|---|---|
| High-quality set (`<car>.glb` with `<car>_parts.opts.json`) | The car with every part you pick |
| [SixNG](https://github.com/holdmysocks/SixNG) export or a single `<car>.glb` | The whole car as in the file: paint, tint and wheels change, parts do not |

The 3D files window lists the vehicles that have no 3D file yet.

Use files from your own copy of the game, or files you are allowed to use.

### Models kept by Save Garage

For a vehicle without files in `mm-hq`, SAVECAR_builder can show the model that Save Garage itself keeps on your PC. Set `"models3d": {"cache": true}` in Save Garage's `config.json` (in its data folder), start Save Garage again and open the vehicle there in 3D once. This needs an official release of Save Garage. SAVECAR_builder only reads that folder and asks savegarage.dev for nothing. It keeps its own copy of those vehicles in its data folder (`models3d`, beside your saved builds), when it starts and when you open one, so you don't have to open them in Save Garage again. Such a vehicle is one of the game's own configurations; a part you pick shows only if its model was kept too. The models are not part of this project and must not be shared with it.

## Known limits

- The author has run it on Windows and imported builds on a PS5, and both work. Automatic tests run against Save Garage's own engine. More testers are welcome.
- Some of the extra part choices are experimental: the game may not show every one.
- Tyre decal prints, police and aircraft liveries and livery patterns are not drawn. They are still in the code.
- Some vehicles can be viewed but not made into a code, because Save Garage does not support them.

## How it works

`server.py` runs a small local server (`127.0.0.1` only) with Save Garage's own Python. For a code, `make_car_code.py` lets Save Garage's engine build the car on a throw-away save and export it, so parts the engine refuses never get into a code.

| File in `savecar_builder/` | Role |
|---|---|
| `server.py` | Local server: cars, parts, code export and import |
| `make_car_code.py` | Makes one code with Save Garage's engine |
| `data.json`, `data.py` | Data of all cars and parts, and its reader |
| `random_builder.py` | Random builds |
| `style_rules.py` | What each style looks like, one block per style |
| `kinds.py` | The kinds of build within a style |
| `learn.py` | Example cars that random builds follow |
| `taste.py`, `taste.json` | What players choose in each style |
| `restraint.py`, `restraint.json` | What players leave stock |
| `paint.py`, `paint.json` | Colours and paint finishes |
| `wide.py` | Wide bodies and the cars that can borrow one |
| `studio.py` | Save Garage studio codes |
| `stock.py`, `plainstock.py` | The stock build of each car; the ordinary build of the 27 cars whose only one in Save Garage is a one-off |
| `policeparts.py`, `policepics.py` | The Police tab and its links to photos |
| `kept.py` | Reads the 3D models Save Garage kept on this PC |
| `colours.py` | One colour scheme per car: the paint, neutrals and one accent that goes with it |
| `palette.py` | One set of materials per car |
| `borrow.py`, `floats.json` | Which parts of other cars fit |
| `assets3d.py` | Finds and reads 3D files in folders and zips |
| `fits.py`, `fits.bin` | How far off its place each borrowed part lands |
| `unsold.py` | Rims that no shop sells; which coat of the car a "Painted" takes |
| `sliders.py`, `armour.py` | The steps behind the sliders; the bulletproof parts |
| `carfacts.py`, `carfacts.json` | Car specs, factory builds, quick stances, parts players have fitted |
| `files.py` | Writes files whole or not at all |
| `sg_ui.py` | Save Garage's viewer with small fixes (`web/patches`), and its pictures |
| `saves.py` | Saved builds file |
| `index.html`, `web/i18n.js`, `web/find.js` | The page, its texts and its search |
| `web/backdrops.js`, `web/backdrops/` | The rooms behind a car: our own, no game models |
| `web/viewer-*.js`, `web/hqspec.js` | The 3D views, clicking on parts and the camera's flights |
| `web/zones.js` | Where on a car a part sits, by its name |

### Tests

Run them inside Save Garage's `app` folder:

    python savecar_builder/tests/test_server.py      (also test_files, test_import, test_configs, test_more_parts, test_borrow, test_police, test_style_rules, test_kept, test_learn, test_paint, test_colours, test_studio, test_taste, test_policeparts, test_wide, test_codes, test_random, test_disk, test_carfacts, test_sliders, test_fits, test_armour, test_plainstock, test_names)
    node --test savecar_builder/tests/hqspec.test.mjs savecar_builder/tests/find.test.mjs savecar_builder/tests/zones.test.mjs savecar_builder/tests/carrig.test.mjs

## Changes

- **0.0.13** (27 December 2026): fixes of random builds.
  - They leave alone again what players leave alone. Chassis paint, fuel tank, bumper trim, stickers and brake calipers had come to change on nearly every car.
  - Show cars and drag cars can have tinted tail lights, and street cars the grip tyres that players fit.
  - A seed gives another car than in earlier versions.
- **0.0.12** (27 December 2026): real materials, springs and steering in 3D.
  - Tyres, seats, carpets and brake discs have scanned surfaces. Picked colours stay as they are.
  - The car stands on its own suspension: **Steer** turns the front wheels, and the body settles on its springs when the stance changes. Motorcycles have forks and a swing arm.
  - The afternoon sun in the workshop no longer turns black tyres and dark paint brown.
- **0.0.11** (27 December 2026): new backgrounds and truer colours in 3D.
  - The workshop and the garage are made anew. The workshop has two lights, afternoon and evening, and a frame of lamps over the car, so that you see the part you change.
  - A part is shown in exactly the code of its colour. Interior stitching and most brake caliper colours never showed before, and a bumper stayed as it was under Anodized Red.
  - When the 3D can't show a pick, its row says why: the car has no spot for that colour, a file is missing, or the game's data gives no colour code. The share code holds the part all the same.
  - 1,234 parts have a better name. "Paint Wear 141" is Red · #8A0B00, "Caliper 33" is Imponte · Red, and options called "Black Metal" that take the body's paint are called Painted. Colours known by name only have a swatch.
  - Random builds no longer pick colours that the data has no value for.
  - Colours look like the picked ones before every background: each room's own tint is taken out of the light on the car. Before black, purple looked nearly black.
  - Small painted pieces such as the fuel door take the paint with the rest of the car. They had stayed grey. Rims and bodies have shade where parts meet.
  - The edges of windows, lamps and handles are smooth in the workshop once the picture stands still.
  - "Police part 3" has its name: the police spotlight on the windscreen pillar.
- **0.0.10** (27 December 2026): fix. A car stands on the floor in 3D. With some parts it hung in the air, because the floor followed the lowest piece of the car and not its tyres.
- **0.0.9** (27 December 2026): fix. 44 ready-made police cars wear the paint of their own department. They had kept that of the car they were made from: a Vice City Montagne was black, a Leonard County Lowline white. Seven of the Bison 1800 no longer have the lift, the snorkel and the coloured light of the Alpha Bison. **If you made a code for a police car from one of these before, make it again.**
- **0.0.8** (27 December 2026): fix. In 3D every zone of a rim shows the colour picked for it. On many cars a zone kept the colour of its shine, whatever was picked. Codes were always right and need not be made again.
- **0.0.7** (27 December 2026): fixes. A clicked part no longer shines through the bonnet and the doors in 3D. Random showcars keep the camber and track width learned from players, which a suspension kit used to throw away, and can wear drift tyres. Four police rims have their real names. Liveries made of stickers only show on 3D models kept by Save Garage. A seed can give another car than before.
- **0.0.6** (26 December 2026): fixes. 27 cars, among them the '90 Elegy, Cypher, Dominator and '65 Chino, now start from the ordinary stock car: until now they started from one of the game's one-off cars, whose parts and paint stayed in the code. **If you made a code for one of these cars before, make it again.** In **Compare with stock** the stock car has the right size on screens scaled to 125% or 150%. Clicking quickly from car to car no longer holds up the 3D view. A seed gives another build than before on those 27 cars.
- **0.0.5** (26 December 2026): the 3D view is for working, not only for looking. The part under the mouse lights up and says its name, one click opens its list, and the camera flies to a part you open in the list. **Compare with stock** shows the stock car and your build in one picture, with a line to drag. Pieces of the car such as windows, lights and doors have names in all six languages.
- **0.0.4** (25 December 2026): **Famous cars**, 267 named builds of the game on one page, with pictures, search and a 3D view. Cars that Save Garage has no plain build of, such as the Ruiner and the Jugular, now start from a ready-made one instead of being view only. Fixed: on police cars and other ready-made cars a part taken off again gives back the one that car came with, and a change elsewhere no longer resets the highlight of the second paint colour.
- **0.0.3** (25 December 2026): fixes. One set of rims and one part per axle on a car, lent parts can always be taken off again, police cars go back to their stock rims, the line under a build names its real colours, and cars open faster in 3D. A seed can give a slightly different car than before.
- **0.0.2** (25 December 2026): three backgrounds for the 3D view: a tuning workshop, a small garage and black.
- **25 December 2026**: 47 more rims for cars that no Mod shop sells: retro, industrial, truck, police and factory ones. The list says which car of the game comes with a rim, or that none does; random builds leave them alone. A "Painted" part now says which paint of the car it follows: the car's colour, the second or the third.
- **25 December 2026**: easier to use. Search knows other names of a part and shows the best match first; the car's colour stands first, with swatches and colour groups; a button to try the tool on any car; the message after a copy says where the code goes; notes on a car in plain words. Fixed: a black floor under cars with an underglow, false warnings about a car's own parts, parts with the same name, an empty line in the 3D files window, the main button out of sight in low windows.
- **25 December 2026**: colours in balance, not one colour. A random build now gets an accent by the rules of colour harmony (contrast, neighbouring hues, triad, metal), shown on the calipers, the stitching and one place outside. Showcars and donks dare more, luxury and retro cars less. Fixed: sills, grilles and handles could take the car's third paint coat, such as a red sill on a white car; the light under a car now goes with its colour. The same seed gives other colours than before.
- **24 December 2026, evening**: colours of random builds. The paint comes first and the rest follows it, so a build no longer mixes colours that have nothing to do with each other. Doors, wings, boot and bumpers keep the paint, sports seats match the cabin, and a theme you pick is kept to. A seed gives another car than before.
- **24 December 2026**: stance sliders and quick stances, measured fit of borrowed parts, factory builds, bulletproof set, car specs and part hashes. Codes no longer lose parts, 3D no longer fills the memory, and a damaged file no longer wipes the learned cars. The random builds were corrected too, so a seed gives another car than before.
- **0.0.1**: first version under this name. It grew out of Car Builder 0.3.1. New since then: the Police tab, studio codes, wide bodies, what the tool learned from players, better paint and materials, and fewer needless parts.

## Credits

- **[Save Garage](https://github.com/NotHGM/save-garage)** by NotHGM: the engine and the 3D viewer. If you like it, support its author at https://savegarage.dev/support
- **[zemabinks/save-garage](https://github.com/zemabinks/save-garage)**, an unofficial version: extra part tables and viewer fixes.
- **[gta6-hash-database](https://github.com/NotHGM/gta6-hash-database)** by NotHGM (MIT): the game's own names of rims that no shop sells.
- **[Vice Versa](https://github.com/RH-J3/vice-versa-app)** by RH-J3: the way the car specs and factory builds came here, and the ordinary stock builds of 27 cars. Specs: **[LeonidaPedia](https://leonidapedia.wiki)**. Factory builds: Florinida and **[Kerosene](https://github.com/ACDevkit/Kerosene)**. Driven wheels: **[DriveBay](https://github.com/ImWeeabooTrash/DriveBay)** by ImWeeabooTrash.
- **[Garage Studio](https://github.com/sketchy-mike/Garage-Studio)** by sketchy-mike, from Predatuh: the quick stances. **[Astra XO](https://github.com/jazzbuzz/astraxo-gta6-save-editor)** by JazzBuzz: parts players have fitted.
- **LeeXDA21** and **RH-J3**, in Save Garage #397 and #395: the bulletproof parts.
- **[jeantimex/showroom](https://github.com/jeantimex/showroom)** (MIT): ideas for the 3D rooms, such as baked light and a mirror floor.
- **[GTA VI Explorer](https://six.mics.dev)** by Mic Scripts: pictures of 24 vehicles, shown from that site with a link and not copied.
- **[GTA Wiki](https://gta.wiki)**: photos of police cars, shown from that site with a link and not copied.

## Licence

GNU GPL v3 with the additional terms in NOTICE. See LICENSE and NOTICE in the repository.

Not made, approved or endorsed by Rockstar Games or Take-Two Interactive.
