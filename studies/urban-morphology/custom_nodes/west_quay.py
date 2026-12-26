"""West Quay. Camera-specific reprojection, calibrated for two 1536 x 1024 plates.
Drop this file into ComfyUI/custom_nodes and restart the local server.
The two planes are the east face of B and its front return. No model downloads.
"""
import torch
import torch.nn.functional as F


class WestQuayView:
    @classmethod
    def INPUT_TYPES(cls):
        return {"required": {
            "reference": ("IMAGE",),
            "return_plate": ("IMAGE",),
            "opening": ("INT", {"default": 15, "min": 12, "max": 18, "step": 1}),
        }}

    RETURN_TYPES = ("IMAGE", "MASK", "IMAGE")
    RETURN_NAMES = ("View", "Edit support", "B depth")
    FUNCTION = "project"
    CATEGORY = "West Quay"

    def project(self, reference, return_plate, opening):
        if any(tuple(im.shape) != (1, 1024, 1536, 3) for im in (reference, return_plate)):
            raise ValueError("Use the supplied 1536 x 1024 RGB plates, one frame per input.")
        if not 12 <= opening <= 18:
            raise ValueError("The two plates cover widths from 12 to 18 m.")

        device = reference.device
        y, x = torch.meshgrid(torch.arange(1024, device=device, dtype=torch.float32),
                              torch.arange(1536, device=device, dtype=torch.float32), indexing="ij")

        # S1 looks south. On the long wall u - cx = f * (opening - 6) / z.
        # Invert this for the source. At the return, z is constant instead.
        scale = (opening - 6) / 12.0
        u = 768 + (x - 768) / scale
        corner = 768 + (1388 - 768) * scale
        roof = torch.where(u < 1121, 330 - (u - 1026) * 128 / 95,
                           torch.where(u < 1218, 202., (20 + (1388-u) * 182 / 170).clamp(min=20)))
        foot = 720 + (u - 1026).clamp(0, 362) * 59 / 362
        dist = torch.minimum(torch.minimum(y - roof, foot - y), x - (768 + 258 * scale))
        # Quantise the support before writing a mask to ensure that zero in a PNG
        # means exactly zero in the float composite. The 18 m view gets only the common front return.
        cover = torch.round(((dist + 1.5) / 3).clamp(0, 1) * 255) / 255
        alpha = cover if opening != 18 else cover * (x >= 1388)

        def sample(image, px, py):
            grid = torch.stack((px * (2 / 1535) - 1, py * (2 / 1023) - 1), -1)
            out = F.grid_sample(image.movedim(-1, 1), grid[None], mode="bilinear",
                                padding_mode="border", align_corners=True)
            return out.movedim(1, -1)

        # Front-on plate tie points, measured at the coping and the pavement.
        left, top, bottom = 1073., 20., 779.
        front_u = left + (x - corner) * (1535 - left) / (1535 - 1078)
        front_v = top + (y - 20) * (bottom - top) / (779 - 20)
        face = sample(reference, u, y)
        front = sample(return_plate, front_u, front_v)
        patch = torch.lerp(face, front, (x - corner + .5).clamp(0, 1)[..., None])
        view = torch.where(alpha[..., None] > 0, torch.lerp(reference, patch, alpha[..., None]), reference)
        # Approximate inverse axial distance on B only, for a local conditioning pass.
        # This is deliberately black outside B. The two corner depths are 53 and 22 m.
        inv = (x - 768) / (1152 * (opening - 6))
        depth = cover * (.24 + .76 * ((inv - 1/53) / (1/22 - 1/53)).clamp(0, 1))
        return view.clamp(0, 1), alpha[None], depth[None, :, :, None].expand(-1, -1, -1, 3)


NODE_CLASS_MAPPINGS = {"WestQuayView": WestQuayView}
NODE_DISPLAY_NAME_MAPPINGS = {"WestQuayView": "West Quay / Passage width (m)"}

