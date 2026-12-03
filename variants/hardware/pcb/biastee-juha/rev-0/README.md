# SURTR indoor bias tee · Juha Rev 0

Open `biastee-juha.kicad_pro` in KiCad 10. The overview connects two sheets:

- **12 V entry and EMI filter** contains the input fuse, reverse-polarity diode, TVS, two-winding common-mode choke, differential bypass capacitors and matched chassis shunts.
- **X and Y coax paths** keeps the SMA shields on a continuous RF return. X receives 12 V through the bias inductor. Both receiver centers are DC blocked.

The incoming supply return and the clean RF return connect through CM1. TP1 is the intended connection to the entry chassis or shield reference. R1 and C30 are alternative chassis-to-clean-return links and are left unpopulated for the first review. Neither link connects the dirty return directly to the clean return.

The capacitor values are starting points for a common-mode and differential-mode simulation with the actual supply, enclosure and coax terminations. This revision is a schematic review. The final BOM, layout, placement and fabrication outputs follow the schematic review. The project library tables reuse the Rev 0 bias-tee symbols and land patterns.
