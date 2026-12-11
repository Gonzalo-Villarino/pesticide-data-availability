from pathlib import Path
import json,csv,itertools,collections
p=Path(__file__).resolve().parents[1];s=p/'01_Sources';out=p/'02_Data'
j=json.loads((s/'aei_pestuse.json').read_text());dims=j['id'];size=j['size'];maps={d:{int(v):k for k,v in j['dimension'][d]['category']['index'].items()} for d in dims}
def dec(i):
 a={}
 for d,n in reversed(list(zip(dims,size))):a[d]=maps[d][i%n];i//=n
 return a
flag_labels=j.get('extension',{}).get('status',{}).get('label',{})
assert 'confidential' in flag_labels.get('|C','').lower()
provenance=json.loads((p/'01_Sources/provenance.json').read_text())
retrieved=next(x['retrieved'] for x in provenance if x['file']=='aei_pestuse.json')
eumuda_retrieved=next(x['retrieved'] for x in provenance if x['file']=='eumuda_apple.json')
cells={}
for key in set(j.get('value',{}))|set(j.get('status',{})):
 d=dec(int(key));v=j.get('value',{}).get(key);flag=j.get('status',{}).get(key,'');cells[(d['geo'],d['crops'],d['pesticid'],d['unit'],d['time'])]=(v,flag)
crops={'F1110':('Apples','MABSD'),'F1120':('Pears','PYUCO'),'V4100':('Carrots','DAUCS'),'S0000':('Strawberries','FRAAN'),'I4000':('Hops','HUMLU')};geos={'CH':'Switzerland','DE':'Germany','ES':'Spain','FR':'France','IT':'Italy','NL':'Netherlands','PL':'Poland'};groups={'F':'Fungicides and bactericides','H':'Herbicides, haulm destructors and moss killers','I':'Insecticides and acaricides'}
countryalias={'the Netherlands':'NL',**{v:k for k,v in geos.items()}}
eum=[]
for f in s.glob('eumuda_*.json'):
 d=json.loads(f.read_text());assert len(d['data'])==d['recordsFiltered']
 for row in d['data']:
  if row['country_name'] in countryalias and row['crop_eppo_code'] in {v[1] for v in crops.values()}:eum.append(row)
# Exact species-code match only; exclude qualifier-specific entries from status assignment.
status={};ambiguous=[]
for c,(name,ep) in crops.items():
 for g in geos:
  rows=[x for x in eum if x['crop_eppo_code']==ep and countryalias[x['country_name']]==g and not any(x.get(k) for k in ['crop_qualifier_free_field','crop_qualifier','crop_qualifier_2','crop_qualifier_3'])]
  labels={x['is_minor'] for x in rows}
  assert labels <= {'minor','major'}
  exact_any=[x for x in eum if x['crop_eppo_code']==ep and countryalias[x['country_name']]==g]
  status[g,c]=('/'.join(sorted(labels)).title() if len(labels)==1 else ('Qualified only' if exact_any else 'No exact record') if not labels else 'Conflicting')
  if len(labels)>1:ambiguous.append((g,c))
raw=[]
for g,c,k,u,y in itertools.product(geos,crops,groups,['KG','HA'],range(2010,2025)):
 v,flag=cells.get((g,c,k,u,str(y)),(None,''));raw.append(dict(Country=geos[g],Country_code=g,Crop=crops[c][0],Crop_code=c,Pesticide_group=groups[k],Pesticide_code=k,Unit=u,Year=y,Value=v,Source_flag=flag,Numeric_available=int(v is not None),Observation_status='Numeric reported' if v is not None else 'Confidential' if 'confidential' in flag_labels.get(flag,'').lower() else 'Country not returned in slice' if g not in j['dimension']['geo']['category']['index'] else 'No numeric value in extract',Dataset='aei_pestuse'))
def write(name,rows):
 with (out/name).open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
