# Firmware prototype

`FPV_Car_DFPlayer_AutoResume.ino` is retained as a software prototype. It has
not been validated against the current integrated PCB, motor selection or
assembled car. Check its GPIO and power assumptions against the current KiCad
schematic before flashing hardware. The order checklist keeps powered tests on
hold until a qualified bench review.

The sketch contains an optional DFPlayer audio prototype. The current KiCad
board/BOM and vehicle CAD do not integrate that audio system; add and verify
its electrical interface and physical module mounts as a separate revision.
