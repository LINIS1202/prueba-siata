import hashlib
from pathlib import Path
import numpy as np
import pandas as pd

GRID = pd.date_range("2025-12-01", "2026-05-01", freq="min", inclusive="left", name="fecha_hora")
DIGEST = {367:"be842695ed19b2c3a95f76ad85b9e712ee423b9a43bb67d8c4a4d6fde535e0f5",803:"2599ff306a223aecd5c28e86614c6fec0d780a665d77c7483c861c0eb6f32ef3",6004:"f5ca2bdc648573c5e314f18e36c0bc20b14c2f830f6593d2145e9fcccd0b1c46",35:"423eddaa1be63ba3bfa6c5c557c39d6c38cd5f13c39960bbe40cbf247db16c5d"}
TARGETS = {367:"t",803:"nivel",6004:"radiacion",35:"p1"}
RANGES = {"t":(-20,55), "h":(0,100), "pr":(650,1050), "vv":(0,75),"vv_max":(0,100),"dv":(0,360),"dv_max":(0,360),"p":(0,20),"p1":(0,20),"p2":(0,20),"radiacion":(0,1750)}
UNITS={"t":"°C probable","h":"% probable","pr":"hPa probable","vv":"m/s probable","vv_max":"m/s probable","dv":"° probable","dv_max":"° probable","p":"mm/min probable","p1":"mm/min probable","p2":"mm/min probable","radiacion":"W/m² probable","nivel":"unidad de origen no confirmada"}
JUMP={"t":3,"nivel":40,"radiacion":800,"p1":3,"p2":3}

def sha(p):
    with p.open("rb") as f:
        return hashlib.file_digest(f,"sha256").hexdigest()

def read_station(root,code):
    paths=list(Path(root).glob(f"Estacion_*_{code}_2025-12-01_2026-04-30.csv"))
    if len(paths)!=1 or sha(paths[0])!=DIGEST[code]: raise ValueError(f"Archivo ausente o SHA-256 distinto: {code}")
    raw=pd.read_csv(paths[0])
    if not raw.codigo.eq(code).all(): raise ValueError("Identidad de estación inconsistente")
    ts=pd.to_datetime(raw.fecha_hora,format="%Y-%m-%d %H:%M:%S",errors="coerce")
    ok=ts.isin(GRID)
    dup=ts.duplicated(keep=False)&ok
    audit={"estacion":code,"filas":len(raw),"duplicados_filas":int(raw.duplicated().sum()),"filas_llave_repetida":int(dup.sum()),"llaves_repetidas":int(ts[dup].nunique()),"invalidas_o_fuera_malla":int((~ok).sum()),"orden_original":bool(ts.is_monotonic_increasing),"huecos":int(len(GRID)-ts[ok].nunique())}
    # Colapsar duplicados idénticos. Si el mismo minuto tiene valores incompatibles, excluir todas sus variantes.
    d=raw.assign(fecha_hora=ts).loc[ok].drop_duplicates().drop(columns="codigo").set_index("fecha_hora")
    p=pd.Series(GRID.isin(ts[ok]),index=GRID,name="presente")
    d=d.loc[~d.index.duplicated(keep=False)].sort_index().reindex(GRID)
    return raw,d,p,audit

def circular_mean(s):
    s=s.dropna()
    if not len(s): return np.nan
    z=np.exp(1j*np.deg2rad(s)).mean()
    return float(np.rad2deg(np.angle(z))%360) if abs(z)>1e-6 else np.nan

def qc(s,v,d):
    sentinel=s.isin([-999,-9999])
    clean=s.mask(sentinel)
    lo,hi=RANGES.get(v,(-np.inf,np.inf))
    bad=clean.notna() & ~clean.between(lo,hi)
    y=clean.mask(bad)
    delta=y.diff()
    jump=delta.abs().gt(JUMP[v]) if v in JUMP else pd.Series(False,index=s.index)
    frozen=pd.Series(False,index=s.index)
    if v in {"t","nivel","pr"}:
        g=y.ne(y.shift()).cumsum()
        frozen=y.notna() & y.groupby(g).transform("size").ge(120)
    coherence=pd.Series(False,index=s.index)
    if v in {"vv","vv_max"}: coherence=(d.vv-d.vv_max).gt(.05)
    if v in {"p1","p2"}:
        coherence=(d.p1-d.p2).abs().gt(.25401)&~(d.p1.lt(0)|d.p2.lt(0))
    return y,pd.DataFrame({"CENTINELA":sentinel,"RANGO":bad,"SALTO":jump,"CONGELADO":frozen,"COHERENCIA":coherence})

def mad_flags(y,v):
    delta=y.diff()
    if v in {"dv","dv_max"}: delta=(delta+180)%360-180
    ref=delta.abs()
    # Calibración fija con diciembre; mínimo de resolución para series cuantizadas.
    x=ref.loc[:"2025-12-31 23:59"].dropna()
    med=x.median()
    mad=(x-med).abs().median()
    floor={"t":.5,"nivel":6,"radiacion":200,"p1":.76,"p2":.76,"p":.08,"dv":120,"dv_max":120,"pr":1,"h":8,"vv":3,"vv_max":4}
    thr=max(floor[v],med+8*1.4826*mad)
    eligible=ref.notna() & (ref.index>=pd.Timestamp("2026-01-01"))
    return ref.gt(thr)&eligible,thr,eligible

def gap_runs(mask):
    groups=(mask!=mask.shift(fill_value=False)).cumsum()
    return [(g.index[0],g.index[-1],len(g)) for _,g in mask[mask].groupby(groups[mask])]

def hourly(y,v):
    if v in {"p","p1","p2"}: a=y.resample("h").sum(min_count=60)
    elif v in {"dv","dv_max"}:
        z=np.exp(1j*np.deg2rad(y))
        m=z.resample("h").apply(lambda z: z.dropna().mean())
        a=pd.Series(np.rad2deg(np.angle(m))%360,index=m.index).where(m.abs()>1e-6)
    else: a=y.resample("h").mean()
    return a.where(y.resample("h").count().ge(45))

def score_flags(pred,weak,eligible):
    a,b=pred[eligible].astype(bool),weak[eligible].astype(bool)
    tp=int((a&b).sum()); fp=int((a&~b).sum()); fn=int((~a&b).sum())
    return {"n":len(a),"tp":tp,"fp":fp,"fn":fn,"tn":int((~a&~b).sum()),"precision":tp/(tp+fp) if tp+fp else None,"recall":tp/(tp+fn) if tp+fn else None}
