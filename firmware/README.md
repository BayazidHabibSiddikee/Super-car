# Firmware prototype

`FPV_Car_DFPlayer_AutoResume.ino` is retained as a software prototype. It has
not been validated against the current integrated PCB, motor selection or
assembled car. Check its GPIO and power assumptions against the current KiCad
schematic before flashing hardware. The order checklist keeps powered tests on
hold until a qualified bench review.

The sketch contains a DFPlayer audio prototype. The CAD now reserves space for
MH-M18 and JQ6500-16P modules, but the current KiCad board has no reviewed
audio interface and this firmware is not a verified driver for those modules.
