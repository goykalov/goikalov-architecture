# Grigorii Goikalov · Computational Architecture

[Portfolio](https://goikalov-architecture.grisagojkalov.chatgpt.site/) · [Григорий Гойкалов — проекты и контакты](https://goikalov-architecture.grisagojkalov.chatgpt.site/ru/) · [Portfolio PDF](https://goikalov-architecture.grisagojkalov.chatgpt.site/portfolio.pdf)

I use drawings and 3D surveys to build parametric models in Rhino and Grasshopper. For *Nalichnik*, I used depth maps from those models to guide ornament generation in ComfyUI, then tested the relief in a 1:10 print.

[![The Nalichnik scale model](dist/images/link-modelcover.jpg)](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/nalichnik/)

## Selected work

- [Nalichnik](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/nalichnik/) — depth conditioning and additive fabrication, with V. Pivaev
- [Chamya](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/chamya/) — a floodplain house on branching timber supports
- [Northern Hemiun](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/hemiun/) — an anamorphic installation on permafrost
- [Garnet Bracelet](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/garnet/) — a double-height interior, with Kirill Zakhlebaev
- [Koporye Fortress](https://goikalov-architecture.grisagojkalov.chatgpt.site/work/koporye/) — a survey reconstructed from roughly 3,000 photographs
- [Selected drawings](https://goikalov-architecture.grisagojkalov.chatgpt.site/drawings/)

## Local preview

The static site is committed in `dist/`. Serve that directory at the root of a local HTTP server.

```sh
python3 -m http.server 8000 --bind 127.0.0.1 --directory dist
```

Open [the English portfolio](http://127.0.0.1:8000/) or [the Russian profile](http://127.0.0.1:8000/ru/).

## Editing

Run `python3 render.py` from the repository root after changing project data or templates. The generator uses the Python standard library. It writes the HTML pages, favicon, sitemap and robots.txt. Image dimensions and responsive variants are listed in `dimensions.json`. CSS, JavaScript, the PDF, fonts, images and video live directly in `dist/`.

The canonical URLs point to the public portfolio. Keep `ROOT` in `render.py` in sync with the primary domain and the sitemap dates with the actual page changes. Search engine verification files are deployment-specific.

Manrope is distributed under the [SIL Open Font License](dist/fonts/OFL.txt). Project credits are listed on the individual pages.
