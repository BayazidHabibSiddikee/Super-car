#!/bin/bash
# Rebuild and review both CAD variants. Nonzero means the design needs work.
set -u
cd "$(dirname "$0")/.." || exit 1
status=0
cli() {
    flatpak run --filesystem="$PWD" --command=kicad-cli org.kicad.KiCad "$@"
}
if flatpak info org.kicad.KiCad >/dev/null 2>&1; then
    cli version || status=1
    cli pcb drc --exit-code-violations --output review/v2.drc FPV_RC_Carrier_46x32_v2.kicad_pcb || status=1
    cli pcb drc --exit-code-violations --output review/fixture.drc review/fit_fixture.kicad_pcb || status=1
    cli sch erc --exit-code-violations --output review/carrier.erc review/carrier_v4.kicad_sch || status=1
    cli pcb drc --schematic-parity --exit-code-violations --output review/carrier.drc review/carrier_v4.kicad_pcb || status=1
    cli sch erc --exit-code-violations --output review/motor_stage.erc review/motor_stage.kicad_sch || status=1
    if cli sch export netlist --format kicadxml --output review/motor_stage.xml review/motor_stage.kicad_sch; then
        python3 review/check_motor_stage.py || status=1
    else
        status=1
    fi
    cli sch erc --exit-code-violations --output review/power_stage.erc review/power_stage.kicad_sch || status=1
    if cli sch export netlist --format kicadxml --output review/power_stage.xml review/power_stage.kicad_sch; then
        python3 review/check_power_stage.py || status=1
    else
        status=1
    fi
    cli sch erc --exit-code-violations --output review/complete_study.erc review/complete_study.kicad_sch || status=1
    if cli sch export netlist --format kicadxml --output review/complete_study.xml review/complete_study.kicad_sch; then
        python3 review/check_complete_study.py || status=1
    else
        status=1
    fi
    cli pcb drc --schematic-parity --exit-code-violations --output review/complete_study.drc review/complete_study.kicad_pcb || status=1
    flatpak run --filesystem="$PWD" --command=python3 org.kicad.KiCad review/check_complete_layout.py || status=1
    cli pcb export step --board-only --force --output review/carrier_v4_board.step review/carrier_v4.kicad_pcb || status=1
    cli pcb export step --board-only --force --output review/complete_study_board.step review/complete_study.kicad_pcb || status=1
    cli pcb export step --force --output review/complete_study_assembly.step review/complete_study.kicad_pcb || status=1
else
    echo 'KiCad is unavailable' >&2
    status=1
fi
if flatpak info org.freecad.FreeCAD >/dev/null 2>&1; then
    for variant in single dual; do
        SUPERCAR_VARIANT="$variant" flatpak run --filesystem="$PWD" --command=FreeCADCmd org.freecad.FreeCAD -c 'exec(open("freecad/Enzo_FPV_v4.py").read())' || status=1
    done
    flatpak run --filesystem="$PWD" --command=FreeCADCmd org.freecad.FreeCAD -c 'exec(open("review/check_board_fit.py").read())' || status=1
    flatpak run --filesystem="$PWD" --command=FreeCADCmd org.freecad.FreeCAD -c 'exec(open("review/check_single_axle.py").read())' || status=1
    python3 review/check_fit.py || status=1
else
    echo 'FreeCAD is unavailable' >&2
    status=1
fi
exit "$status"
