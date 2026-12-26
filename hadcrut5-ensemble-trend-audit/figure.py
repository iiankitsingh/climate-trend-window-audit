"""Render the published result table as deterministic vector graphics."""
import argparse,csv,json,math
from pathlib import Path
from xml.sax.saxutils import escape
def render(results):
    with (results/"windows.csv").open() as f:rows=[r for r in csv.DictReader(f) if int(r["end"])-int(r["start"])==29]
    ranks=json.loads((results/"rank_summary.json").read_text())
    c={"analysis":"#136F84","noninfilled":"#C07025"}
    vals=[float(r[k]) for r in rows for k in ("p025","p975")]
    ymin=math.floor(min(vals)*20)/20;ymax=math.ceil(max(vals)*20)/20
    x=lambda year:90+900*(year-1909)/(2025-1909)
    y=lambda value:90+340*(ymax-value)/(ymax-ymin)
    txt=['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="640" viewBox="0 0 1080 640">','<rect width="1080" height="640" fill="#fff"/>']
    def text(x0,y0,label,size=15,color="#253246",anchor="start",weight="normal"):
        txt.append(f'<text x="{x0}" y="{y0}" font-family="Arial, sans-serif" font-size="{size}" fill="{color}" text-anchor="{anchor}" font-weight="{weight}">{escape(label)}</text>')
    text(48,36,"HadCRUT5: uncertainty across historical 30-year trends",26,weight="bold")
    text(48,60,"Global annual temperature; 200 ensemble realizations per variant",15)
    for i in range(int(round(ymin*20)),int(round(ymax*20))+1):
        v=i/20;yy=y(v);txt.append(f'<line x1="90" y1="{yy:.2f}" x2="990" y2="{yy:.2f}" stroke="#DCE4EB"/>')
        text(80,f"{yy+5:.2f}",f"{v:.2f}",13,anchor="end")
    text(48,82,"°C/decade",13)
    for yr in (1909,1925,1950,1975,2000,2025):
        text(f"{x(yr):.2f}",454,str(yr),13,anchor="middle")
    text(540,478,"End year of 30-year window",14,anchor="middle")
    for v in c:
        rs=[r for r in rows if r["variant"]==v]
        coords=lambda key,lst:" ".join(f"{x(int(r['end'])):.2f},{y(float(r[key])):.2f}" for r in lst)
        txt.append(f'<polygon points="{coords("p025",rs)} {coords("p975",rs[::-1])}" fill="{c[v]}" opacity="0.16"/>')
        txt.append(f'<polyline points="{coords("mean",rs)}" fill="none" stroke="{c[v]}" stroke-width="2.8" stroke-linejoin="round"/>')
    for i,(v,label) in enumerate([("analysis","Infilled analysis"),("noninfilled","Non-infilled")]):
        xx=90+i*350;txt.append(f'<line x1="{xx}" y1="508" x2="{xx+35}" y2="508" stroke="{c[v]}" stroke-width="4"/>')
        text(xx+43,513,label,15)
        count=next(r['recent_rank1'] for r in ranks if r['variant']==v)
        text(xx,550,f"Recent window ranked first: {count}/200",16,c[v],weight="bold")
    text(48,596,"Lines: ensemble mean. Shaded area: 2.5th–97.5th percentiles of slopes across realizations.",14)
    text(48,619,"Not full observational or regression confidence intervals; overlapping windows are dependent.",13)
    txt.append('</svg>')
    (results/"trend-ensemble.svg").write_text("\n".join(txt)+"\n")
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("results",type=Path);render(p.parse_args().results)
