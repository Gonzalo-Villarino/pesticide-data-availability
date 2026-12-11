from pathlib import Path
import csv,itertools,json
p=Path(__file__).resolve().parents[1];o=p/'02_Data'
def load(n):return list(csv.DictReader(open(o/n)))
r=load('pesticide_use_grid.csv');countries=sorted({x['Country_code'] for x in r});rows=[]
for c,k in itertools.product(sorted({x['Crop_code'] for x in r}),['F','H','I']):
 for a,b in itertools.combinations(countries,2):
  aa={int(x['Year']):x for x in r if x['Country_code']==a and x['Crop_code']==c and x['Pesticide_code']==k and x['Unit']=='KG' and x['Value']!=''}
  bb={int(x['Year']):x for x in r if x['Country_code']==b and x['Crop_code']==c and x['Pesticide_code']==k and x['Unit']=='KG' and x['Value']!=''}
  common=sorted(set(aa)&set(bb));rows.append(dict(Crop=next(x['Crop'] for x in r if x['Crop_code']==c),Crop_code=c,Pesticide_code=k,Country_A=a,Country_B=b,Same_year_observations=len(common),Shared_years=', '.join(map(str,common)) or 'None',Latest_shared_year=max(common) if common else None,Decision='Candidate for scope review' if common else 'No same-year numeric KG overlap',Caveat='Shared crop/group/year does not harmonise survey scope, protected cultivation, estimation or treated area. Not approved comparative inference.'))
with (o/'comparison_candidates.csv').open('w',newline='') as f:w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)
print('Candidate crop/group/country pair combinations',len(rows),'with same-year overlap',sum(x['Same_year_observations']>0 for x in rows));print([x for x in rows if x['Same_year_observations']][:6])
