#!/usr/bin/env -S PYTHONPATH=../../../tools/extract-utils python3
#
# SPDX-FileCopyrightText: 2024 The LineageOS Project
# SPDX-License-Identifier: Apache-2.0
#

from pathlib import Path

from extract_utils.fixups_blob import (
    blob_fixup,
    blob_fixups_user_type,
)
from extract_utils.fixups_lib import lib_fixups

from extract_utils.main import (
    ExtractUtils,
    ExtractUtilsModule,
)
from extract_utils.utils import file_path_sha1

# These local builds cannot be recovered from a stock dump.
PRESERVED_BLOBS = (
    'vendor/firmware/onsemi/lc898124ep3-guacamoleb-semco.bin',
    'vendor/lib/hw/audio.primary.msmnile.so',
)

namespace_imports = [
    'vendor/oneplus/sm8150-common',
    'hardware/oplus',
    'hardware/qcom-caf/sm8150',
    'vendor/qcom/opensource/display',
]

blob_fixups: blob_fixups_user_type = {
    (
        'odm/lib64/libarcsoft_dualcam_bokeh_api.so',
        'odm/lib64/libarcsoft_dualcam_refocus_left.so',
        'odm/lib64/libarcsoft_dualcam_refocus_preview.so',
        'odm/lib64/libarcsoft_dualcam_refocus_right.so',
    ): blob_fixup()
        .add_needed('libshims_arcsoft_dualcam.so'),
}  # fmt: skip


class GuacamolebModule(ExtractUtilsModule):
    def parse(self, regenerate, section):
        super().parse(regenerate, section)
        pins = {
            f.dst: f.hash for group in self.proprietary_files
            for f in group.file_list.all_files if f.dst in PRESERVED_BLOBS
        }
        self.preserved = []
        for dst in PRESERVED_BLOBS:
            if not pins.get(dst):
                raise SystemExit(f'Pin {dst} in proprietary-files.txt')
            path = Path(self.vendor_path, 'proprietary', dst)
            if not path.is_file() or file_path_sha1(path) != pins[dst]:
                raise SystemExit(f'Restore the pinned prebuilt at {path}')
            self.preserved.append(path)

    def cleanup(self, skip_firmware=False):
        data = {path: path.read_bytes() for path in self.preserved}
        try:
            super().cleanup(skip_firmware)
        finally:
            for path, content in data.items():
                path.parent.mkdir(parents=True, exist_ok=True)
                path.write_bytes(content)

    def process_file(self, file, *args, **kwargs):
        if file.dst in PRESERVED_BLOBS:
            return True
        return super().process_file(file, *args, **kwargs)


module = GuacamolebModule(
    'guacamoleb',
    'oneplus',
    namespace_imports=namespace_imports,
    blob_fixups=blob_fixups,
    lib_fixups=lib_fixups,
    add_firmware_proprietary_file=True,
)

if __name__ == '__main__':
    utils = ExtractUtils.device_with_common(
        module, 'sm8150-common', module.vendor
    )
    utils.run()
