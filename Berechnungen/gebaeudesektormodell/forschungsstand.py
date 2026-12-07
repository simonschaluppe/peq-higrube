"""Quarto intern: veröffentliche ausschließlich geprüfte Exporte der aktiven Analyse."""
from pathlib import Path
import json
import pandas as pd
import plotly.graph_objects as go

base = Path(__file__).resolve().parent
src = base / 'outputs/konsolidierung'
out = base.parents[1] / 'Kapitel/_generated'
meta = json.loads((src/'herkunft.json').read_text('utf8'))
early, late = meta['aktiv']
def read(name):
    return pd.read_csv(src / (name+'.csv'))
def fmt(x):
    return f'{x:.2f}'.replace('.', ',')
def table(cols, rows):
    return '\n'.join('| ' + ' | '.join(map(str,row))+' |' for row in [cols,['---']+['---:']*(len(cols)-1),*rows])

peq=read('peq_beitrag').set_index(['Szenario','Kriterium'],verify_integrity=True)
names=['Stromsaldo > 0','PEI_balance ≥ 0','PE · GFZ-Verteilung 2021']
labels=['Positiver Stromsaldo','PE mit typologischer GFZ','PE mit GFZ-Verteilung 2021']
def val(s,k,col='NGF %'):
    return peq.loc[(s,names[k]),col]
rates=read('massnahmenraten').query("Ebene=='Rate'")
assert read('flusskontrollen').Status.eq('OK').all()
energy=read('szenarienvergleich').set_index('Szenario')
bu=energy.loc['Bottom-up 2040']
td=energy.loc['transition_2040']
gap=bu.Gebäudestrom-td.Gebäudestrom
budget=read('nutzerstrombudget').iloc[0]
assert abs(gap-budget['Differenz TWh/a'])<1e-6
data=json.loads((base/'outputs/dashboard/dashboard_data.json').read_text('utf8'))
assert data['provenance']['manifest_sha256']==meta['manifest_sha256']
assert len(data['tables']['peq_beitrag'])==len(peq)
for row in data['tables']['peq_beitrag']:
    assert abs(peq.loc[(row['Szenario'],row['Kriterium']),'NGF %']-row['NGF %'])<1e-6

text=f"""**Lieferstand {meta['stand']} · Gewichtung V4.2 · Simulation V4**

Im Jahr 2040 erreichen **{fmt(val(late,1))} %** der Nettogrundfläche das Primärenergieziel mit der typologischen Geschoßflächenzahl (GFZ). Mit der empirischen Dichteverteilung von 2021 sind es **{fmt(val(late,2))} %**. Die Zuordnung der Dichte verändert die Bewertung um {fmt(val(late,1)-val(late,2))} Prozentpunkte. Die physische Strombilanz bleibt gleich.

[Dashboard öffnen](../Berechnungen/gebaeudesektormodell/Internes_Kalibrierungsdashboard.ipynb#sector-dashboard) · [Datenstand und offene Entscheidungen](datenstand-intern.qmd)

## Beitrag der Plus-Energie-Typologien

{table(['Kriterium','NGF 2024 [%]','NGF 2040 [%]','PV-Anteil 2040 [%]','Stromsaldo 2040 [TWh/a]'],[[labels[i],fmt(val(early,i)),fmt(val(late,i)),fmt(val(late,i,'PV %')),fmt(val(late,i,'Saldo TWh/a'))] for i in range(3)])}

Jede Zeile beschreibt dieselben Gebäude unter einer anderen Bewertungsregel. Die Anteile dürfen nicht addiert werden. Die PV-Spalte gibt den Anteil an der gesamten modellierten Gebäude-PV an. Der Stromsaldo umfasst nur die nach dem jeweiligen Kriterium erfolgreichen Flächen. Räumliche Quartiersgrenzen und eine separate Mobilitätsbewertung sind offen.

[Gewichtung und kumulative Beitragskurve](../Berechnungen/gebaeudesektormodell/Gebaeudesektormodell_Analyse.ipynb#beitrag-der-zielerreicher)

## Strombedarf in Österreich

{table(['Strom in TWh/a','UBA Transition','Mit Bottom-up-Gebäuden','Differenz'],[[k,fmt(td[k]),fmt(bu[k]),fmt(bu[k]-td[k])] for k in ['Gebäudestrom','Österreich']])}

Der Austausch des Gebäudestroms erhöht die nationale Nachfrage um **{fmt(100*gap/td['Österreich'])} %**. Alle übrigen Sektoren bleiben konstant. Bei unverändertem technischem Strombedarf dürfte der Nutzerstrom {fmt(budget['Budget TWh/a'])} TWh/a betragen. Das entspricht einer Reduktion um {fmt(budget['Reduktion %'])} % gegenüber dem Gebäudemodell. Die Ursache dieser Differenz ist offen.

[Anwendungen und Stromdeckung](../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/02_Szenarienvergleich.ipynb) · [Nationale Allokation](../Berechnungen/sektorenmodell/allokation.ipynb)

## Flächenströme 2024–2040

{table(['Maßnahme','Mio. m² NGF/a','% der NGF 2024 pro Jahr'],[[r.Massnahme,fmt(r['Mio. m²/a']),fmt(r.Rate_pct_pro_Jahr)] for _,r in rates.iterrows()])}

Die Rekonstruktion zeigt einen zulässigen Übergang zwischen zwei festen Zuständen. Die Jahresmittel über 16 Jahre können sich überschneiden. Die Diagramme zeigen die erhaltenen Bestandsflächen. Neubau und Abriss stehen separat in der Tabelle.

[Übergangsregeln und Kontrollen bei Raphael](../Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert/notebooks/03_Flaechenstroeme.ipynb)
"""
flows=read('flaechenstroeme')
for i,(key,title) in enumerate([('quality','Hüllqualität'),('energy','Energieversorgung')]):
    t=flows.groupby(['pre_'+key,'post_'+key]).NGF_m2.sum().reset_index()
    a,b=[list(t.iloc[:,j].unique()) for j in [0,1]]
    fig=go.Figure(go.Sankey(node=dict(label=['2024 '+x for x in a]+['2040 '+x for x in b],color=['#66859a']*len(a)+['#08786e']*len(b)),
        link=dict(source=[a.index(x) for x in t.iloc[:,0]],target=[len(a)+b.index(x) for x in t.iloc[:,1]],value=t.NGF_m2/1e6),valuesuffix=' Mio. m² NGF'))
    fig.update_layout(height=max(420,38*max(len(a),len(b))),margin=dict(l=12,r=12,t=15,b=15))
    text+='\n### '+title+'\n\n```{=html}\n'+fig.to_html(full_html=False,include_plotlyjs=(i==0),div_id='fluss-'+key)+'\n```\n'
(out/'forschungsstand.qmd').write_text(text,'utf8')
