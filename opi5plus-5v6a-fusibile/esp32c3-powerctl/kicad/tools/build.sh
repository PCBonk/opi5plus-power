#!/usr/bin/env bash
# Rigenera tutto il progetto KiCad e gli output per JLCPCB.
# Requisiti: KiCad 10 (kicad-cli + modulo python pcbnew), freerouting.
set -euo pipefail
cd "$(dirname "$0")/.."
P=powerctl
python3 tools/gen_project.py .
freerouting --gui.enabled=false -de $P.dsn -do $P.ses -mp 40 >/dev/null 2>&1
python3 tools/finish_pcb.py .

kicad-cli sch erc --severity-all --exit-code-violations -o output/erc.rpt $P.kicad_sch
kicad-cli pcb drc --schematic-parity --refill-zones --severity-error --exit-code-violations -o output/drc.rpt "$PWD/$P.kicad_pcb"

rm -rf output/gerber && mkdir -p output/gerber
kicad-cli pcb export gerbers -o output/gerber/ \
  --layers F.Cu,B.Cu,F.Paste,B.Paste,F.Silkscreen,B.Silkscreen,F.Mask,B.Mask,Edge.Cuts $P.kicad_pcb
kicad-cli pcb export drill -o output/gerber/ --format excellon --excellon-separate-th \
  --generate-map --map-format gerberx2 $P.kicad_pcb
(cd output/gerber && rm -f ../${P}-gerber-JLCPCB.zip && zip -q ../${P}-gerber-JLCPCB.zip *)

kicad-cli sch export pdf -o output/${P}-schema.pdf $P.kicad_sch
kicad-cli pcb export pdf -o output/${P}-montaggio-top.pdf --layers F.Fab,Edge.Cuts --mode-single \
  --include-border-title --scale 2.5 --sp --black-and-white $P.kicad_pcb
kicad-cli sch export bom -o output/${P}-bom.csv \
  --fields 'Reference,Value,Footprint,LCSC,MPN,${QUANTITY}' --labels 'Rif,Valore,Footprint,LCSC,MPN,Qty' \
  --group-by 'Value,Footprint,LCSC' --exclude-dnp $P.kicad_sch
kicad-cli pcb render -o output/${P}-render-top.png --side top -w 1600 --height 1100 --quality high $P.kicad_pcb
kicad-cli pcb render -o output/${P}-render-bottom.png --side bottom -w 1600 --height 1100 --quality high $P.kicad_pcb
kicad-cli pcb export svg -o output/${P}-rame.svg --layers F.Cu,B.Cu,Edge.Cuts --mode-single \
  --exclude-drawing-sheet $P.kicad_pcb
rm -f $P.dsn $P.ses
echo "OK: output/ aggiornato"
