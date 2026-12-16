# Sunshine Car Wash: the 91 skipped parts

The first styled pass skipped 91 thin or flat parts. The rule is now:
a skipped part must be no bigger than a hand on the real thing (0.20 m).
A part bigger than that is forced into the ink hull, even when it is thin.

78 of the 91 were bigger than 0.20 m. They are now inked. The 13 that
remain are all 0.16 m or smaller. The verifier rejects any skip over 0.201 m,
and a detail token never waives the limit.

| Part | Tris | Thickness (m) | Mid (m) | Max (m) | Action | Why |
|---|---:|---:|---:|---:|---|---|
| `Back_Lap_0` | 12 | 0.030 | 0.035 | 11.700 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Back_Lap_1` | 12 | 0.030 | 0.035 | 11.700 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Back_Lap_2` | 12 | 0.030 | 0.035 | 11.700 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Back_Yellow` | 12 | 0.030 | 0.790 | 11.700 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_0_BackDoorHead` | 12 | 0.050 | 0.100 | 1.020 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_0_CurtainRod` | 16 | 0.058 | 0.061 | 3.040 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_0_EquipLid` | 12 | 0.070 | 0.460 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_0_Grime_Back` | 12 | 0.020 | 0.450 | 1.100 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_0_SoapNozzle_L` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Bay_0_SoapNozzle_R` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Bay_1_BackDoorHead` | 12 | 0.050 | 0.100 | 1.020 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_1_CurtainRod` | 16 | 0.058 | 0.061 | 3.040 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_1_EquipLid` | 12 | 0.070 | 0.460 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_1_Grime_Back` | 12 | 0.020 | 0.450 | 1.100 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_1_SoapNozzle_L` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Bay_1_SoapNozzle_R` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Bay_2_BackDoorHead` | 12 | 0.050 | 0.100 | 1.020 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_2_CurtainRod` | 16 | 0.058 | 0.061 | 3.040 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_2_EquipLid` | 12 | 0.070 | 0.460 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_2_Grime_Back` | 12 | 0.020 | 0.450 | 1.100 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Bay_2_SoapNozzle_L` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Bay_2_SoapNozzle_R` | 28 | 0.100 | 0.100 | 0.160 | Skipped | Max 0.16 m, below a hand; 0.10 m thick; a 0.03 m shell would read as a 0.22 m blob. |
| `Coin_0_Knob` | 28 | 0.035 | 0.076 | 0.076 | Skipped | Max 0.076 m, below a hand; too small to outline. |
| `Coin_0_Plate` | 44 | 0.030 | 0.220 | 0.300 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Coin_0_Slot` | 12 | 0.025 | 0.050 | 0.100 | Skipped | Max 0.10 m, below a hand; too small to outline. |
| `Coin_1_Knob` | 28 | 0.035 | 0.076 | 0.076 | Skipped | Max 0.076 m, below a hand; too small to outline. |
| `Coin_1_Plate` | 44 | 0.030 | 0.220 | 0.300 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Coin_1_Slot` | 12 | 0.025 | 0.050 | 0.100 | Skipped | Max 0.10 m, below a hand; too small to outline. |
| `Coin_2_Knob` | 28 | 0.035 | 0.076 | 0.076 | Skipped | Max 0.076 m, below a hand; too small to outline. |
| `Coin_2_Plate` | 44 | 0.030 | 0.220 | 0.300 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Coin_2_Slot` | 12 | 0.025 | 0.050 | 0.100 | Skipped | Max 0.10 m, below a hand; too small to outline. |
| `Equip_AC_Slat_0` | 12 | 0.030 | 0.045 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_AC_Slat_1` | 12 | 0.030 | 0.045 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_AC_Slat_2` | 12 | 0.030 | 0.045 | 0.580 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Lap_Front_0` | 12 | 0.030 | 0.035 | 3.860 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Lap_Front_1` | 12 | 0.030 | 0.035 | 3.860 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Lap_Side_0` | 12 | 0.030 | 0.035 | 5.840 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Lap_Side_1` | 12 | 0.030 | 0.035 | 5.840 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_VentSlat` | 12 | 0.030 | 0.050 | 0.500 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Yellow_Front` | 12 | 0.030 | 0.790 | 3.940 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Equip_Yellow_Side` | 12 | 0.030 | 0.790 | 5.900 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_0_VentSlat_0` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_0_VentSlat_1` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_1_VentSlat_0` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_1_VentSlat_1` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_2_VentSlat_0` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_2_VentSlat_1` | 12 | 0.030 | 0.035 | 0.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Back_0_Lap` | 12 | 0.030 | 0.040 | 2.600 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Back_1_Lap` | 12 | 0.030 | 0.040 | 2.600 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Back_2_Lap` | 12 | 0.030 | 0.040 | 2.600 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_0_Lap_0` | 12 | 0.030 | 0.035 | 3.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_0_Lap_1` | 12 | 0.030 | 0.035 | 2.520 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_0_Lap_2` | 12 | 0.030 | 0.035 | 1.660 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_0_Lap_3` | 12 | 0.030 | 0.035 | 0.900 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_1_Lap_0` | 12 | 0.030 | 0.035 | 3.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_1_Lap_1` | 12 | 0.030 | 0.035 | 2.520 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_1_Lap_2` | 12 | 0.030 | 0.035 | 1.660 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_1_Lap_3` | 12 | 0.030 | 0.035 | 0.900 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_2_Lap_0` | 12 | 0.030 | 0.035 | 3.380 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_2_Lap_1` | 12 | 0.030 | 0.035 | 2.520 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_2_Lap_2` | 12 | 0.030 | 0.035 | 1.660 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Gable_Front_2_Lap_3` | 12 | 0.030 | 0.035 | 0.900 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_0_Lap_0` | 12 | 0.030 | 0.035 | 0.480 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_0_Lap_1` | 12 | 0.030 | 0.035 | 0.480 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_0_Yellow` | 12 | 0.030 | 0.480 | 0.790 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_1_Lap_0` | 12 | 0.030 | 0.035 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_1_Lap_1` | 12 | 0.030 | 0.035 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_1_Yellow` | 12 | 0.030 | 0.790 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_2_Lap_0` | 12 | 0.030 | 0.035 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_2_Lap_1` | 12 | 0.030 | 0.035 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_2_Yellow` | 12 | 0.030 | 0.790 | 0.980 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_3_Lap_0` | 12 | 0.030 | 0.035 | 0.480 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_3_Lap_1` | 12 | 0.030 | 0.035 | 0.480 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Pier_3_Yellow` | 12 | 0.030 | 0.480 | 0.790 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Back_A` | 12 | 0.030 | 0.180 | 0.950 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Back_B` | 12 | 0.030 | 0.140 | 0.800 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Back_C` | 12 | 0.030 | 0.200 | 0.850 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Equip_A` | 12 | 0.030 | 0.140 | 0.900 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Equip_B` | 12 | 0.030 | 0.160 | 0.850 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Rust_Equip_C` | 12 | 0.030 | 0.140 | 0.700 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_L_Lap_0` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_L_Lap_1` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_L_Lap_2` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_L_Yellow` | 12 | 0.030 | 0.790 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_R_Lap_0` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_R_Lap_1` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_R_Lap_2` | 12 | 0.030 | 0.035 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Side_R_Yellow` | 12 | 0.030 | 0.790 | 8.000 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Trash_Handle` | 12 | 0.050 | 0.050 | 0.140 | Skipped | Max 0.14 m, below a hand; 0.05 m thick; too small to outline. |
| `Wear_Back` | 44 | 0.030 | 0.700 | 1.800 | Inked | Thin/flat but bigger than a hand; forced into the hull. |
| `Wear_Side_L` | 44 | 0.030 | 0.800 | 1.500 | Inked | Thin/flat but bigger than a hand; forced into the hull. |

## The 13 that remain skipped

- `Bay_0_SoapNozzle_L`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Bay_0_SoapNozzle_R`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Bay_1_SoapNozzle_L`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Bay_1_SoapNozzle_R`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Bay_2_SoapNozzle_L`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Bay_2_SoapNozzle_R`: max 0.160 m, thickness 0.100 m, 28 tris.
- `Coin_0_Knob`: max 0.076 m, thickness 0.035 m, 28 tris.
- `Coin_0_Slot`: max 0.100 m, thickness 0.025 m, 12 tris.
- `Coin_1_Knob`: max 0.076 m, thickness 0.035 m, 28 tris.
- `Coin_1_Slot`: max 0.100 m, thickness 0.025 m, 12 tris.
- `Coin_2_Knob`: max 0.076 m, thickness 0.035 m, 28 tris.
- `Coin_2_Slot`: max 0.100 m, thickness 0.025 m, 12 tris.
- `Trash_Handle`: max 0.140 m, thickness 0.050 m, 12 tris.

The six soap nozzles are 0.16 m across. The three coin knobs are 0.076 m,
the three coin slots 0.10 m, and the trash handle 0.14 m. All are below a
hand, so the ink shell would make them read as blobs, not as separate shapes.
