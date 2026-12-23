"""
Extrae del .odb las historias RF/U de los sets que define auxetic_FEM.py y las vuelca a CSV.
Ejecutar con el Python de Abaqus (compatible py2/py3):

    abaqus python odb-extract.py name.odb name_history.csv

Por cada set: RF = SUMA sobre los nodos,  U = MAXIMO sobre los nodos (maxEnvelope).
"""
import sys
from odbAccess import openOdb

odb_path, csv_path = sys.argv[1], sys.argv[2]
odb = openOdb(odb_path, readOnly=True)
step = list(odb.steps.values())[0]

inst_name = [k for k in odb.rootAssembly.instances.keys() if k.upper() == "MERGED_PART_INSTANCE"][0]
inst = odb.rootAssembly.instances[inst_name]


def set_labels(name):
    keys = dict((k.upper(), k) for k in inst.nodeSets.keys())
    if name.upper() not in keys:
        raise KeyError("Set %s no encontrado. Disponibles: %s" % (name, list(inst.nodeSets.keys())))
    return set(n.label for n in inst.nodeSets[keys[name.upper()]].nodes)


# (set, variable, 'sum'|'max', nombre de columna)
spec = [
    ("LEFT_NODES",   "RF1", "sum",  "RF1_left"),
    ("RIGHT_NODES",  "U1",  "max",  "U1_right"),
    ("BOTTOM_NODES", "RF2", "sum",  "RF2_bottom"),
    ("TOP_NODES",    "U2",  "max",  "U2_top"),
    ("RIGHT_NODES",  "RF1", "sum",  "RF1_right"),   # para chequeo de equilibrio
    ("TOP_NODES",    "RF2", "sum",  "RF2_top"),
]

regions = {}
for key, hr in step.historyRegions.items():
    if key.startswith("Node"):
        regions[int(key.split(".")[-1])] = hr

time = None
cols = {}
for setname, var, mode, col in spec:
    labs = set_labels(setname)
    acc, n = None, 0
    for lab in labs:
        hr = regions.get(lab)
        if hr is None or var not in hr.historyOutputs:
            continue
        data = hr.historyOutputs[var].data
        vals = [v for _, v in data]
        if time is None:
            time = [t for t, _ in data]
        if acc is None:
            acc = vals
        elif mode == "max":
            acc = [max(x, y) for x, y in zip(acc, vals)]
        else:
            acc = [x + y for x, y in zip(acc, vals)]
        n += 1
    if acc is None:
        raise RuntimeError("Sin datos para %s %s" % (setname, var))
    cols[col] = acc if mode in ("sum", "max") else [x / float(n) for x in acc]
    print("%s %s: %d nodos" % (setname, var, n))

names = ["time"] + [c[3] for c in spec]
with open(csv_path, "w") as f:
    f.write(",".join(names) + "\n")
    for i, t in enumerate(time):
        f.write(",".join(["%.8g" % t] + ["%.8g" % cols[c][i] for c in names[1:]]) + "\n")
print("CSV escrito en %s" % csv_path)
odb.close()