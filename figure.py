"""Static SVG chart from the saved numerical analysis."""
import csv
import sys
from pathlib import Path

def figure(results, output):
    p=Path(results)
    with (p/"rolling_30y.csv").open(newline="") as f:r=[row for row in csv.DictReader(f) if row["region"]=="global"]
    with (p/"trends.csv").open(newline="") as f:t={x["series"]:float(x["slope_c_per_decade"]) for x in csv.DictReader(f) if x["start"]=="1970" and x["hac_lag"]=="3"}
    w,h=1120,650; lines=['<svg xmlns="http://www.w3.org/2000/svg" width="1120" height="650" viewBox="0 0 1120 650">','<rect width="100%" height="100%" fill="#ffffff"/>','<g font-family="Arial, sans-serif" fill="#192c38">','<text x="36" y="38" font-size="26" font-weight="bold">Global warming: trend sensitivity and regional contrast</text>','<text x="36" y="64" font-size="15">Annual NASA GISS / NOAA NCEI records, complete years 1880–2025</text>','<text x="48" y="106" font-size="17" font-weight="bold">117 overlapping 30-year global trends</text>','<text x="700" y="106" font-size="17" font-weight="bold">NOAA 1970–2025 slopes</text>']
    x=lambda year:80+(year-1909)/116*560
    y=lambda val:470-(val+.08)/.36*330
    for z in (-.05,0,.05,.1,.15,.2,.25):
        yp=y(z);lines.append(f'<line x1="80" x2="640" y1="{yp:.1f}" y2="{yp:.1f}" stroke="{("#9aafba" if z==0 else "#e7eef0")}"/><text x="72" y="{yp+4:.1f}" text-anchor="end" font-size="12">{z:+.2f}</text>')
    for yy in (1909,1940,1970,2000,2025):
        xp=x(yy);lines.append(f'<text x="{xp:.1f}" y="490" text-anchor="middle" font-size="12">{yy}</text>')
    for key,color,label in (("nasa_slope","#ad4835","NASA GISTEMP"),("noaa_slope","#197591","NOAA GlobalTemp")):
        points=" ".join(f"{x(int(row['end'])):.2f},{y(float(row[key])):.2f}" for row in r)
        lines.append(f'<polyline points="{points}" fill="none" stroke="{color}" stroke-width="2.5"/>')
    lines.append('<text x="80" y="515" font-size="14">30-year window end year</text><text x="80" y="542" font-size="14" fill="#ad4835">NASA GISTEMP</text><text x="255" y="542" font-size="14" fill="#197591">NOAA GlobalTemp</text>')
    for i,(k,label) in enumerate((("noaa_arctic","60–90°N"),("noaa_land","Land"),("noaa_global","Global"),("noaa_ocean","Ocean"),("noaa_antarctic","60–90°S"))):
        val=t[k];yy=145+i*70;length=val/.60*270
        lines.append(f'<text x="700" y="{yy+18}" font-size="14">{label}</text><rect x="782" y="{yy}" height="28" width="{length:.2f}" fill="#197591"/><text x="{788+length:.2f}" y="{yy+18}" font-size="13">{val:.3f}</text>')
    lines.append('<text x="782" y="515" font-size="14">°C per decade</text><text x="48" y="603" font-size="13" fill="#526a75">Cross-product descriptive analysis; shared underlying observations; overlapping windows are not independent.</text><text x="48" y="625" font-size="13" fill="#526a75">Data: NASA GISTEMP v4, NOAA GlobalTemp v6.1.0 (November 2026); partial 2026 excluded.</text></g></svg>')
    Path(output).write_text("\n".join(lines)+"\n")

if __name__=="__main__":figure(sys.argv[1],sys.argv[2])
