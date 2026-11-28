#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/../.."

case "$(uname -sm)" in
    "Darwin arm64")  asset=SCRIB3-macOS-Apple-Silicon.dmg ;;
    "Darwin x86_64") asset=SCRIB3-macOS-Intel.dmg ;;
    *) echo "Build this disk image on an Apple Silicon or Intel Mac." >&2; exit 1 ;;
esac

work=$(mktemp -d)
mount="$work/mount"
mounted=false
cleanup() {
    if "$mounted"; then
        hdiutil detach -quiet "$mount" || return 1
    fi
    rm -rf "$work"
}
trap cleanup EXIT

python -m PyInstaller --noconfirm --workpath "$work/build" --distpath "$work/dist" packaging/macos/SCRIB3.spec
mkdir "$work/image" "$mount"
mv "$work/dist/SCRIB3.app" "$work/image/"
ln -s /Applications "$work/image/Applications"
hdiutil create -quiet -fs HFS+ -format UDZO -volname SCRIB3 -srcfolder "$work/image" "$work/$asset"
hdiutil verify "$work/$asset"
hdiutil attach -quiet -readonly -nobrowse -mountpoint "$mount" "$work/$asset"
mounted=true
app="$mount/SCRIB3.app"
codesign --verify --deep --strict --verbose=2 "$app"
lipo -verify_arch "$(uname -m)" "$app/Contents/MacOS/SCRIB3"
(cd "$work" && env -u PYTHONPATH -u PYTHONHOME "$app/Contents/MacOS/SCRIB3" --check)
hdiutil detach -quiet "$mount"
mounted=false
mkdir -p dist
mv "$work/$asset" "dist/$asset"
