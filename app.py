"""GridCast Xmas • Gradio entry point."""
import os
import tempfile
from pathlib import Path
import gradio as gr
import pandas as pd
import plotly.graph_objects as go
from engine import DATA, replay, forecast
from uploads import parse

CSS = """
.gradio-container {max-width:1120px!important;margin:auto}
#hero {background:#073d36;color:white;border-radius:20px;padding:26px 30px;
background-image:radial-gradient(circle at 88% -70%,#318875,transparent 46%)}
#hero h1 {font:500 36px Georgia;color:#fff9e8;margin:8px 0}
#hero span {font:600 11px monospace;color:#f7cd80;letter-spacing:2px}
#hero p {color:#d6efe6;font-size:15px;margin:0}
footer {display:none!important}
"""


def chart(f,title,unit,adjusted=None):
    fig=go.Figure()
    def line(name,y,color,width=2,dash="solid",**kw):
        fig.add_scatter(x=f.ds,y=y,name=name,mode="lines",
                        line=dict(color=color,width=width,dash=dash),
                        hovertemplate="%{y:,.1f}<extra>"+name+"</extra>",**kw)
    line("P10",f.P10,"rgba(0,0,0,0)",0,showlegend=False)
    line("P10–90",f.P90,"rgba(0,0,0,0)",0,fill="tonexty",fillcolor="rgba(159,225,203,.45)")
    if adjusted is None and f.week.notna().any():
        line("Last week",f.week,"#888780",1.8,"dash")
    line("Forecast",f.P50,"#0F6E56",2.6)
    if adjusted is not None:
        line("Adjusted",adjusted.P50,"#B34A2F",2.6,"dash")
    if f.actual.notna().any():
        line("Actual",f.actual,"#1F1F1E",2.1)
    fig.update_layout(title=dict(text=title,font_size=17),height=345,
        margin=dict(l=58,r=14,t=48,b=28),hovermode="x unified",
        paper_bgcolor="#ffffff",plot_bgcolor="#ffffff",font_color="#23413b",
        legend=dict(orientation="h",y=-.17,font_size=11),
        yaxis=dict(title=unit,gridcolor="#e4ece8",zeroline=False),
        xaxis=dict(showgrid=False,tickformat="%H:%M" if len(f)<=24 else "%b %d<br>%H:%M"))
    return fig


def score(f,col="P50"):
    err=(f[col]-f.actual).abs().dropna()
    return f"{err.mean():,.1f}" if len(err) else "—"


def load(case,dip=0,live=False):
    if live:
        return replay(case,dip)
    f=pd.read_json(DATA/f"{case}-{int(dip)}.json")
    f.ds=pd.to_datetime(f.ds)
    return f


def campus(dip,live=False):
    rows=[]
    for case in ["fox","bull"]:
        f=load(case,0,live)
        adj=load(case,dip,live) if dip else f
        delta=(adj.P50-f.actual).abs().mean()-(f.P50-f.actual).abs().mean()
        msg="No change" if abs(delta)<.05 else f"{abs(delta):.1f} kWh {'lower' if delta<0 else 'higher'}"
        rows.extend([f"### {case.title()}  ·  {msg}\n{f.actual.count()} measured hours · MAE **{score(f)} → {score(adj)} kWh**",
                     chart(f,case.title()+"  /  24 hours","kWh",adj)])
    return rows


def single(case,live=False):
    f=load(case,0,live)
    unit="MW" if case=="pjm" else "kWh"
    return (f"Mean absolute error &nbsp; **{score(f)} {unit}** forecast · **{score(f,'week')} {unit}** last week",
            chart(f,"PJM East" if case=="pjm" else "Peacock",unit))


def upload(path,unit):
    try:
        f,h,note=parse(path)
    except (ValueError,UnicodeError,TypeError,OverflowError) as e:
        raise gr.Error(str(e)[:200]) from e
    out=forecast(f,h)
    count=out.actual.count()
    if count:
        note+=f" · MAE {score(out)} {unit} over {count} measured hours"
    dest=Path(tempfile.mkdtemp())/"gridcast.csv"
    out.drop(columns="week").to_csv(dest,index=False)
    return note,chart(out,"Hourly forecast",unit),str(dest)


with gr.Blocks(title="GridCast Xmas",delete_cache=(1800,3600)) as demo:
    gr.HTML("""<div id="hero"><span>GRIDCAST XMAS &nbsp; / &nbsp; MERRY SHIPMAS 2026</span>
    <h1>What happens when campus goes quiet?</h1>
    <p>A campus energy manager is planning for a holiday closure. Should they lower tomorrow's electricity forecast for both buildings, or does one forecast already reflect the quieter day?</p></div>""")
    with gr.Tab("Campus closures"):
        gr.Markdown("**24 November 2017** · The day after Thanksgiving. Try 0% and 50%. Compare each forecast with the meter readings. A lower mean absolute error (MAE) means a closer match.")
        dip=gr.Slider(0,50,50,step=5,label="Expected all-day reduction (%)")
        values=campus(50)
        targets=[]
        with gr.Row():
            for i in [0,2]:
                with gr.Column(min_width=310):
                    targets.extend([gr.Markdown(values[i]),gr.Plot(values[i+1],show_label=False)])
        dip.change(campus,dip,targets,queue=False,api_visibility="private")
        gr.Markdown("The 50% setting was selected after testing four scenarios. It is an illustration, not a rule for future holidays. The shaded band belongs to the original forecast.")
        gr.Button("Recalculate both buildings",variant="primary").click(lambda d:campus(d,True),dip,targets,concurrency_id="cpu",api_visibility="private")
    def panel(case,title,story):
        with gr.Tab(title):
            gr.Markdown(story)
            summary,fig=single(case)
            a=gr.Markdown(summary)
            b=gr.Plot(fig,show_label=False)
            gr.Button("Recalculate forecast",variant="primary").click(lambda:single(case,True),None,[a,b],concurrency_id="cpu",api_visibility="private")
    panel("peacock","July holiday","**Peacock · 11 July 2017** — Last Tuesday was Independence Day. What happens when we copy a holiday into a regular teaching week?")
    panel("pjm","Winter grid","**PJM East · 27–28 December 2017** — Follow 48 hours of electricity demand during a cold spell, using temperature and the US holiday calendar.")
    with gr.Tab("Your CSV"):
        gr.Markdown("Use hourly **ds, y** columns. Leave the last 1–168 y values blank. Include at least 168 history hours. Optional columns include **w_temp**, **is_holiday** and **actual** for scoring. Use public or anonymised data only. Files are processed on the host.")
        with gr.Row():
            file=gr.File(file_types=[".csv"],label="Hourly CSV")
            unit=gr.Radio(["kWh","kW","MW"],value="kWh",label="Unit")
        gr.File(value=str(DATA/"example.csv"),label="Download a sample CSV",interactive=False)
        run=gr.Button("Forecast demand",variant="primary")
        run.click(upload,[file,unit],[gr.Markdown(),gr.Plot(show_label=False),gr.File(label="Hourly quantiles")],concurrency_id="cpu",api_visibility="private")
    gr.Markdown("**Reading the charts** · The line shows the median forecast. Shading spans P10–P90. Demos use observed weather and local time. Cached results open immediately. Live runs may need to download model weights on first use.  \nData · Building Data Genome 2 · PJM East · Open-Meteo")

if __name__=="__main__":
    demo.queue(max_size=10).launch(css=CSS,theme=gr.themes.Soft(primary_hue="emerald"),max_file_size="5mb",ssr_mode=False)


