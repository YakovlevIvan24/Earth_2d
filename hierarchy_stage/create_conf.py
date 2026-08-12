import json
import math
from pathlib import Path

import numpy as np


ROOT = Path(__file__).resolve().parent
GRIDS = ROOT / "grids"
INTERPOLATION = ROOT / "interpolation"


def factory(grid):
    return f"""        [factory]
            name = RectGridFactory
            size = {grid['nx']}, {grid['ny']}, 1
            origin = {grid['x0']}, {grid['y0']}, 0
            spacing = {grid['h']}, {grid['h']}, 1
{grid.get('refinement_config', '')}        [/factory]"""


def physical_grid(grid_id, grid, source=False):
    corrector = ""
    if source:
        corrector = f"""            [corrector]
                name = PointSourceCorrector2D
                compression = 1
                eps = {2 * grid['h']}
                coords = {PARAMS['source_x']}, {PARAMS['source_y']}, 0
                axis = 1
                [impulse]
                    name = FileInterpolationImpulse
                    [interpolator]
                        name = PiceWiceInterpolator1D
                        file = ricker.txt
                    [/interpolator]
                [/impulse]
            [/corrector]
"""
    return f"""    [grid]
        id = {grid_id}
        [node]
            name = ElasticMetaNode2D
        [/node]
        [material_node]
            name = ElasticMaterialMetaNode
        [/material_node]
        [material]
            c1 = {PARAMS['c_p']}
            c2 = {PARAMS['c_s']}
            rho = {PARAMS['rho']}
        [/material]
{factory(grid)}
        [schema]
            name = ElasticRectSchema2DRusanov3
        [/schema]
        [fillers]
            [filler]
                name = RectNoReflectFiller
                axis = 0
                side = 0
            [/filler]
            [filler]
                name = RectNoReflectFiller
                axis = 0
                side = 1
            [/filler]
            [filler]
                name = RectNoReflectFiller
                axis = 1
                side = 0
            [/filler]
            [filler]
                name = RectNoReflectFiller
                axis = 1
                side = 1
            [/filler]
        [/fillers]
        [correctors]
{corrector}        [/correctors]
    [/grid]
"""


def receiver_grid(grid):
    return f"""    [grid]
        id = receivers
        [node]
            name = ElasticMetaNode2D
        [/node]
        [material_node]
            name = ElasticMaterialMetaNode
        [/material_node]
        [material]
            c1 = {PARAMS['c_p']}
            c2 = {PARAMS['c_s']}
            rho = {PARAMS['rho']}
        [/material]
        [factory]
            name = BINGridFactory
            size = 1, {PARAMS['receiver_count']}, 1
            path_x = grids/x_receivers.bin
            path_y = grids/y_receivers.bin
            path_z = grids/z_receivers.bin
        [/factory]
        [schema]
            name = DummySchema
        [/schema]
        [fillers]
        [/fillers]
        [correctors]
        [/correctors]
    [/grid]
"""


def interpolation_contact(source, target, path, predictor, corrector):
    return f"""    [contact]
        name = RectGridInterpolationCorrector
        grid1 = {source}
        grid2 = {target}
        interpolation_file = interpolation/{path}
        predictor_flag = {str(predictor).lower()}
        corrector_flag = {str(corrector).lower()}
        axis = 0
    [/contact]
"""


def write_config(name, dt, steps, coarse, patch=None, hierarchy=False):
    grids = physical_grid("coarse", coarse, source=True)
    contacts = ""
    receiver_source = "coarse"
    vtk_grids = "coarse"
    if patch is not None:
        grids += physical_grid("patch", patch)
        contacts += interpolation_contact("coarse", "patch", "coarse_patch.txt", True, False)
        contacts += interpolation_contact("patch", "coarse", "patch_coarse.txt", False, True)
        receiver_source = "patch"
        vtk_grids = "coarse, patch"
    grids += receiver_grid(coarse)
    contacts += interpolation_contact(receiver_source, "receivers", f"{receiver_source}_receivers.txt", False, True)

    auto_refine = "auto_refine = false\n" if hierarchy else ""
    config = f"""verbose = true
dt = {dt}
steps = {steps}
{auto_refine}
[grids]
{grids}[/grids]

[contacts]
{contacts}[/contacts]

[initials]
[/initials]

[savers]
    [saver]
        name = StructuredVTKSaver
        grids = {vtk_grids}
        path = output/{name}/vtk/%g_%s.vtk
        order = 3
        save = {PARAMS['vtk_save']}
        params = v
        norms = 1
    [/saver]
    [saver]
        name = GnuplotSaver
        grids = receivers
        path = output/{name}/receivers/vx_%s.txt
        order = 1
        save = {PARAMS['save']}
        params = vx
        norms = 0
    [/saver]
[/savers]
"""
    (ROOT / f"{name}.conf").write_text(config)


