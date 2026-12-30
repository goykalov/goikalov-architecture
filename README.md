# Grigorii Goykalov · Computational Architecture

[Portfolio on GitHub Pages](https://goykalov.github.io/goikalov-architecture/) · [Григорий Гойкалов — проекты и контакты](https://goykalov.github.io/goikalov-architecture/ru/) · [Portfolio PDF](https://goykalov.github.io/goikalov-architecture/portfolio.pdf)

I use drawings and 3D surveys to build parametric models in Rhino and Grasshopper. For *Nalichnik*, I used depth maps from those models to guide ornament generation in ComfyUI, then tested the relief in a 1:10 print.

[![The Nalichnik scale model](dist/images/nalichnik-brick.jpg)](https://goykalov.github.io/goikalov-architecture/work/nalichnik/)

## Selected work

- [Urban Morphology](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/) — a passage to the harbour on Vasilyevsky Island. [OSM site plan](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/#plan) · [Rhino and GeoJSON](dist/work/urban-morphology/West_Quay_Site.zip) · [Custom ComfyUI node](studies/urban-morphology/custom_nodes/west_quay.py) · [Reproduce the comparison](studies/urban-morphology/DAYLIGHT.md) · [Models and run records](studies/urban-morphology/)
- [Nalichnik](https://goykalov.github.io/goikalov-architecture/work/nalichnik/) — depth conditioning and additive fabrication, with V. Pivaev
- [Garnet Bracelet](https://goykalov.github.io/goikalov-architecture/work/garnet/) — a double-height interior, with Kirill Zakhlebaev
- [Northern Hemiun](https://goykalov.github.io/goikalov-architecture/work/hemiun/) — an anamorphic installation on permafrost
- [Chamya](https://goykalov.github.io/goikalov-architecture/work/chamya/) — a floodplain house on branching timber supports
- [Baroque Atelier](https://goykalov.github.io/goikalov-architecture/work/baroque-atelier/) — ten studies of three halls and [interactive relief drawings](https://goykalov.github.io/goikalov-architecture/work/baroque-atelier/#guides) from the [team's Python and Grasshopper project](https://github.com/goykalov/baroque-atelier)
- [Koporye Fortress](https://goykalov.github.io/goikalov-architecture/work/koporye/) — a survey reconstructed from roughly 3,000 photographs
- [Artworks](https://goykalov.github.io/goikalov-architecture/drawings/)

## Local preview

The static site is committed in `dist/`. Serve that directory at the root of a local HTTP server.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the English portfolio](http://127.0.0.1:8000/) or [the Russian profile](http://127.0.0.1:8000/ru/).

## Editing

Run `python3 render.py` from the repository root after changing project data or templates. The generator uses the Python standard library. It writes the HTML pages, favicon, sitemap and robots.txt. Image dimensions and responsive variants are listed in `dimensions.json`. CSS, JavaScript, the PDF, fonts, images and video live directly in `dist/`.

GitHub Pages serves the contents of `dist/` from the root of the `gh-pages` branch. The `main` branch holds the build script and source files. After rebuilding, publish the contents of `dist/`, including `.nojekyll`, to `gh-pages`.

The canonical URLs point to the public portfolio. Keep `ROOT` in `render.py` in sync with the primary domain and the sitemap dates with the actual page changes. Keep the Google Search Console verification file in `dist/` unchanged on future deployments. It must remain available at the root of the published portfolio.

### Baroque Atelier

`baroque_atelier.py` reads the saved recipes in `dist/work/baroque-atelier/recipes/`. The ten JPEG views, three Grasshopper definitions and JSON files come from [Barocco Atelier 52e32fa](https://github.com/goykalov/baroque-atelier/tree/52e32fa40bda5b19a039698796aade52ea42f37e). The WebP sizes in `dimensions.json` are responsive previews.

The three unfolded relief plates are prebuilt. To regenerate them, install Sharp for Node.js, check out that revision of Barocco Atelier beside the portfolio and run these commands from the portfolio root.

```sh
python3 atelier_mesh.py ../baroque-atelier/atelier
node atelier_plate.cjs
```

The first command samples the original carving routines in unfolded coordinates and checks the published guide lengths, piece counts and triangle counts for all three zones. The second projects those meshes onto the sheets for the web. Keep the intermediate files `portal.mesh`, `corners.mesh` and `axis.mesh` out of the published site.

Manrope is distributed under the [SIL Open Font License](dist/fonts/OFL.txt). Project credits are listed on the individual pages.