write('pesticide_use_grid.csv',raw);write('eumuda_exact_species_records.csv',eum)
area=list(csv.DictReader(open(p/'01_Sources/apro_cpsh1_area_snapshot.csv')));amap={(x['Country_code'],x['Crop_code'],int(x['Year'])):x for x in area}
assert all(not x['Area_ha'] or abs(float(x['Area_ha'])-1000*float(x['Area_thousand_ha']))<1e-7 for x in area)
coverage=[];matched=[]
for g,c in itertools.product(geos,crops):
 kg=[x for x in raw if x['Country_code']==g and x['Crop_code']==c and x['Unit']=='KG'];years=sorted({x['Year'] for x in kg if x['Value'] is not None});recent=sorted({x['Year'] for x in kg if x['Value'] is not None and x['Year']>=2020})
 sameyears=sorted({y for y in years if (g,c,y) in amap and amap[g,c,y]['Reported']=='1'})
 coverage.append(dict(Country=geos[g],Country_code=g,Crop=crops[c][0],Crop_code=c,Eppo_code=crops[c][1],Crop_status=status[g,c],Reported_years=len(years),Recent_reported_years=len(recent),Years_available=', '.join(map(str,years)) or 'None in extract',Latest_year=max(years) if years else None,Matched_area_years=len(sameyears),Matching_years=', '.join(map(str,sameyears)) or 'None',Coverage_label=f'Years with data: {len(years)}',Status_label=status[g,c],Country_crop=crops[c][0]+' | '+geos[g],Coverage_note='Presence of numeric KG in at least one of F/H/I; not all pesticides. 2010–2024.',Classification_note=('Conflicting unqualified species records; do not resolve automatically.' if status[g,c]=='Conflicting' else 'No unqualified exact-species match; group-level records excluded; do not infer minor status.' if status[g,c] in ['No exact record','Qualified only'] else 'Unqualified exact-species public EUMUDA match; current snapshot, not historical/legal determination.')))
 for row in kg:
  a=amap.get((g,c,row['Year']))
  if row['Value'] is not None and a and a['Reported']=='1':matched.append({**row,'Area_ha':a['Area_ha'],'Area_flag':a['Source_flag'],'Join_note':'Same country, crop code and year only; total crop area in hectares, not treated hectares. Crop scopes need review. Area extract covers 2014–2023 only. No intensity ratio calculated.'})
write('coverage_tableau.csv',coverage)
if matched:write('same_year_join_audit.csv',matched)
summary={'grid_cells':len(raw),'source_numeric_cells':sum(x['Numeric_available'] for x in raw),'country_crop_pairs':len(coverage),'pairs_with_any_KG':sum(x['Reported_years']>0 for x in coverage),'recent_pairs':sum(x['Recent_reported_years']>0 for x in coverage),'eumuda_matched_pairs':sum(x['Crop_status'] in ['Minor','Major'] for x in coverage),'ambiguous':ambiguous,'same_year_numeric_group_rows':len(matched),'matched_country_crop_pairs':len({(x['Country_code'],x['Crop_code']) for x in matched}),'source_flags':dict(collections.Counter(x['Source_flag'] for x in raw if x['Source_flag']))}
(out/'checks.json').write_text(json.dumps(summary,indent=2));print(json.dumps(summary,indent=2))

# Reporting-period summaries, not annual completeness scores.
import statistics
period_rows=[]
for g,c in itertools.product(geos,crops):
 for lo,hi in [(2010,2014),(2015,2019),(2020,2024)]:
  rr=[x for x in raw if x['Country_code']==g and x['Crop_code']==c and x['Unit']=='KG' and lo<=x['Year']<=hi]
  years=sorted({x['Year'] for x in rr if x['Value'] is not None})
  confidential=[x for x in rr if x['Observation_status']=='Confidential']
  period_rows.append(dict(Country=geos[g],Country_code=g,Crop=crops[c][0],Crop_status=status[g,c],Period=f'{lo}–{hi}',Years_with_data=len(years),Any_numeric=int(bool(years)),Numeric_group_years=sum(x['Numeric_available'] for x in rr),Confidential_cells=len(confidential),Years_available=', '.join(map(str,years)) or 'No numeric year',Eurostat_updated=j['updated'],Eurostat_retrieved=retrieved,EUMUDA_retrieved=eumuda_retrieved,Scope='KG for F/H/I only; no annual reporting requirement implied'))
