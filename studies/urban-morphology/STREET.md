# West Quay · S1 / Street study

This kit reproduces the 12 m street composite, its mask and the RGB difference. It includes four input PNGs and the 24-node graph for ComfyUI 0.50.0. No custom nodes, model checkpoints, API key or external image service are required to run this stage.

[Website](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/) · [Full source and 3D geometry](https://github.com/goykalov/goikalov-architecture/tree/main/studies/urban-morphology)

## Run in ComfyUI

1. Copy the four PNGs from the kit's input directory into your ComfyUI input folder. You can also run `python tools/stage_inputs.py "PATH/TO/ComfyUI/input"`. This helper checks for name conflicts first.
2. Drag `workflow/04_street.json` into the UI and click Run. The 18 m view is the fixed reference. The output folder UrbanMorphology receives street_matched (12 m), street_area (mask) and street_delta (absolute RGB difference).
3. For an automated run, start ComfyUI on localhost and use `python tools/run.py street` from the kit directory. Add `--port 8000` if needed. The script stages inputs itself and writes a new runs subfolder. It uses the standard Python library.
4. To verify the API output folder, install Pillow and NumPy in a Python environment and run `python tools/verify_street.py runs/YOUR_RUN_FOLDER`. The reference counts are in records/street_audit.json. The test compares raw PNG samples and treats any unequal RGB channel as a changed pixel.

For a local MCP client, install the Python MCP SDK (tested with 1.29.0) and run `python tools/test_mcp.py street`. The package contains just the street graph. The recorded MCP session also inventories optional aerial graphs in the full repository. Their missing weights do not affect the street run.

## What the graph does

The source model and the two generated images share a camera brief. The graph registers a right-hand strip in the raw 12 m proposal to the projected building corner. The strip from x = 840 to 1536 is resampled from 696 to 672 pixels and aligned to the right edge. This moves the far brick corner from about x = 875 to x = 898. Two projected masks cover both locations of B. A rectangle on the lower right includes its reflection on the wet pavement. The graph grows this union by 12 px, blurs with radius 10 px and sigma 4, then clips alpha below 1%. It inserts this region into the 18 m image and measures the result.

The two input images are OpenAI image generations based on separate Blender views. The graph reproduces registration and compositing from those inputs. It does not regenerate the photographs. The plan is the dimensional reference. A zero difference outside the matte does not certify geometry inside it.

## Source views

S1 stands at (0, 5, 1.65) m, looking south with a 27 mm lens on a 36 mm sensor, vertical shift 0.102. Horizontal angles are calculated between the two nominal quay corners, 53 m south of S1. They describe the opening between buildings, ignoring landscaping, trim and people. To regenerate the masks and the model views, use Blender 4.3.2 from a working copy.

    blender -b -P geometry/build.py -- base street
    blender -b -P geometry/build.py -- revision street
    blender -b -P geometry/build.py -- revision river

These commands replace the corresponding local model renders and masks. The evening river view and aerial interpretation are independent from the street composite. Their prompt briefs and the street briefs are recorded in records/image_briefs.md.

