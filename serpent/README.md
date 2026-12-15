# Serpent inputs: structure and released parts

All states were calculated with Serpent 2.1.29 and ENDF/B-VIII.0 data.

## What the reference input contains (withheld)

The reference input describes a fast-spectrum MSR core with an active height of 126.98 cm and 18
control-drum positions in the reflector, 16 of which carry B4C absorber sectors. Its material cards
(fuel-salt composition, reflector, structural and absorber materials) and its geometry
(core, reflector and drum surfaces and cells) come from the reference reactor design data. Their
release is restricted, so they are not published. They are available from the corresponding author
on reasonable request, subject to the agreement of the data owner.

## What changes between cases (released)

| Campaign | Changed from the reference input | Released as |
|---|---|---|
| External drums (118) | Axial segment planes; rotation of each drum's absorber pad in each segment; pad angular span; seed. Fuel salt, B4C and in-core materials are unchanged. | `data/case_matrix.csv`, `generate_case_cards.py` |
| Temperature gradient (20) | Temperature and density of the fuel salt in axial zones, linear in z with the stated ΔT; drums all out | `data/case_matrix.csv` (ΔT) |
| r-z asymmetry (10) | Number of inserted drums and their rotation | `data/case_matrix.csv` |

`generate_case_cards.py` prints the case-specific cards (segment planes, pad rotations, seed) for
any external-drum case; the drum pad geometry appears as placeholders.

## Detector and run settings (released)

`detector_and_run_settings.inp` lists the detector and run cards. The external-drum campaigns used
10⁶ histories per cycle with 100 active and 50 inactive cycles, 30 IFP generations and a fixed seed
per case. The temperature-gradient and r-z campaigns used 100 active and 20 inactive cycles with the
default seed. In all campaigns β_i and λ_i are the Serpent `BETA_EFF` and `LAMBDA` outputs.

## Revision runs (R1)

- Seed replicates (`data/seed_replicate_*.csv`): the inputs of the reference and eight states with
  only the `set seed` card changed (202612121, 202612122); run settings as for the external drums.
- Importance weights (`data/importance_weights.csv`): the reference and the two extreme states
  with the fuel salt divided into axial material zones of the same composition, a nu-fission
  detector for each zone, and a `sens` card for the sensitivity of k_eff to nu of each zone.
  The other cards are unchanged. These inputs contain the reference geometry and are withheld.

## From Serpent output to the CSV files

- `phi`: the `DETpz_mesh_200` (or `DETpz_active`) score divided by the bin height and normalized to
  unit mean over the active height.
- r-z maps: `DETpxyz_active` voxels rebinned into 24 annuli by the radius of the voxel centre.
- `delayed_neutron_data.csv`: `ABS_KEFF`, `BETA_EFF`, `LAMBDA` from `*_res.m`.
