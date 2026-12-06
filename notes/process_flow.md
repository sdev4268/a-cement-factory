# Process flow (block diagram)

Dry process, two kiln lines, captive coal power block. Unit ids match `plant_layout.json`.

```
LIMESTONE QUARRY (white benches, lakes)          COAL (rail / truck)
   quarry_east, terrain.quarry_pits                 rail_siding
        |                                                |
   PRIMARY CRUSHER (crusher_quarry)                      v
        |                                         COAL YARD + A-FRAME SHED
   conv_quarry_trestle -> conv_quarry_bridge        coal_shed
        |                                                |
   TRANSFER TOWER (transfer_tower) <---------------------+
        |            \
        |             +--> conv_coal_to_kilns --> coal mill bldg (coal_mill_bldg)
        v
   RAW MATERIAL STORAGE (long_hall, west_storage_shed)
        |
   conv_hall_rawmill_a / _b / conv_hall_line1
        v
   RAW MILLS (VRM)  raw_mill_2 , raw_mill_1
        |  (raw meal to blending/feed, kiln exhaust heat used for drying)
        v
   PREHEATER TOWERS   preheater_2 (Line 2, newer, taller)   preheater_1 (Line 1)
        v                                  v
   ROTARY KILNS       kiln_2                                kiln_1
        v                                  v
   CLINKER COOLERS    cooler_2                              cooler_1
        \__________________ ___________________/
                           v
             conv_main_ns / conv_s1_feed
                           v
   CLINKER SILO (silo_s1)  ----> conv_s1_to_group
                           v
   CEMENT (FINISH) MILLS  finish_mill_a / _b / _c   (+ gypsum)
                           v
   CEMENT SILOS  silo_g1..g4, silo_s2, silo_s5, twin_silo_a/b
                           v
   BULK LOADING / PACKING  bulk_terminal  --> trucks (Cement Plant Rd) / rail_siding

POWER BLOCK (captive, ~125-150 MW coal)
   coal --> boiler + ESP (power_boiler_esp) --> flue_duct --> stack (plain concrete chimney)
                                    \--> substation --> plant loads / grid

Dust control: dust_collector (twin-cone on blue frame), baghouses on mills.
```

Notes
- Gas path per line: kiln exhaust -> preheater cyclones -> raw mill (drying) -> baghouse -> fan. Not modelled as separate ducts beyond the main tower ductwork.
- Which tower is Line 1 vs Line 2 is a judgement from the imagery (see `plant_layout.json` -> `open_questions`).
