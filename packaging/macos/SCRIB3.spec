from pathlib import Path

from PyInstaller.utils.hooks import collect_data_files, copy_metadata
from _pyinstaller_hooks_contrib.utils.mypy import find_mypyc_module_for_dist

package = Path(SPECPATH)
root = package.parents[1]
version = (package / "VERSION").read_text().strip()
data = [(str(root / "scrib3" / name), "scrib3/" + name)
        for name in ("assets", "fonts", "presets")]
data += collect_data_files("ezdxf") + collect_data_files("vpype")
data += copy_metadata("vpype", recursive=True)

analysis = Analysis(
    [str(package / "launcher.py")],
    pathex=[str(root)],
    datas=data,
    hiddenimports=["PIL._tkinter_finder", *find_mypyc_module_for_dist("tomli")],
    excludes=["pytest"],
)
archive = PYZ(analysis.pure)
executable = EXE(
    archive, analysis.scripts, [], exclude_binaries=True,
    name="SCRIB3", console=False, upx=False,
)
directory = COLLECT(executable, analysis.binaries, analysis.datas, name="SCRIB3", upx=False)
app = BUNDLE(
    directory, name="SCRIB3.app", icon=str(root / "scrib3/assets/logo.png"),
    bundle_identifier="com.github.jcricha007.scrib3",
    version=version,
    info_plist={
        "CFBundleVersion": version,
        "LSMinimumSystemVersion": "15.0",
        "NSHighResolutionCapable": True,
    },
)