write('reporting_periods.csv',period_rows)
stats=[]
for period in ['2010–2014','2015–2019','2020–2024']:
 rr=[x for x in period_rows if x['Period']==period];vals=[x['Years_with_data'] for x in rr]
 stats.append(dict(Scope='All 35 selected country–crop pairs',Period=period,Pairs=len(rr),Pairs_with_data=sum(x['Any_numeric'] for x in rr),Percent_with_data=round(100*sum(x['Any_numeric'] for x in rr)/len(rr),2),Median_years=statistics.median(vals),Min_years=min(vals),Max_years=max(vals),Confidential_cells=sum(x['Confidential_cells'] for x in rr)))
write('descriptive_statistics.csv',stats)
# Chart-ready timeline: availability counts, never pesticide quantities.
timeline=[]
for g,c,y in itertools.product(geos,crops,range(2010,2025)):
 rr=[x for x in raw if x['Country_code']==g and x['Crop_code']==c and x['Year']==y and x['Unit']=='KG'];n=sum(x['Numeric_available'] for x in rr)
 timeline.append(dict(Country=geos[g],Country_code=g,Crop=crops[c][0],Crop_code=c,Year=y,Numeric_groups=n,Any_numeric=int(n>0),Crop_status=status[g,c],Source_status='; '.join(x['Pesticide_code']+': '+x['Observation_status']+((' ['+x['Source_flag']+']') if x['Source_flag'] else '') for x in rr),Dataset='Eurostat aei_pestuse',Eurostat_updated=j['updated'],Eurostat_retrieved=retrieved,EUMUDA_retrieved=eumuda_retrieved))
write('availability_timeline.csv',timeline)
assert len(timeline)==525 and len(period_rows)==105
assert sum(x['Numeric_groups'] for x in timeline)==sum(x['Numeric_available'] for x in raw if x['Unit']=='KG')
assert len({(x['Country_code'],x['Crop_code']) for x in coverage})==35
assert all(x['Value'] is None or x['Value']>=0 for x in raw)
summary['KG_numeric_cells']=sum(x['Numeric_available'] for x in raw if x['Unit']=='KG')
summary['HA_numeric_cells']=sum(x['Numeric_available'] for x in raw if x['Unit']=='HA')
summary['classification_counts']=dict(collections.Counter(x['Crop_status'] for x in coverage))
summary['median_years_all_pairs']=statistics.median(x['Reported_years'] for x in coverage)
summary['period_statistics']=stats
summary['confidential_cells']=[x for x in raw if x['Observation_status']=='Confidential']
(out/'checks.json').write_text(json.dumps(summary,indent=2))
print(json.dumps(stats,indent=2))

# Explicit dimension membership and descriptive sensitivity analyses.
for row in period_rows:
 row['Country_in_source_dimension']=int(row['Country_code'] in j['dimension']['geo']['category']['index'])
 row['Availability_category']=('Country not returned' if not row['Country_in_source_dimension'] else str(row['Years_with_data'])+' years')
 row['Cell_label']=('—' if not row['Country_in_source_dimension'] else str(row['Years_with_data']))+('*' if row['Confidential_cells'] else '')
 row['Coverage_caveat']='Periodic surveys; no annual requirement. 0 = no numeric KG in selected F/H/I, not zero pesticide use. Snapshot may be revised.'
 row['Classification_caveat']='Current exact-species snapshot, not historical. Group/qualified records excluded; conflicts retained.'
