# Battery emulator - internal notes (v1.3, still in development)

- Power stage: Riden RD6024 (60 V / 24 A) driven over Modbus RTU, USB via CH340 adapter on COM7
- Planned 2nd model: two RD6024 in parallel -> 60 V / 48 A (not tested yet, TBD)
- Input: 230 V AC into a 1.5 kW Meanwell SMPS -> 65 V DC bus
- Emulates Li-ion (NMC, LFP), lead-acid, NiMH packs; 1-200 cells in series; capacity 1-1000 Ah
- Model: 2nd-order Thevenin (R0 + two RC pairs), OCV-SOC lookup table per chemistry, temperature on R0
- Modes: charge emulation (sink not supported, source only), discharge profile playback from CSV, SOC jump
- Update rate ~2 Hz (limited by RD6024 Modbus at 115200 baud)
- Voltage set resolution 10 mV, current 10 mA
- Protection: OVP, OCP, OPP from power stage; software SOC limits 0-100 %
- Logging: CSV per test, time, V, I, SOC, temperature
- PC software: LabVIEW 2026 runtime + Python UI
- Modbus regs (ours, may change): 0x0000 V set (0.01 V) RW, 0x0001 I set (0.01 A) RW, 0x0002 V out R, 0x0003 I out R, 0x0004 P out R, 0x0010 SOC (0.1 %) R, 0x0011 chemistry id R/W, 0x0012 cell count R/W, 0x0020 output enable R/W
- Model code idea: SM-SBE001-6024
