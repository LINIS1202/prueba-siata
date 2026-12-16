import argparse,json
from pathlib import Path
import numpy as np
import pandas as pd
from .quality import *
from .forecast import evaluate,decomposition

def run(data,out):
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    result={}; audits=[]; profiles=[]; runs=[]; by_month=[]; by_hour=[]; distributions=[]; reports=[]; flags=[]; events=[]; disagreements=[]; cycles=[]; corr=[]; forecasts=[]; metrics=[]; diagnostics=[]; decomp=[]; series={}; primary={}
    for code,target in TARGETS.items():
        raw,d,p,audit=read_station(data,code); audits.append(audit)
        for a,b,n in gap_runs(~p): runs.append(dict(estacion=code,inicio=a,fin=b,minutos=n))
        for key,b in p.groupby(p.index.strftime("%Y-%m")): by_month.append((code,key,len(b),int((~b).sum())))
        for key,b in p.groupby(p.index.hour): by_hour.append((code,key,len(b),int((~b).sum())))
        df={}
        for v in raw.columns[2:-1]:
            x=d[v].astype(float); y,det=qc(x,v,d); fixed=det.any(axis=1)
            stat,threshold,eligible=mad_flags(y,v)
            # El flag original no se usa como decisión de limpieza.
            q=d.calidad; weak=q.ne(1); valid=x.notna()&~det.CENTINELA
            for qcode,g in y.groupby(q):
                distributions.append(dict(estacion=code,variable=v,calidad=int(qcode),filas=int((q==qcode).sum()),validos=int(g.notna().sum()),mediana=g.median(),p95=g.quantile(.95)))
            z=raw[v]
            profiles.append(dict(estacion=code,variable=v,tipo=str(z.dtype),unidad=UNITS[v],nulos_csv=int(z.isna().sum()),min_crudo=z.min(),max_crudo=z.max(),n_centinela=int(det.CENTINELA.sum()),n_rango=int(det.RANGO.sum()),n_salto=int(det.SALTO.sum()),n_congelado=int(det.CONGELADO.sum()),n_coherencia=int(det.COHERENCIA.sum()),n_MAD=int(stat.sum()),umbral_MAD=threshold,min=y.min(),p01=y.quantile(.01),mediana=y.median(),p99=y.quantile(.99),max=y.max(),cero_pct=100*y.eq(0).sum()/y.count()))
            denom=max(1,int(valid.sum()))
            reports.append(dict(estacion=code,variable=v,completitud=100*valid.sum()/len(GRID),conformidad=100*(valid&~(det.RANGO|det.COHERENCIA)).sum()/denom,unicidad=100*(1-audit["llaves_repetidas"]/max(1,int(p.sum())))))
            f=pd.DataFrame({"determinista":fixed,"MAD":stat,"union":fixed|stat})
            e=(q.notna() & (q.index>=pd.Timestamp("2026-01-01")))
            for rule in f:
                mask=e & (eligible if rule=="MAD" else True)
                flags.append(dict(estacion=code,variable=v,regla=rule,**score_flags(f[rule],weak,mask)))
            flags.append(dict(estacion=code,variable=v,regla="MAD_vs_determinista",**score_flags(stat,fixed,e&eligible)))
            for label,mask in {"reglas_sin_bandera":e&fixed&~weak,"bandera_sin_regla_ni_MAD":e&~fixed&~stat&weak}.items():
                for a,b,n in sorted(gap_runs(mask),key=lambda t:t[2],reverse=True)[:3]:
                    disagreements.append(dict(estacion=code,variable=v,caso=label,inicio=a,fin=b,n=n,calidad_inicio=int(q.at[a])))
            catalog={ "CENTINELA":("Sensor o codificación","Alta"),"RANGO":("Configuración o sensor","Alta"),"SALTO":("Evento físico o sensor","Revisión"),"CONGELADO":("Sensor o persistencia real","Revisión"),"COHERENCIA":("Configuración o sensores","Revisión"),"MAD":("Evento físico o sensor","Revisión"),"HUECO":("Comunicación o ausencia de registro","Alta") }
            for rule,mask in {**{k:det[k] for k in det},"MAD":stat,"HUECO":~p}.items():
                kind,severity=catalog[rule]
                for a,b,n in gap_runs(mask):
                    events.append(dict(estacion=code,variable=v,inicio=a,fin=b,minutos=n,regla=rule,tipo_hipotesis=kind,severidad=severity))
            a=hourly(y,v); df[v]=a; series[(str(code),v)]=a
            hourly_status=pd.DataFrame(dict(valor=a,huecos=(~p).resample("h").sum(),alertas=(fixed|stat).resample("h").sum(),otras_banderas=(q.notna()&weak).resample("h").sum(),codigos=q.where(q.ne(1)).resample("h").agg(lambda s:",".join(str(int(x)) for x in sorted(s.dropna().unique())))))
            result.setdefault(str(code),{})[v]=json.loads(hourly_status.round(4).to_json(orient="values"))
            for cycle,index in [("hora",a.index.hour),("dia_semana",a.index.dayofweek),("mes",a.index.strftime("%Y-%m"))]:
                for key,z in a.groupby(index):
                    cycles.append(dict(estacion=code,variable=v,ciclo=cycle,grupo=key,n=z.count(),valor=circular_mean(z) if v in {"dv","dv_max"} else z.mean()))
            if v==target:
                primary[f"{code}:{v}"]=a
                m,k=evaluate(a,v);metrics.append(m);forecasts.append(k)
                comp,ac=decomposition(a,v);decomp.append(comp.assign(variable=v).reset_index());diagnostics.append(ac)
        frame=pd.DataFrame(df)
        # No se usan grados sin tratar en correlaciones lineales.
        for name in ["dv","dv_max"]:
            if name in frame:
                frame[name+"_sin"]=np.sin(np.deg2rad(frame[name]));frame[name+"_cos"]=np.cos(np.deg2rad(frame.pop(name)))
        corr.extend(correlations(frame,f"interna_{code}"))
    primary=pd.DataFrame(primary);corr.extend(correlations(primary,"entre_estaciones"))
    lag_rows=[]
    primary["6004:rad_UTC_a_COT"]=primary["6004:radiacion"].shift(-5)
    for x,y in [("35:p1","803:nivel"),("6004:radiacion","367:t"),("6004:rad_UTC_a_COT","367:t")]:
        for transform,pair in [("original",primary),("sin_ciclo_diurno",primary-primary.groupby(primary.index.hour).transform("median")),("diferencia_1h",primary.diff())]:
            for lag in range(-12,13):
                xy=pd.concat([pair[x].shift(lag),pair[y]],axis=1).dropna()
                lag_rows.append(dict(x=x,y=y,transformacion=transform,lag_h=lag,n=len(xy),pearson=xy.iloc[:,0].corr(xy.iloc[:,1]),spearman=xy.iloc[:,0].rank().corr(xy.iloc[:,1].rank())))
    al=[]
    raw=pd.read_csv(next(Path(data).glob("Estacion_*_6004_*.csv")))
    t=pd.to_datetime(raw.fecha_hora); raw["minuto"]=t.dt.round("min")
    for name,keys in [("exacto",t),("redondeo_30s",raw.minuto)]:
        ok=keys.isin(GRID)
        al.append(dict(criterio=name,filas_en_malla=int(ok.sum()),llaves_en_malla=int(keys[ok].nunique()),huecos=len(GRID)-int(keys[ok].nunique()),colisiones=int(ok.sum()-keys[ok].nunique())))
    def save(name,arr): pd.DataFrame(arr).to_csv(out/(name+".csv"),index=False)
    save("sensibilidad_reloj",al);save("auditoria",audits);save("perfil",profiles);save("huecos",runs)
    for name,bins,unit in [("por_mes",by_month,"mes"),("por_hora",by_hour,"hora")]:
        save("huecos_"+name,pd.DataFrame(bins,columns=["estacion",unit,"esperados","ausentes"]))
    save("calidad_codigos",distributions);save("indicadores",reports);save("validacion_banderas",flags);save("desacuerdos",disagreements)
    save("eventos",events);save("ciclos",cycles);save("correlaciones",corr);save("rezagos",lag_rows)
    met=pd.concat(metrics); fore=pd.concat(forecasts); save("evaluacion",met);save("pronosticos",fore);save("acf",pd.concat(diagnostics));save("descomposicion",pd.concat(decomp))
    winners=met.groupby(["variable","modelo"]).MAE.mean().groupby(level=0).idxmin().map(lambda x:x[1]).to_dict()
    chosen=fore[fore.modelo.eq(fore.variable.map(winners))].copy()
    # Empotrar agregados, nunca minutas crudas. Limitar lista visual a 40 eventos por regla y variable.
    ev=pd.DataFrame(events).sort_values(["minutos","inicio"],ascending=[False,True]).groupby(["estacion","variable","regla"],sort=False).head(40)
    enc=lambda df:json.loads(df.to_json(orient="records",date_format="iso",double_precision=5))
    payload=dict(inicio="2025-12-01T00:00:00",series=result,indicadores=reports,unidades=UNITS,eventos=enc(ev),rezagos=enc(pd.DataFrame(lag_rows)),corr=enc(pd.DataFrame(corr)),pronosticos=enc(chosen),modelos=winners)
    (out/"datos.js").write_text("window.SIATA="+json.dumps(payload,ensure_ascii=False,allow_nan=False)+";\n",encoding="utf8")
    print(pd.DataFrame(audits).to_string(index=False));print(met.groupby(["variable","modelo"])[["MAE","RMSE","MASE","cobertura90"]].mean().round(3).to_string())

def correlations(df,scope):
    out=[]
    for method in ["pearson","spearman"]:
        for transform,d in [("original",df),("sin_ciclo_diurno",df-df.groupby(df.index.hour).transform("median"))]:
            a=d.corr(method=method,min_periods=100); n=d.notna().astype(int)
            ns=n.T@n
            for i,x in enumerate(a.columns):
                for y in a.columns[i+1:]:
                    out.append(dict(ambito=scope,metodo=method,transformacion=transform,x=x,y=y,r=a.loc[x,y],n=int(ns.loc[x,y])))
    return out

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--datos",default="data/raw");p.add_argument("--salidas",default="outputs");a=p.parse_args()
    run(a.datos,a.salidas)
