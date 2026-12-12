"""58-second cut (under 60 s) of HUA HIN – A LITTLE ESCAPE. Reuses the edit.py engine with a tighter EDL."""
import os, sys
from concurrent.futures import ThreadPoolExecutor
import edit as E

E.TOTAL = 58.0
E.TMP = os.path.join(E.WD, "tmp_short")
os.makedirs(E.TMP, exist_ok=True)

E.SHOTS[:] = [
    # 00-03 pool
    dict(n="pool", slot=(0, 3), src=(0.05, 2.9), w=[1, 1], z=(1.0, 1.09), c=((.5, .55), (.5, .55)), g="pool", tin=None),
    # 03-08 motorbike (speed ramp)
    dict(n="bike", slot=(3, 8), src=(3.05, 6.62), w=[1.4, 1.2, 0.85, 0.75], z=(1.06, 1.12), c=((.5, .55), (.5, .55)), g="day", stab=True, tin=("zoomin", 0.5)),
    # 08-20 Khao Takiab
    dict(n="kt_lamps", slot=(8, 12), src=(9.6, 14.2), w=[0.75, 1.0, 1.2], z=(1.12, 1.0), c=((.5, .6), (.5, .5)), g="day", tin=("fade", 0.8)),
    dict(n="kt_swing", slot=(12, 16), src=(15.4, 19.9), w=[1, 1], z=(1.0, 1.22), c=((.5, .5), (.5, .62)), g="day", tin=None),
    dict(n="kt_hill", slot=(16, 20), src=(25.2, 30.1), w=[1, 1], z=(1.15, 1.05), c=((.42, .5), (.55, .5)), g="day", tin=("fade", 0.6)),
    # 20-24 horse riding (slow-motion ramp)
    dict(n="horse", slot=(20, 24), src=(30.95, 34.6), w=[1.0, 0.75, 0.6, 0.6], z=(1.05, 1.15), c=((.5, .6), (.5, .62)), g="golden", stab=True, tin=("fade", 0.6)),
    # 24-30 fishing pier (speed ramp slow-fast-slow)
    dict(n="pier", slot=(24, 30), src=(36.6, 45.6), w=[0.7, 1.5, 1.6, 0.75], z=(1.08, 1.12), c=((.5, .55), (.5, .55)), g="night", stab=True, tin=("fadeblack", 1.0)),
    # 30-36 night market
    dict(n="market_w", slot=(30, 33), src=(45.85, 48.4), w=[1, 1], z=(1.04, 1.1), c=((.5, .55), (.5, .55)), g="night", stab=True, tin=("fade", 0.5)),
    dict(n="market_c", slot=(33, 36), src=(48.4, 51.2), w=[1, 1], z=(1.35, 1.28), c=((.42, .62), (.45, .6)), g="night", stab=True, tin=None),
    # 36-58 railway station (alternating angles)
    dict(n="st_sign_w", slot=(36, 40), src=(51.35, 54.3), w=[1, 1], z=(1.0, 1.1), c=((.5, .5), (.5, .48)), g="night", tin=("fade", 0.6)),
    dict(n="st_lights_w", slot=(40, 44), src=(58.25, 61.2), w=[1, 1], z=(1.0, 1.06), c=((.5, .5), (.5, .5)), g="neon", tin=None),
    dict(n="st_sign_c", slot=(44, 47), src=(54.3, 56.6), w=[1, 1], z=(1.6, 1.75), c=((.5, .47), (.5, .47)), g="night", tin=None),
    dict(n="st_lights_top", slot=(47, 50), src=(61.2, 62.8), w=[1, 1], z=(1.5, 1.55), c=((.5, .3), (.5, .36)), g="neon", tin=("fade", 0.5)),
    dict(n="st_traffic", slot=(50, 53), src=(62.8, 64.4), w=[1, 1], z=(1.6, 1.6), c=((.4, .76), (.6, .76)), g="neon", tin=None),
    dict(n="st_final", slot=(53, 58), src=(64.4, 66.6), w=[1, 1], z=(1.12, 1.0), c=((.5, .5), (.5, .5)), g="neon", tin=("fade", 0.8)),
]
E.AMB_DB.update({"kt_swing": -29})

E.TITLES[:] = [
    ("HUA HIN, THAILAND", 0.35, 2.75, 1400, 58, 0.42),
    ("KHAO TAKIAB BEACH", 8.6, 11.7, 1400, 48, 0.42),
    ("HUA HIN BEACH", 20.4, 23.5, 1400, 48, 0.42),
    ("HUA HIN FISHING PIER", 24.7, 27.9, 1400, 48, 0.42),
    ("HUA HIN NIGHT MARKET", 30.4, 33.5, 1400, 48, 0.42),
    ("HUA HIN RAILWAY STATION", 36.6, 39.8, 1400, 46, 0.40),
    ("UNTIL NEXT TIME.", 53.8, 57.6, 940, 56, 0.45),
]
E.FINAL_FADE = (55.0, 58.0)

if __name__ == "__main__":
    step = sys.argv[1]
    if step == "check":
        for i, s in enumerate(E.SHOTS):
            a, b = E.render_window(i)
            print(f"{i:2d} {s['n']:14s} slot {s['slot']} avg speed {(s['src'][1]-s['src'][0])/(b-a):.2f} min {E.min_speed(i):.2f}")
    elif step == "prep":
        with ThreadPoolExecutor(4) as ex:
            for p in ex.map(E.prep, range(len(E.SHOTS))):
                print("prepped", p, flush=True)
    elif step == "video":
        E.stage2(sys.argv[2])
    elif step == "amb":
        E.stage3(sys.argv[2])
