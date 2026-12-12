"""Conditional 2040 heat/PV allocations on two reconstructed stock pathways."""
from pathlib import Path
import json
import sys
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt

paper = Path(__file__).resolve().parents[1]
model = paper.parents[1] / "Berechnungen/gebaeudesektormodell/Gebaeudesektor_konsolidiert"
tables = paper / "results/tables"
sys.path.insert(0,str(model/"modell"))
from gebaeudesektor import WP_QUALITAETEN

pvclasses = ["PV0","PV30","PV70","PV90"]
profiles = {
    "Moderate": ([15,45,35,5],[40,45,14,1],.20),
    "Low": ([35,50,14,1],[65,30,5,0],.10),
    "Stress": ([55,40,5,0],[80,19,1,0],0),
    "Stress + retrofit": ([55,40,5,0],[80,19,1,0],.10)}
dims = ["geometry","quality","energy","pv","flex","weather","mass"]
sources = {"Main":"Transition_2040_v4_2_HighDH","Efficiency":"Paper_2040_Effizienz"}
rules = json.loads((model/"config/flaechenstroeme/uebergaenge.json").read_text(encoding="utf8"))["regeln"]["energy"]["gruppen"]
improvements = json.loads((model/"config/flaechenstroeme/massnahmen.json").read_text(encoding="utf8"))["thermische_sanierung"]["verbesserungen"]
sim = pd.read_parquet(model/"data/simulation/scenarios_v4.parquet",columns=["scenario_name","PV_total","EUI_el_total","EUIev_el"])
sim[dims]=sim.scenario_name.str.split("|",expand=True).apply(lambda c:c.str.strip())
sim["power"]=sim.EUI_el_total-sim.EUIev_el
lookup=sim.set_index(dims)[["PV_total","power"]]
assert lookup.index.is_unique

def cohorts(pathway, case):
    cache=tables/f"pv_heat_cohorts_{pathway.lower()}.csv.gz"
    folder=model/"results/flaechenstroeme"/("Bestand_2024_v4_2red__"+case)
    if not (folder/"Fluesse.csv").exists():
        return pd.read_csv(cache,keep_default_na=False)
    old=pd.read_csv(folder/"Fluesse.csv",sep=";")
    new=pd.read_csv(folder/"Neubau.csv",sep=";")
    old["cohort"]="Other existing"
    for rule in improvements:
        old.loc[old.pre_quality.isin(rule["pre"]) & old.post_quality.isin(rule["post"]),"cohort"]="Renovated"
    new=new.assign(cohort="New",pre_energy="New",pre_pv="PV0")
    data=pd.concat([old,new]).rename(columns=lambda c:c.removeprefix("post_"))
    data["energy"]=data.energy.where(data.energy.ne("DH"),data.weather.map({"Wien":"FW_Wien","Innsbruck":"FW_erneu"}))
    keys=dims+["pre_energy","pre_pv","cohort"]
    data=data.groupby(keys,as_index=False).NGF_m2.sum()
    data=data.loc[data.NGF_m2>0].reset_index(drop=True)
    data.to_csv(cache,index=False,compression={"method":"gzip","mtime":0})
    return data

def pv_allocation(data, path):
    if path=="Reference":
        return data
    new,ren,retrofit=profiles[path]
    result=[]
    for group, fractions in [("New",new),("Renovated",ren),("Other existing",[100*(1-retrofit),100*retrofit,0,0])]:
        pool=data.loc[data.cohort.eq(group)]
        for idx,fraction in enumerate(fractions):
            if not fraction: continue
            rank=pool.pre_pv.map(pvclasses.index)
            if group=="Other existing": rank=rank.where(rank>0,idx)
            else: rank=rank.clip(lower=idx)
            result.append(pool.assign(pv=rank.map(dict(enumerate(pvclasses))),NGF_m2=pool.NGF_m2*fraction/100))
    return pd.concat(result,ignore_index=True)

def category(energy):
    return "DH" if energy.startswith("FW_") else energy

def allowed(pre,post):
    return pre=="New" or pre==post or any(pre in g["pre"] and post in g["post"] for g in rules)

def heat_allocation(data,district,hp):
    all_parts=[]
    dense=data.geometry.isin(["MFH_4G","GWB_5G","GWB_7G"])
    low=data.geometry.isin(["EFH_1G","EFH_2G","RH_2G"]) & (data.energy.str.startswith("WP_")|data.energy.eq("Bio"))
    all_parts.append(data.loc[~(dense|low)])
    reached={}
    for name,mask,target in [("dense",dense,district),("low",low,hp)]:
        part=data.loc[mask].copy()
        district_type=part.weather.map({"Wien":"FW_Wien","Innsbruck":"FW_erneu"})
        assert district_type.notna().all()
        # Retain existing or reference pump technology; use air-source for fresh conversions.
        pump=part.energy.where(part.energy.str.startswith("WP_"),"WP_Luft")
        pump=pump.where(~part.pre_energy.str.startswith("WP_"),part.pre_energy)
        first,second=(district_type,pump) if name=="dense" else (pump,pd.Series("Bio",index=part.index))
        def valid(dest):
            return np.array([allowed(category(a),category(b)) for a,b in zip(part.pre_energy,dest)]) & (~dest.str.startswith("WP_")|part.quality.isin(WP_QUALITAETEN))
        a,b=valid(first),valid(second)
        free=a&b
        only_a=a&~b
        fixed=part.NGF_m2[only_a].sum()
        margin=part.NGF_m2[free].sum()
        fraction=np.clip((target*part.NGF_m2.sum()-fixed)/margin,0,1)
        prob=only_a.astype(float)+free.astype(float)*fraction
        all_parts.extend([part.loc[~(a|b)],part.loc[a].assign(energy=first[a],NGF_m2=part.NGF_m2[a]*prob[a]),
                          part.loc[b].assign(energy=second[b],NGF_m2=part.NGF_m2[b]*(1-prob[b]))])
        reached[name]=100*(fixed+margin*fraction)/part.NGF_m2.sum()
    out=pd.concat(all_parts,ignore_index=True)
    return out[out.NGF_m2.gt(0)],reached

