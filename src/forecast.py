import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor,HistGradientBoostingClassifier
from sklearn.linear_model import Ridge

def features(y):
    # La fila marcada t pronostica la hora [t,t+1); y[t-1] ya está cerrada.
    df=pd.DataFrame({f"L{k}":y.shift(k) for k in [1,2,3,6,24,48,168]},index=y.index)
    for k in (1,2):
        angle=2*np.pi*y.index.hour*k/24
        df[f"sin{k}"],df[f"cos{k}"]=np.sin(angle),np.cos(angle)
    return df

def predict(train,ytrain,future,rain):
    med=train.median().fillna(0)
    x=train.fillna(med).to_numpy(); f=future.fillna(med).to_numpy(); y=ytrain.to_numpy()
    if rain:
        # Enfoque estadístico de dos partes: frecuencia por hora con suavizado beta
        # y severidad promedio positiva; ML usa probabilidad y magnitud condicionadas.
        wet=y>0; hour=train.index.hour.to_numpy()
        means=np.array([(wet[hour==h].sum()+1)/((hour==h).sum()+2) for h in range(24)])
        size=float(y[wet].mean()) if wet.any() else 0
        a=means[future.index.hour]*size
        if wet.min()==wet.max(): b=np.full(len(future),size if wet.any() else 0)
        else:
            cl=HistGradientBoostingClassifier(max_iter=80,max_leaf_nodes=15,random_state=42).fit(x,wet)
            reg=HistGradientBoostingRegressor(max_iter=80,max_leaf_nodes=15,random_state=42).fit(x[wet],y[wet])
            b=cl.predict_proba(f)[:,1]*np.clip(reg.predict(f),0,None)
    else:
        a=Ridge(alpha=8).fit(x,y).predict(f)
        b=HistGradientBoostingRegressor(max_iter=80,max_leaf_nodes=15,random_state=42).fit(x,y).predict(f)
    naive=future.L1.to_numpy() if rain else future.L24.fillna(future.L1).to_numpy()
    naive=np.where(np.isnan(naive),float(np.median(y)),naive)
    if rain or ytrain.name=="radiacion": a,b,naive=[np.clip(z,0,None) for z in [a,b,naive]]
    return {"ingenuo":naive, "estadistico":a,"ML":b}

def evaluate(y,v):
    y=y.rename(v); x=features(y); pred=[]; metrics=[]
    origins=pd.to_datetime(["2026-02-01","2026-03-01","2026-04-01","2026-04-17"])
    for cut in origins:
        calcut=cut-pd.Timedelta(days=10)
        tr=(x.index<calcut)&y.notna(); cal=(x.index>=calcut)&(x.index<cut)
        test=(x.index>=cut)&(x.index<cut+pd.Timedelta(days=7))
        if not tr.any() or not test.any(): continue
        a=predict(x.loc[tr],y.loc[tr],x.loc[cal|test],v=="p1")
        m=int(cal.sum()); past=y.loc[y.index<calcut]
        step=1 if v=="p1" else 24
        scale=float((past-past.shift(step)).abs().mean())
        for model,z in a.items():
            residual=(y.loc[cal].to_numpy()-z[:m]); q=np.nanquantile(residual,[.05,.95])
            point=z[m:]; lower=point+q[0]; upper=point+q[1]
            if v in {"p1","radiacion"}: lower,upper=np.clip(lower,0,None),np.clip(upper,0,None)
            truth=y.loc[test].to_numpy(); mask=np.isfinite(truth); e=(truth-point)[mask]
            wet=mask & (truth>0)
            coverage=(truth>=lower)&(truth<=upper)
            metrics.append(dict(variable=v,origen=cut,modelo=model,n=int(mask.sum()),MAE=float(np.abs(e).mean()),RMSE=float(np.sqrt(np.mean(e**2))),MASE=float(np.abs(e).mean()/scale) if scale>0 else np.nan,cobertura90=float(((truth>=lower)&(truth<=upper))[mask].mean()),ancho=float((upper-lower)[mask].mean()),n_eventos=int(wet.sum()) if v=="p1" else None, cobertura_en_lluvia=float(coverage[wet].mean()) if v=="p1" and wet.any() else None, MAE_en_lluvia=float(np.abs(truth[wet]-point[wet]).mean()) if v=="p1" and wet.any() else None))
            pred.append(pd.DataFrame(dict(fecha=x.index[test],variable=v,modelo=model,origen=cut,real=truth,pronostico=point,inferior=lower,superior=upper)))
    return pd.DataFrame(metrics),pd.concat(pred,ignore_index=True)

def decomposition(y,v):
    # Descomposición aditiva descriptiva robusta: mediana móvil diaria y perfil horario.
    # Centrada: solo EDA, jamás insumo del pronóstico.
    trend=y.rolling(24,center=True,min_periods=12).median()
    detr=y-trend
    seasonal=detr.groupby(y.index.hour).transform("median")
    r=y-trend-seasonal
    a=pd.DataFrame(dict(observado=y,tendencia=trend,ciclo_diurno=seasonal,residuo=r))
    rows=[]
    for label,s in [("original",y),("residuo",r)]:
        for lag in (1,2,6,24,48,168):
            rows.append(dict(variable=v,serie=label,lag_h=lag,acf=s.autocorr(lag),n=int((s.notna()&s.shift(lag).notna()).sum())))
    return a,pd.DataFrame(rows)
