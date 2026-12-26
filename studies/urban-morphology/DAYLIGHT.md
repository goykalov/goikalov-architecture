# West Quay / Street study

One crossing, seven passage widths. I would develop the 15 m option. It gives a 16.1° view between the riverside corners of blocks B and D, while retaining a 15 m strip to the west. The precedent is the pair of granite landings on [Lieutenant Schmidt Embankment](https://mostotrest-spb.krti.gov.spb.ru/embankments/naberezhnaya-lejtenanta-shmidta) in Saint Petersburg. This is an independent study on an invented 164 × 120 m parcel. The model has no cadastral or survey data.

[Interactive comparison](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/) · [All seven 3DMs](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Rhino.zip) · [Study sources](https://github.com/goykalov/goikalov-architecture/tree/main/studies/urban-morphology)

## Try the width control

Tested in ComfyUI 0.50.0 on CPU. Graph 05 needs no checkpoint. The two plates were generated with OpenAI from Blender views. The daylight comparison uses those files and one custom ComfyUI node. The graph reprojects the wall for each width. It does not generate seven independent streets.

1. Copy `custom_nodes/west_quay.py` into the active ComfyUI `custom_nodes` directory. The node uses the PyTorch install supplied with ComfyUI. Restart ComfyUI.
2. Copy `input/um_daylight.png` and `input/um_return.png` into ComfyUI's input directory. Keep the names.
3. Drag `workflow/05_daylight.json` onto the canvas. Change **opening** in the centre node. Queue the graph. It writes a view, a support mask, an inverse-depth image of B and an RGB difference under `output/UrbanMorphology`.
4. Look for the far brick corner, then switch to the source. The woman, bicycle and limestone block should remain still. At narrow widths the brick wall hides the two people at the right of the railing.

## From the crossing to the corner

The lens is 27 mm on a 36 mm gate. At 1,536 px across, the focal length in pixels is 1,152. Camera S1 looks due south from (0, 5, 1.65) m. The left-hand corner of the opening is 6 m east of the axis. The right-hand one is (width − 6) m west of it. Both are 53 m south of S1.

- Horizontal opening angle in radians = atan(6 / 53) + atan((width − 6) / 53).
- West boundary clearance in metres = 30 − width. The area estimate sums the twelve wing footprints multiplied by their storey counts.
- An image point on the long wall moves from u to 768 + (u − 768) × (width − 6) / 12. The front return sits on a plane at 22 m and translates separately. The vertical coordinates stay fixed.
- The depth output describes block B only. Values outside B are black. The near plane is white and the far corner is 0.24. This is a local conditioning image for graph 06.

The roof and sill lines are measured on the supplied plates. The mapping assumes two flat planes, a stationary camera and diffuse daylight. It does not solve reveals, shadows or reflections in 3D. New camera positions need new tie points. The separate wet-paving study in graph 04 includes a reflection mask.

## Run from Python

Start a local ComfyUI server on 127.0.0.1:8188. Set COMFY_PORT for a different port. From the extracted kit directory, use a Python environment with NumPy and Pillow.

    python -m pip install numpy Pillow
    python tools/passage.py --width 15
    python tools/passage.py

The last command queues seven jobs. Each job uploads the two fixed inputs by content hash, updates the API prompt and embedded UI widget together, and retrieves the output PNGs. Each run creates a fresh folder under `runs/`. The script stops on out-of-range widths, area changes, edits to protected pixels or an edge discrepancy over four pixels.

The mask check counts any 8-bit RGB change where the saved support is zero. At 15 m, 1,185,468 pixels are protected. The far-edge check reads the first half-intensity sample of the local far-plane value on row 530 and compares it with the pinhole projection. It tests the position of one edge in the control image. Neither test measures the accuracy of the full facade. Use the PNGs for comparison. WebP previews use lossy compression.

## MCP

    python -m pip install "mcp==1.29.0"
    python tools/test_mcp.py passage 15

The client starts the local stdio server in `tools/urban_mcp.py` and calls `revise_passage` with `width_m`. The tool accepts whole metres from 12 to 18, returns plan measures and file hashes, and uses the same local API as the sweep. The 15 m files from both routes matched byte for byte on the reference installation. The session log includes the availability check for the full repository. The FLUX weights were absent in this daylight session. The earlier FLUX pass has separate records.

## One small material test

Graph 06 samples a 512 px crop of the 18 m view and its matching depth output. The two runs use the same seed (2407), prompt, sampler (DPM++ 2M, Karras), ten steps, CFG 5.5 and depth strength 0.85 through 90% of the schedule. Only denoise changes. Use the first two entries in `records/weights.json` in the checkpoints and controlnet folders respectively. No weights are bundled.

    python tools/run.py material
    python tools/run.py copper

Inspect the horizontal joints and window mullions at 0.49 and 0.72. Both are exploratory samples. The seven street views all use the same brickwork.

## What's included

The daylight ZIP contains graphs 05 and 06, their inputs, code, geometry parameters and run records. The Rhino ZIP includes the three-dimensional models and the optional Grasshopper component. The full source directory on GitHub includes the Blender generator, earlier aerial studies and the wet-paving test. Geometry and code were developed with AI assistance.