write('reporting_periods.csv',period_rows)
sensitivity=[];frequency=[]
for period in ['2010–2014','2015–2019','2020–2024']:
 for scope,rows in [('Selected seven countries',[x for x in period_rows if x['Period']==period]),('Countries returned in source dimension',[x for x in period_rows if x['Period']==period and x['Country_in_source_dimension']])]:
  sensitivity.append(dict(Scope=scope,Period=period,Pairs=len(rows),Pairs_with_data=sum(x['Any_numeric'] for x in rows),Percent_with_data=round(100*sum(x['Any_numeric'] for x in rows)/len(rows),2)))
 for cat in ['Country not returned','0 years','1 years','2 years']:
  frequency.append(dict(Period=period,Category=cat,Pairs=sum(x['Period']==period and x['Availability_category']==cat for x in period_rows),Scope='35 selected country–crop pairs; repeated across periods'))
write('denominator_sensitivity.csv',sensitivity);write('frequency_statistics.csv',frequency)
summary['denominator_sensitivity']=sensitivity
summary['availability_distribution']=frequency
summary['source_geos']=j['dimension']['geo']['category']['label']
summary['qualifier_values']={k:sorted({str(x.get(k)) for x in eum}) for k in ['crop_qualifier_free_field','crop_qualifier','crop_qualifier_2','crop_qualifier_3']}
# Confirm sparse-decoding result with an independent forward linear-index lookup.
for row in raw:
 codes={'freq':'A','crops':row['Crop_code'],'pesticid':row['Pesticide_code'],'unit':row['Unit'],'geo':row['Country_code'],'time':str(row['Year'])}
 if any(codes[d] not in j['dimension'][d]['category']['index'] for d in dims):
  assert row['Value'] is None
  continue
 ix=0
 for d,n in zip(dims,size): ix=ix*n+j['dimension'][d]['category']['index'][codes[d]]
 assert row['Value']==j['value'].get(str(ix))
summary['independent_index_check']='All requested cells verified against forward indexing'
(out/'checks.json').write_text(json.dumps(summary,indent=2))
# Present-day classification kept explicitly separate from historical observations.
for rows in [period_rows,timeline]:
 for row in rows:
  row['EUMUDA_status_snapshot_2026_12_11']=row.pop('Crop_status')
  row['Source_note']='Independent analysis of Eurostat public data; EUMUDA/MUCF classification snapshot. Not original measurements or official MUCF output.'
  row['Specific_caveat']=('Germany hops: H (herbicides) confidential in2023; F and I numeric.' if row['Country_code']=='DE' and row['Crop']=='Hops' else 'Switzerland not returned as country dimension in requested Eurostat slice.' if row['Country_code']=='CH' else 'No numeric result is not evidence of no pesticide use; country/crop survey scope may differ.')
write('reporting_periods.csv',period_rows);write('availability_timeline.csv',timeline)
# Data artifact actually used for Tableau, separate from internal earlier iterations.
write('Pesticide_reporting_periods.csv',period_rows)
assert j['id']==['freq','crops','pesticid','unit','geo','time'] and j['size'][0]==1
assert set(j['status'].values()) <= {'|C'}
# Avoid pairing amounts and denominators in a screening audit.
for row in matched:
 row.pop('Value',None);row.pop('Area_ha',None)
write('same_year_join_audit.csv',matched)
# Within-country descriptions avoid pooling current crop status across countries.
country_stats=[]
for g in geos:
 for period in ['2010–2014','2015–2019','2020–2024']:
  rr=[x for x in period_rows if x['Country_code']==g and x['Period']==period]
  country_stats.append(dict(Country=geos[g],Country_code=g,Period=period,Selected_crops=5,Crops_with_numeric_data=sum(x['Any_numeric'] for x in rr),Country_in_source_dimension=rr[0]['Country_in_source_dimension']))
write('country_statistics.csv',country_stats)
for row in sensitivity:row['Percent_with_data']=round(row['Percent_with_data'],1)
write('denominator_sensitivity.csv',sensitivity)
