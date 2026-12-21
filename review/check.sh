#!/bin/bash
set -eu
cd "$(dirname "$0")/.."
if flatpak info org.kicad.KiCad >/dev/null 2>&1; then
    cli() {
        flatpak run --filesystem="$PWD" --command=kicad-cli org.kicad.KiCad "$@"
    }
    cli version
    cli pcb drc --output review/v2.drc FPV_RC_Carrier_46x32_v2.kicad_pcb
    cli pcb drc --output review/fixture.drc review/fit_fixture.kicad_pcb
    cli sch erc --output review/carrier.erc review/carrier_v4.kicad_sch
    cli pcb drc --schematic-parity --output review/carrier.drc review/carrier_v4.kicad_pcb
    grep 'Found ' review/*.drc
else
    echo 'KiCad pending'
fi
if flatpak info org.freecad.FreeCAD >/dev/null 2>&1; then
    flatpak run --filesystem="$PWD" --command=sh org.freecad.FreeCAD -c '
        cd "$1"
        ls /app/bin | grep -i freecad
        cmd=$(command -v FreeCADCmd || command -v freecadcmd || command -v freecad)
        "$cmd" -c "exec(open(\"freecad/Enzo_FPV_v4.py\").read())"
    ' sh "$PWD"
    cat review/fit.json
else
    echo 'FreeCAD pending'
fi
