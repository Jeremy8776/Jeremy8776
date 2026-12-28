# The pictures on the profile

Two scripts make everything in `assets/`. Nothing runs on a timer: run them by hand, then commit.

```
python tools/make_banner.py
python tools/make_posters.py
```

You need Python 3.11 or later with Pillow, the free Figtree font, and for the banner `ffmpeg` with `libwebp_anim`.
On Jeremy's PC, Pillow is in `C:\Users\jerem\AppData\Local\hermes\hermes-agent\venv\Scripts\python.exe`.

| Script | Makes | From |
|---|---|---|
| `make_banner.py` | `banner.webp`, and `banner-still.webp` for people who want less motion | Three films on the portfolio. `CUTS` says which seconds are used |
| `make_posters.py` | `poster-*.webp` | The banner in each project's own repo. Veil is drawn here, and Craft is a crop of the launcher's screenshot |
| `make_posters.py` | `still-*.webp` | One picture from each portfolio project, listed in `STILLS` |

Sources are downloaded once into `_inputs/`, which git ignores. **When a project gets a new banner, delete `_inputs/` and run
`make_posters.py` again.**

The ArtCraft logo has its own licence that does not allow use on other pages. Do not add it here.