def score(data):
    weights=data.groupby(dims).NGF_m2.sum()
    energy=lookup.reindex(weights.index)
    assert energy.notna().all().all()
    return energy.mul(weights,axis=0).sum()/1e9

rows=[]
distributions=[]
for pathway,case in sources.items():
    data=cohorts(pathway,case)
    ref=score(data)
    expected=pd.read_csv(tables/"stock_sensitivities_2040.csv").set_index("scenario").loc[case]
    np.testing.assert_allclose(ref,[expected.pv_TWh_a,expected.electricity_TWh_a],atol=1e-5)
    for path in ["Reference",*profiles]:
        pv=pv_allocation(data,path)
        for group,g in pv.groupby("cohort"):
            shares=100*g.groupby("pv").NGF_m2.sum().reindex(pvclasses,fill_value=0)/g.NGF_m2.sum()
            distributions.append(dict(pathway=pathway,pv_path=path,cohort=group,area_million_m2=g.NGF_m2.sum()/1e6,**shares.to_dict()))
        for dh in [.80,.95]:
            for hp in [.60,.85]:
                out,reached=heat_allocation(pv,dh,hp)
                np.testing.assert_allclose(out.NGF_m2.sum(),data.NGF_m2.sum(),rtol=1e-12)
                e=score(out)
                heat=out.groupby("energy").NGF_m2.sum()/out.NGF_m2.sum()*100
                rows.append(dict(pathway=pathway,pv_path=path,dense_target_pct=100*dh,house_target_pct=100*hp,
                                 dense_DH_pct=reached["dense"],house_pool_HP_pct=reached["low"],
                                 national_DH_pct=heat[heat.index.str.startswith("FW_")].sum(),
                                 national_HP_pct=heat[heat.index.str.startswith("WP_")].sum(),national_bio_pct=heat["Bio"],
                                 pv_TWh=e.PV_total,demand_TWh=e.power,balance_TWh=e.PV_total-e.power))
results=pd.DataFrame(rows)
results.to_csv(tables/"pv_heat_sensitivity.csv",index=False)
pvshares=pd.DataFrame(distributions)
pvshares.to_csv(tables/"pv_cohort_shares.csv",index=False)
print(pvshares.query("pathway=='Main' and pv_path in ['Reference','Stress']").round(2).to_string(index=False))
print(results.query("pathway=='Main'").groupby("pv_path").balance_TWh.agg(["min","max"]).round(2))
print(results.groupby(["pathway","dense_target_pct","house_target_pct"])[["dense_DH_pct","house_pool_HP_pct"]].first().round(1))
print(results.query("pathway=='Efficiency'").groupby("pv_path").balance_TWh.agg(["min","max"]).round(2))
plt.rcParams["svg.fonttype"]="none"
fig,axes=plt.subplots(2,2,sharex=True,sharey=True,figsize=(10,6),layout="constrained")
paths=["Reference","Moderate","Low","Stress"]
for ax,((hp,dh),group) in zip(axes.flat,results.query("pathway=='Main'").groupby(["house_target_pct","dense_target_pct"])):
    g=group.set_index("pv_path").loc[paths]
    for i,r in enumerate(g.itertuples()):
        ax.plot([r.pv_TWh,r.demand_TWh],[i,i],color="#849398",lw=2,zorder=1)
    ax.scatter(g.pv_TWh,range(4),marker="D",s=40,color="#a65728",label="Roof PV",zorder=2)
    ax.scatter(g.demand_TWh,range(4),s=42,color="#007669",label="Building demand",zorder=3)
    ax.set(title=f"Dense housing: {dh:.0f}% DH target  |  Houses: {hp:.0f}% HP target",yticks=range(4),yticklabels=paths,ylim=(3.6,-.6))
    ax.grid(axis="x",alpha=.22)
    ax.spines[["right","top"]].set_visible(False)
for ax in axes[-1]: ax.set_xlabel("Annual electricity (TWh)")
fig.legend(*axes.flat[0].get_legend_handles_labels(),loc="outside lower center",ncol=2,frameon=False)
fig.savefig(paper/"results/figures/pv_heat_sensitivity.svg")
plt.close(fig)
fig,axes=plt.subplots(1,3,figsize=(11,3.8),sharey=True,layout="constrained")
for ax,cohort in zip(axes,["New","Renovated","Other existing"]):
    data=pvshares.query("pathway=='Main' and cohort==@cohort").set_index("pv_path").loc[paths]
    left=np.zeros(len(data))
    for label,colour in zip(pvclasses,["#dce2e5","#9dc8be","#438b80","#224e60"]):
        ax.barh(range(4),data[label],left=left,color=colour,label=label)
        left+=data[label].to_numpy()
    np.testing.assert_allclose(left,100)
    ax.set(title=cohort,xlabel="Share of cohort NFA (%)",xlim=(0,100),yticks=range(4),yticklabels=paths,ylim=(3.6,-.6))
    ax.spines[["right","top"]].set_visible(False)
fig.legend(*axes[0].get_legend_handles_labels(),loc="outside lower center",ncol=4,frameon=False)
fig.savefig(paper/"results/figures/pv_cohort_mix.svg")
plt.close(fig)