def write_interpolation_config(name, source, target, config):
    text = f"""$main = {source}
$overset = {target}
$main_config = "./{config}"
$overset_config = "./{config}"
ghost = 0
id_from = $main
id_to = $overset
out_file = "./interpolation/{name}.txt"
@include(@concat("../../inc/", $interpolation, ".inc.cfg"))
[grid_from]
    @include($main_config, @concat("grids/grid[id=", $main, "]/factory"))
[/grid_from]
[grid_to]
    @include($overset_config, @concat("grids/grid[id=", $overset, "]/factory"))
[/grid_to]
"""
    (ROOT / "interpolation_cfg" / f"{name}.cfg").write_text(text)


with (ROOT / "params.json").open() as stream:
    PARAMS = json.load(stream)

GRIDS.mkdir(exist_ok=True)
INTERPOLATION.mkdir(exist_ok=True)
(ROOT / "interpolation_cfg").mkdir(exist_ok=True)

h = PARAMS["spacing"]
refinement = PARAMS["refinement"]
coarse_dt = PARAMS["cfl"] * h / PARAMS["c_p"]
fine_dt = coarse_dt / refinement
coarse_steps = math.ceil(PARAMS["T"] / coarse_dt) + 1
fine_steps = math.ceil(PARAMS["T"] / fine_dt) + 1

def grid_size(length, spacing):
    return round(length / spacing) + 1


coarse = {
    "nx": grid_size(PARAMS["domain_width"], h),
    "ny": grid_size(PARAMS["domain_height"], h),
    "x0": 0,
    "y0": 0,
    "h": h,
}
fine_h = h / refinement
patch_width = PARAMS["patch_width"]
patch_height = PARAMS["patch_height"]
domain_width = PARAMS["domain_width"]
domain_height = PARAMS["domain_height"]
patch = {
    "nx": grid_size(patch_width, fine_h),
    "ny": grid_size(patch_height, fine_h),
    "h": fine_h,
    "x0": (domain_width - patch_width) / 2,
    "y0": (domain_height - patch_height) / 2,
}

coarse_hierarchy = dict(coarse, refinement_config=f"            timeRefinement = {refinement}\n            is_refined = true\n")
patch_hierarchy = dict(patch, refinement_config="            timeRefinement = 1\n            is_refined = true\n")

write_config("rect", fine_dt, fine_steps, coarse_hierarchy, patch_hierarchy, hierarchy=True)
write_config("rect_no_tr", coarse_dt, coarse_steps, coarse, patch)
write_config("rect_no_patch", coarse_dt, coarse_steps, coarse)

receiver_y = np.linspace(patch["y0"] + 0.25 * patch_height, patch["y0"] + 0.75 * patch_height, PARAMS["receiver_count"])
np.full(PARAMS["receiver_count"], patch["x0"] + 0.75 * patch_width, dtype=np.float32).tofile(GRIDS / "x_receivers.bin")
receiver_y.astype(np.float32).tofile(GRIDS / "y_receivers.bin")
np.zeros(PARAMS["receiver_count"], dtype=np.float32).tofile(GRIDS / "z_receivers.bin")

write_interpolation_config("coarse_patch", "coarse", "patch", "rect.conf")
write_interpolation_config("patch_coarse", "patch", "coarse", "rect.conf")
write_interpolation_config("patch_receivers", "patch", "receivers", "rect.conf")
write_interpolation_config("coarse_receivers", "coarse", "receivers", "rect_no_patch.conf")

t = np.linspace(0, PARAMS["T"], fine_steps)
f0 = 0.5
delay = 3.0
ricker = (1 - 2 * (np.pi * f0 * (t - delay))**2) * np.exp(-(np.pi * f0 * (t - delay))**2)
np.savetxt(ROOT / "ricker.txt", np.column_stack((t, ricker)), fmt="%.9e")

print(f"coarse: {coarse['nx']} x {coarse['ny']} = {coarse['nx'] * coarse['ny']} nodes")
print(f"patch: {patch['nx']} x {patch['ny']} = {patch['nx'] * patch['ny']} nodes")
print(f"dt coarse={coarse_dt}, dt fine={fine_dt}")
