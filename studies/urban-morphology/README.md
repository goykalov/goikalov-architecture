# Urban Morphology · West Quay

[Interactive case study](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/) · [Illustrated PDF](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay.pdf) · [Workflow kit](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Workflows.zip) · [Rhino kit](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Rhino.zip)

West Quay tests a walk to the harbour on Vasilyevsky Island, Saint Petersburg. The site drawing, interactive 3D model, film and PDF use the mapped shoreline opposite Opochininsky Garden. The earlier ComfyUI series isolates one question. Can a generative image reflect a wider passage without changing the other blocks?

This independent portfolio study was developed with AI assistance using Codex, Blender, rhino3dm and ComfyUI. It is uncommissioned. The full source directory here includes Blender scenes, original outputs and records. The smaller website kits are subsets.

## Five views of the 15 m proposal

[Compare the views and download the graphs](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/#view-graphs) · [Graph diagram](../../dist/work/urban-morphology/views/registration.svg) · [JSON files and input kits](../../dist/work/urban-morphology/views/)

The harbour, passage, courtyard, brick detail and aerial views use the revised site model as a reference for Gemini. Each ComfyUI graph takes the finished view as an input. Its three outputs are an alignment overlay, a composite confined to the visible surface of block B, and a difference image against the model. The geometric measurements below come from the earlier controlled study.

For any one view, unzip the matching kit, copy the three files from `input/` to the ComfyUI input directory and open the JSON workflow. The eleven standard nodes need no checkpoint. The depth map and camera record are supplied for reference. Differences in the camera framing and architectural detail can be inspected with the overlay. The area outside the mask should stay black in the difference output.

## Former Lenexpo grounds · December 2026

[Compare the map and proposal](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/#plan) · [Rhino and GeoJSON, 15 m](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Site.zip)

The 640 × 640 m extract includes 65 mapped building outlines, local streets, paths, greenery and the quay. The alternative replaces halls 1 and 2 and their link. Hall 3 stays. The study boundary is a design choice and carries no cadastral or legal status. Mapped features may differ from current conditions on site.

Shorter wings on A and B make room for Hall 3. D steps back from the diagonal footpath. The 15 m opening leaves 10 m between B and the hall. The model estimates 35,050 m² of gross floor area on 16,895.5 m² of land at the initial heights. One storey across the three wings of B changes that estimate by 1,316 m². Heights of the surrounding buildings come from six height tags and 48 storey counts at 3.2 m per storey. The other eleven buildings use a one-storey proxy.

[harbour.json](geometry/harbour.json) stores local coordinates, the north angle and seven schemes for offline builds. Run python render.py in the repository root to regenerate the page. To update the base geometry, save the [OSM map extract](https://api.openstreetmap.org/api/0.6/map.json?bbox=30.220,59.924,30.255,59.934) as map.json outside the repository. Use a separate environment with the dependencies in [harbour.py](geometry/harbour.py). Run python studies/urban-morphology/geometry/harbour.py map.json from the root and review geometry checks before rebuilding. The two fixed shoreline nodes define local X. The script checks retained footprints and path centrelines for intersections and writes the web snapshot and site ZIP.

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright). The adapted spatial database is distributed under [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/).

The sections below describe the initial 40,006 m² test model. The seven camera tests retain their original image inputs, masks and records. S1 and the two quay corners used for the view angle have the same local coordinates in the fitted model.

## Daylight comparison · 12 to 18 m

The granite steps at Lieutenant Schmidt Embankment in Saint Petersburg were the starting point. My preferred option puts 15 m on each side of B. The current interactive page uses a width-controlled two-plane reprojection calibrated to camera S1.

- [Install the node and repeat the study](DAYLIGHT.md) · [Download the kit](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Daylight.zip)
- [WestQuayView](custom_nodes/west_quay.py) · [UI graph](workflow/05_daylight.json) · [API graph](api/05_daylight.json)
- [Seven API runs](records/daylight.json) · [MCP replay](records/passage_mcp.jsonl) · [Geometry parameters](geometry/passages.json)
- [Facade crop test](workflow/06_material.json) · [0.49 denoise](records/material.json) · [0.72 denoise](records/copper.json)

The seven Rhino models use base, w13, w14, middle, w16, w17 and revision in ascending order. The same names work in the Blender street generator. For instance, run `blender -b -P geometry/build.py -- middle street`. In Grasshopper, use passages.json and set Shift from 0 to 6. The two older endpoints are still in metrics.json.

## Earlier street comparison · Wet paving

[Download the street kit](https://goykalov.github.io/goikalov-architecture/work/urban-morphology/West_Quay_Street.zip) · [Instructions](STREET.md) · [Run record](records/street.json) · [Pixel audit](records/street_audit.json) · [MCP session](records/street_mcp.jsonl)

The wet-paving test uses two OpenAI image generations based on the 12 m and 18 m Blender views. ComfyUI registers the narrow version, combines the two projected silhouettes, includes the reflection zone and locks the rest of the 18 m image. Run the 24-node graph with `python tools/run.py street` or use the included UI graph. No model downloads are required for this stage. The command `python tools/test_mcp.py street` runs it via MCP. The four original aerial tests below remain separate.

## Aerial studies in ComfyUI

1. Start a local ComfyUI server. The tested version was 0.50.0. The aerial workflows use only built-in nodes.
2. Copy the supplied PNGs from `input` into ComfyUI's input directory, keeping their names. Optionally run `python tools/stage_inputs.py "PATH/TO/ComfyUI/input"`. The helper skips identical files and stops at a filename conflict.
3. Drop `workflow/02_local_revision.json` onto the ComfyUI canvas and click Run. The two SD passes are included. The graph merges the projected silhouettes, expands the mask, softens the boundary and composites just that area. Outputs include the final image, saved mask and difference. No model files are needed.
4. Open `workflow/00_projection.json` for the depth-edge overlays on both views. This also needs no weights.
5. With the first two model files installed, use `workflow/01_depth_study.json` for a diffusion pass. Select the matching model and depth images together. To test the effect of ControlNet alone, use the revision inputs both times. Change strength from 0.92 to 0 while keeping the image latent. The comparison is image-to-image in both cases.
6. The fourth graph `03_flux_reference.json` separately tests materials and light using FLUX.2 Klein 4B. This graph uses the three other weights and its own image-reference path.

The workflow folder contains visual graphs, and api contains native request payloads. To recompile them, use `python tools/compile_graphs.py` in a copy of the kit. The script overwrites the ten JSON files using the included minimal node type definitions. For manual loading, start with the workflow JSONs. Embedded PNG metadata may refer to hashed upload names generated during an automated run.

## Automation

The standard-library Python runner targets a local server on 127.0.0.1. It uploads inputs via /api/upload/image, submits prompts via /api/prompt, reads /api/history and saves PNGs from /api/view. No API key or external service is required. Run the commands from the folder containing this README. Python 3.10+ is recommended.

    python tools/run.py check
    python tools/run.py plates
    python tools/run.py local
    python tools/run.py pair --seed 2407
    python tools/run.py no_depth --seed 2407
    python tools/run.py flux

Add `--port 8000` for a server using that port. On Windows, Run_Windows.cmd offers a menu. Each job creates a separate runs folder. The pair job generates both SD passes, then assembles a new composite from the results. The local job uses the supplied pair. Timings include waiting in the queue and polling. A timeout does not cancel a queued job. For interactive runs, choose the specific graph instead of queuing all models at once.

### Model files

Use the indicated subfolders under ComfyUI/models. Filenames must match the graphs. Download only the weights you need, subject to the terms of their source repositories. Weights are excluded. Direct URLs, byte sizes and hashes are in [weights.json](records/weights.json).

- checkpoints · [v1-5-pruned-emaonly.safetensors](https://huggingface.co/stable-diffusion-v1-5/stable-diffusion-v1-5/tree/main)
- controlnet · [control_v11f1p_sd15_depth_fp16.safetensors](https://huggingface.co/comfyanonymous/ControlNet-v1-1_fp16_safetensors/tree/main)
- diffusion_models · [flux-2-klein-4b-fp8.safetensors](https://huggingface.co/black-forest-labs/FLUX.2-klein-4b-fp8/tree/main)
- text_encoders · [qwen_3_4b_fp4_flux2.safetensors](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/tree/main/split_files/text_encoders)
- vae · [flux2-vae.safetensors](https://huggingface.co/Comfy-Org/Flux-2-Klein-4B/tree/main/split_files/vae)

The reference runs used a Linux CPU. For the FLUX run, the text encoder and image stage were queued separately to limit peak memory. The supplied standard graph joins the steps for a single run. The split request payloads are in tools/split_flux. For the two-stage variant on an installation with default output and embeddings folders, start the server and run the first command below. It saves the prompt conditioning and copies it as WestQuay_Preencoded.safetensors into the installation's models/embeddings folder. Restart the local server to release the encoder and refresh the embedding list before the second command. The helper refuses to overwrite a different cached file.

    python tools/flux_stages.py text "PATH/TO/ComfyUI"
    python tools/flux_stages.py image "PATH/TO/ComfyUI"

### Local MCP

Install the MCP Python SDK in a dedicated environment with `python -m pip install "mcp==1.29.0"`. Start ComfyUI. The local stdio server accepts only the documented study stages. Update the absolute paths in this example to match your machine.

```json
{
  "mcpServers": {
    "west-quay": {
      "command": "/absolute/path/to/python",
      "args": ["/absolute/path/to/tools/urban_mcp.py"],
      "env": {"COMFY_PORT": "8188"}
    }
  }
}
```

Run `python tools/test_mcp.py passage 15` to queue a measured street edit. Run `python tools/test_mcp.py` for compare_blocks and check_workflows. Add `plates` to call run_study and save a pair of depth overlays. The records folder includes the actual stdio client session.

## What was checked

- SD 1.5 image-to-image at 512 × 384, seed 2407, eight steps, DPM++ 2M with Karras scheduling, CFG 5.5 and denoise 0.53. ControlNet strength is 0.92 from 0 to 0.92 of the diffusion schedule. The no-depth control keeps the revised source latent.
- The editable region is the union of the two projected block silhouettes at output resolution. Expand by 12 pixels, blur with a radius of 7 and sigma 3, then clip alpha below 1%. In the exported mask, a black pixel must have the same RGB bytes in the original and the composite. See records/audit.json. Install Pillow and NumPy and run `python tools/audit.py` in the full source directory or `python tools/audit.py runs/YOUR_PAIR_FOLDER` after running a new pair.
- This test concerns the final composite. The diffusion image may invent facade details, planting, storeys and street furniture. Use the model for dimensions. FLUX.2 is a separate reference-conditioned edit using four Euler steps. The model family and sampler both change. Expect some variation across runtimes and hardware.

## Original geometry and rendering

geometry/blocks.py defines twelve wings in metres. The area estimate sums the footprint of each wing multiplied by its storey count. Site area is 19,680 m². The estimate excludes facade details and rooftop equipment. No statutory floor area, construction or code compliance is implied. The 3DM files contain closed Breps for massing. Blender adds architectural detail, the public realm, context and lighting. The camera and depth mapping are fixed across both cases. Depth and mask passes use simplified geometry.

Run the following in a copy of the full directory to regenerate the derivatives. The reference environment used Blender 4.3.2 and rhino3dm 9.2.0.

    python geometry/blocks.py
    python -m pip install rhino3dm==9.2.0
    python geometry/export_rhino.py
    blender -b -P geometry/build.py -- base passes
    blender -b -P geometry/build.py -- revision passes
    blender -b -P geometry/build.py -- base final
    blender -b -P geometry/build.py -- revision final
    node tools/clean_metadata.cjs

The last command removes Blender paths and other metadata from the six generated PNGs without touching the compressed pixel stream. Grasshopper users may load geometry/grasshopper.py into a Python 3 component. Its header lists the inputs and outputs. The 3DM files were validated using rhino3dm. The optional Grasshopper component and Windows launcher have not been tested in their native environments.

