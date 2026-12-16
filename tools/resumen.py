"""Generate the two-page executive summary and visually embed exports of dashboard SVGs."""
from pathlib import Path
from xml.etree import ElementTree as ET
import re
import textwrap
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import Circle,Rectangle,PathPatch
from matplotlib.path import Path as MPath
import pandas as pd

INK="#122d48"
TEAL="#007995"

def figbase(number,title,subtitle):
    fig=plt.figure(figsize=(8.27,11.69),facecolor="white")
    fig.add_artist(Rectangle((0,.872),1,.128,transform=fig.transFigure,color=INK))
    fig.text(.075,.955,"SIATA  /  REVISIÓN HISTÓRICA DE CALIDAD",color="#bce9fa",fontsize=10,fontweight="bold")
    fig.text(.075,.913,title,color="white",fontsize=24,fontweight="bold")
    fig.text(.075,.839,subtitle,fontsize=11,color=INK)
    fig.text(.075,.033,"Extractos SIATA v1.1 · dic. 2025–abr. 2026 · No es una alerta en tiempo real.",fontsize=8,color="#425769")
    fig.text(.91,.033,f"{number}/2",fontsize=9,color=TEAL)
    return fig

def para(fig,y,title,body):
    fig.text(.075,y,title,fontsize=12,fontweight="bold",color=TEAL)
    fig.text(.075,y-.023,textwrap.fill(body,94),fontsize=10.4,va="top",color=INK,linespacing=1.38)

def svg(ax,file):
    root=ET.parse(file).getroot()
    w,h=float(root.attrib["width"]),float(root.attrib["height"])
    ax.set(xlim=(0,w),ylim=(h,0),aspect="equal");ax.axis("off")
    for p in root:
        k=p.tag.split("}")[-1]; a=p.attrib
        n=lambda key,default=0:float(a.get(key,default))
        col=a.get("fill","black");alpha=n("opacity",1)
        if k=="rect":
            if "%" not in a["width"]:ax.add_patch(Rectangle((n("x"),n("y")),n("width"),n("height"),color=col,alpha=alpha,lw=0))
        if k=="circle":ax.add_patch(Circle((n("cx"),n("cy")),n("r"),color=col,lw=0))
        if k=="text": ax.text(n("x"),n("y"),p.text or "",ha={"middle":"center","end":"right","start":"left"}.get(a.get("text-anchor"),"left"),fontsize=n("font-size",13)*.49,color=col)
        if k!="path":continue
        pts=[];codes=[];cur=[0.,0.];start=cur;prev=""
        for tok in re.findall(r"[MLHVlz]|-?\d+(?:\.\d+)?",a["d"]):
            if tok in "MLHVlz":
                prev=tok; seg=[]
                if tok=="z":pts.append(start);codes.append(MPath.CLOSEPOLY)
                continue
            seg.append(float(tok))
            if len(seg)<(1 if prev in ["H","V"] else 2):continue
            xy=seg if prev in ["M","L"] else [seg[0],cur[1]] if prev=="H" else [cur[0],seg[0]] if prev=="V" else [cur[0]+seg[0],cur[1]+seg[1]]
            if prev=="M":start=xy
            pts.append(xy);codes.append(MPath.MOVETO if prev=="M" else MPath.LINETO);cur=xy;seg=[]
        if pts:ax.add_patch(PathPatch(MPath(pts,codes),facecolor=a.get("fill","none"),edgecolor=a.get("stroke","none"),lw=n("stroke-width",1)*.58,alpha=alpha))

if __name__=="__main__":
    results=pd.read_csv("outputs/evaluacion.csv").groupby(["variable","modelo"],sort=False).MAE.mean()
    with PdfPages("docs/resumen_ejecutivo.pdf") as pdf:
        fig=figbase(1,"Qué merece atención primero","Cuatro estaciones, tres riesgos que cambian cómo usar los datos.")
        para(fig,.784,"1 · Investigar la pérdida de radiación",
             "La estación 6004 tiene 2 631 minutos ausentes en la malla exacta. La interrupción más larga abarca 1 753 minutos. Revisar telemetría y mantenimiento antes de rellenar huecos largos.")
        para(fig,.661,"2 · Confirmar reloj y referencia",
             "Radiación tiene 15 sellos fuera del minuto exacto. Un cambio hipotético de 5 horas mueve el máximo de correlación radiación–temperatura de −3 a +2 horas. Confirmar zonas de los feeds y el cero de nivel antes de usar sus cruces en alertas.")
        para(fig,.534,"3 · En lluvia, no confundir cero con falta de medición",
             "El pluviómetro 35 tiene todos los minutos, pero 7 valores −999 por canal. Se apartaron como faltantes. No sumar los canales entre sí ni degradar un extremo real por una bandera aislada.")
        fig.text(.075,.415,"Vista exportada del tablero · Radiación, 7–12 de abril",fontsize=11,fontweight="bold",color=TEAL)
        svg(fig.add_axes([.075,.148,.85,.251]),"docs/vista_serie.svg")
        fig.text(.075,.117,"Línea azul: observado. Gris: huecos. Naranja: reglas. Morado: pronóstico e intervalo de validación.",fontsize=8,color=INK)
        pdf.savefig(fig);plt.close(fig)
        fig=figbase(2,"Qué probar antes de operar","Pronóstico a una hora · cuatro validaciones cronológicas, sin datos futuros.")
        ax=fig.add_axes([.075,.642,.85,.166]);ax.axis("off")
        names={"t":"Temperatura","nivel":"Nivel","radiacion":"Radiación","p1":"Lluvia"}
        rows=[[names[v]]+[f"{results[v,k]:.3f}" for k in ["ingenuo","estadistico","ML"]] for v in names]
        tbl=ax.table(cellText=rows,colLabels=["MAE (unidad de origen)","Referencia","Estadístico","ML"],cellLoc="center",bbox=[0,0,1,1])
        tbl.auto_set_font_size(False);tbl.set_fontsize(9.5)
        for (i,_),c in tbl.get_celld().items():
            c.set_edgecolor("#d1e4ed")
            if i==0:c.set_facecolor(INK);c.set_text_props(color="white",weight="bold")
            else:c.set_facecolor("#eef7fa" if i%2 else "white")
        para(fig,.603,"Recomendación",
             "Usar un modelo interpretable para temperatura y nivel como punto de partida. Para radiación, decidir con base en el costo de los errores grandes. En lluvia, el intervalo ML cubrió 89% global, pero solo 20% en horas húmedas (promedios por origen). No usarlo por sí solo para alertar.")
        para(fig,.462,"No convertir una asociación en regla de alerta",
             "En lluvia–nivel, Spearman simultáneo baja de 0.132 a 0.104 al quitar el ciclo diario. No se demostró que la lluvia de esa estación anticipe subidas de nivel. Confirmar la cuenca y los relojes antes de usar el cruce.")
        fig.text(.075,.336,"Vista exportada del tablero · Sensibilidad del reloj, sin ciclo diurno",fontsize=11,fontweight="bold",color=TEAL)
        svg(fig.add_axes([.075,.118,.85,.185]),"docs/vista_rezagos.svg")
        fig.text(.075,.084,"Rezago positivo: radiación antecede a temperatura. Escenario de reloj no confirmado.",fontsize=8,color=INK)
        pdf.savefig(fig);plt.close(fig)
