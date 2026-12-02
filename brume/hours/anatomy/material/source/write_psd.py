"""Run inside the GIMP 3 Python batch interpreter via build-grade.py."""
import json
import os
from pathlib import Path
from gi.repository import Gio, Gimp

work = Path(os.environ["BRUME_PLATE_LAYERS"])
destination = Gio.File.new_for_path(os.environ["BRUME_PSD_PATH"])
offsets = json.loads((work / "offsets.json").read_text())
mode = Gimp.RunMode.NONINTERACTIVE
image = Gimp.file_load(mode, Gio.File.new_for_path(str(work / "base.png")))
image.get_layers()[0].set_name("01 Source plate - ungraded")
for filename, name in [("wall", "02 Wall - cool the reflected cast"),
                       ("glass", "03 Glass - open the dark ribs")]:
    layer = Gimp.file_load_layer(mode, image, Gio.File.new_for_path(str(work / (filename + ".png"))))
    image.insert_layer(layer, None, 0)
    layer.set_offsets(*offsets[filename])
    layer.set_name(name)
    layer.add_mask(layer.create_mask(Gimp.AddMaskType.ALPHA_TRANSFER))
assert Gimp.file_save(mode, image, destination)
proof = Gimp.file_load(mode, destination)
assert (proof.get_width(), proof.get_height()) == (900, 600)
layers = proof.get_layers()
assert len(layers) == 3
assert all(layer.get_mask() is not None for layer in layers[:2])
assert Gimp.file_save(mode, proof, Gio.File.new_for_path(str(work / "psd-composite.png")))
print("PSD reopened; layers and masks:", [(layer.get_name(), bool(layer.get_mask())) for layer in layers])
