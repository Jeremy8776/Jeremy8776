# The pictures on the profile

The profile is one picture: three links, the projects two in a row, and a hello. Nothing here runs on a
timer. Run it by hand, look at the result, then commit.

```
python tools/make_all.py               every scene
python tools/make_all.py veil craft    only these
python tools/readme.py                 the README, with the links and the alt texts
```

**Do not edit `README.md` by hand.** Change the words in `readme.py`. The gaps between the pictures are inside the pictures: `cards.py`
adds them. Run it after a change to one scene, or use `make_all.py`, which does it for you.

You need Python 3.11 or later with Pillow, NumPy, fontTools and uharfbuzz, the free fonts Figtree and Cascadia Mono, and
`ffmpeg` for the opening. The Translater tile takes its Chinese letters from Microsoft YaHei, which comes with Windows. On
Jeremy's PC all of the Python parts are in `C:\Users\jerem\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`.

| File | Makes | What happens |
|---|---|---|
| `scene_opening.py` | `opening.webp` | A campaign film, and the camera pulls back until it plays inside the name. `CUTS` says which seconds are used |
| `scene_craft.py` | `craft.webp` | One Craft app after another fills the scene, with the animal of its own icon |
| `scene_veil.py` | `veil.svg` | The letters talk on a call. Then you see what everyone else gets: noise |
| `scene_aimodeldb.py` | `aimodeldb.svg` | The list runs past, stops, and one row opens into the name |
| `scene_groundjump.py` | `groundjump.svg` | "Press every button." The droplet does |
| `scene_reshell.py` | `reshell.svg` | One line of a text file changes, and the desktop follows |
| `scene_armoze.py` | `armoze.webp` | The O is drawn as a zone, then a route |
| `scene_tiles.py` | four small `.svg` | Rust UI Live, Translater, Cairn, ParkMap |
| `scene_ending.py` | `credits.svg`, `hello.svg`, `link-*.svg` | The credits, a hello and three links |
| `cards.py` | `assets/cards/` | The scenes of the grid, the links and the wide banners again, with a clear edge around them |
| `scene_banners.py` | `banners/` | Wide banners for the READMEs of Rust UI Live, Translater, Cairn, ParkMap and the Craft launcher. |

The profile shows the four wide project banners from `banners/`. The Craft launcher's one is only for that repo. Each project has its
own copy of its banner at the top of its README, so copy the file there again when you change a scene. The opening, the small tiles and
the credits are not on the page now, but their scripts still work, and the wide banners use parts of the tiles.

The rest is shared: `common.py` (sources, sizes, colours), `letters.py` (words as outlines), `svg.py` (animated SVG),
`pixels.py` and `webp.py` (animated WebP), `terrain.py` (the made-up land under ARMOZE), `droplet.py` (Groundjump's droplet, from the app's own formulas).

## Rules that are easy to break

- **SVG where possible, WebP only for film, engravings and the map.** GitHub shows an SVG as a picture: no scripts, no
  fonts and no other files inside. So words are outlines, and everything is drawn with shapes.
- **Every scene must also be a good still picture**, for people who ask for less motion. An SVG does this by itself. A WebP
  has a second file, `*-still.webp`.
- **Every project scene and banner is 1200 by 620**, the size of Groundjump (`HIGH` in `common.py`). `cards.py` stops if two in a
  row are not equally tall.
- **No words smaller than 42 units** of a scene that is 1200 wide. `svg.py` stops with an error. Smaller words cannot be
  read on a phone. In a row of two, a phone shows the names, but the line below each name is too small to read there.
- **Use real logos and icons from the project's repo.** The Craft app icons are MIT or Apache-2.0. The ArtCraft logo and "A"
  mark have their own licence, which does not allow use here.
- Sources are fetched once into `_inputs/`, which git ignores. Delete the folder to fetch them again.

## Preview

`gh api markdown -f mode=gfm -f context=Jeremy8776/Jeremy8776 -f text="$(cat README.md)"` gives the page as GitHub makes it.
Do not use `mode=markdown`: it takes linked `<picture>` tags apart, which the real page does not.
