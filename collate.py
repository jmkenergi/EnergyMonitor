# Recompute data for comparision across different time intervals 
# Defaults to collating at 15-minute intervals.
# Output to .csv
import json
from datetime import datetime as dt, timedelta

from modbus_client import regs

columns = ["Tid"] + [r.name for r in regs]

def load(filename):
    with open(filename) as f:
        raw = json.load(f)
        data = {c: [] for c in columns}
        for line in raw:
            t = list(line.keys())[0]
            data["Tid"].append(dt.fromisoformat(t))
            for i, r in enumerate(regs):
                data[r.name].append(line[t][i])

        return data


def quantize(start: dt, end: dt, delta_minutes=15):
    t0 = dt(year=start.year,
            month=start.month,
            day=start.day,
            hour=start.hour,
            minute=min((v for v in range(0, 60, delta_minutes)), key=lambda m:abs(m-start.minute))
    )
    res = []
    t = t0
    while t < end:
        res.append(t)
        t += timedelta(minutes=delta_minutes)    
    return res
    

# compute averages
def collate(data, times: list[dt]):
    res = {c: [] for c in columns}
    vals = {r.name: 0 for r in regs}
    i = 0
    c = 0
    for t in times:
        while i < len(data["Tid"]) and data["Tid"][i] < t:
            c += 1
            for r in regs:
                vals[r.name] += data[r.name][i]
            i += 1
        if c > 0:
            res["Tid"].append(t)
            for r in regs:
                res[r.name].append(vals[r.name] / c)
            
        vals = {r.name: 0 for r in regs}
        c = 0

    return res

def to_csv(data, regs, filename="output.csv"):
    with open(filename, "w") as f:
        f.write(f"{','.join(list(data.keys()))}\n")
        for i in range(len(data["Tid"])):
            f.write(f"{data["Tid"][i].isoformat()},")
            f.write(f"{','.join([str(data[r.name][i]) for r in regs])}\n")



if __name__ == "__main__":
    data = load("2026-12-03T16_33_06.json")
    T = quantize(data["Tid"][0], data["Tid"][-1], 15)
    out = collate(data, T)
    to_csv(out, regs)