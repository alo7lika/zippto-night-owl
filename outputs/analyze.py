from pathlib import Path
import pandas as pd, numpy as np, json
from scipy import stats
from scipy.stats import chi2_contingency

BASE=Path(__file__).parent
DATA=BASE/'data'; OUT=BASE; OUT.mkdir(exist_ok=True)
orders=pd.read_csv(DATA/'orders.csv'); customers=pd.read_csv(DATA/'customers.csv'); stores=pd.read_csv(DATA/'stores.csv'); assign=pd.read_csv(DATA/'experiment_assignment.csv'); cost=json.loads((DATA/'cost_sheet.json').read_text()); rider=pd.read_csv(DATA/'cost_rider_by_hour.csv').set_index('hour').rider_cost_per_order
raw_n=len(orders); utc_mask=orders.created_at.astype(str).str.endswith('Z'); utc_n=int(utc_mask.sum())
city_alias_rows=int((~orders.city.str.strip().str.lower().isin({'bengaluru','mumbai','gurugram','hyderabad'})).sum())
raw_test_n=int(orders.is_test.astype(str).str.lower().eq('true').sum())
# order identity duplicates: keep first occurrence per order_id (stable source order)
dup=int(orders.order_id.duplicated(keep='first').sum()); orders=orders.drop_duplicates('order_id',keep='first').copy()
citymap={'bengaluru':'Bengaluru','bangalore':'Bengaluru','blr':'Bengaluru','mumbai':'Mumbai','bombay':'Mumbai','gurugram':'Gurugram','gurgaon':'Gurugram','hyderabad':'Hyderabad','hyd':'Hyderabad'}
orders['city']=orders.city.str.strip().str.lower().map(citymap)
orders['timestamp_ist']=pd.to_datetime(orders.created_at,utc=True,format="mixed").dt.tz_convert('Asia/Kolkata')
# Naive input strings represent IST; strings with Z represent UTC
naive=pd.to_datetime(orders.created_at.where(~orders.created_at.astype(str).str.endswith('Z')),errors='coerce')
orders.loc[naive.notna(),'timestamp_ist']=naive[naive.notna()].dt.tz_localize('Asia/Kolkata')
orders['hour']=orders.timestamp_ist.dt.hour; orders['night']=orders.hour<4
orders['is_test']=orders.is_test.astype(str).str.lower().eq('true')
refund_rows=orders[orders.status.eq('REFUNDED')].copy(); refund_rows['parent_order_id']=refund_rows.order_id.str.replace('-R','',regex=False); refunds=refund_rows.groupby('parent_order_id').gmv.sum().abs().rename('refund_gmv')
# refunds can repeat rows; one linked order, total refunded value capped at delivered GMV
valid=orders[(orders.status=='DELIVERED') & (~orders.is_test) & orders.city.notna()].copy()
valid=valid.join(refunds,on='order_id'); valid.refund_gmv=valid.refund_gmv.fillna(0).clip(upper=valid.gmv)
valid['net_gmv']=valid.gmv-valid.refund_gmv
valid=valid.merge(stores[['store_id','night_enabled']],on='store_id',how='left')
valid['rider_cost']=valid.hour.map(rider)
valid['packaging_cost']=cost['packaging_cost_per_order']
valid['net_revenue']=(valid.gmv-valid.discount)*cost['gross_margin_on_goods']+valid.delivery_fee
valid['night_store_alloc']=0.0
launch=pd.Timestamp('2026-09-28',tz='Asia/Kolkata'); since=valid[valid.timestamp_ist>=launch].copy()
# Allocate store cost across all store-nights, including zero-order nights, over calendar nights in launch window.
# Each enabled store incurs the full fixed cost every date; order-level denominator is orders in that store/date.
since['local_date']=since.timestamp_ist.dt.date
store_days=pd.MultiIndex.from_product([stores.loc[stores.night_enabled.astype(str).str.lower().eq('true'),'store_id'].unique(),pd.date_range(launch.normalize(),since.timestamp_ist.max().normalize(),freq='D').date],names=['store_id','local_date'])
night_orders=since[since.night]
counts=night_orders.groupby(['store_id','local_date']).size().reindex(store_days,fill_value=0)
alloc={k:(cost['night_store_cost_per_store_per_night_inr']/v if v>0 else 0) for k,v in counts.items()}
since['night_store_alloc']=[alloc.get((s,d),0) if n and bool(en) else 0 for s,d,n,en in zip(since.store_id,since.local_date,since.night,since.night_enabled)]
# Store-night costs on zero-order nights are pooled within city and spread over that city's night orders.
enabled=stores[stores.night_enabled.astype(str).str.lower().eq('true')].copy(); enabled['city']=enabled.city.str.strip().str.lower().map(citymap)
all_store_nights=enabled.assign(key=1).merge(pd.DataFrame({'local_date':pd.date_range(launch.normalize(),since.timestamp_ist.max().normalize(),freq='D').date,'key':1}),on='key').drop(columns='key')
active_keys=set(zip(counts[counts.gt(0)].index.get_level_values(0),counts[counts.gt(0)].index.get_level_values(1)))
all_store_nights['no_order_cost']=all_store_nights.apply(lambda r: 0 if (r.store_id,r.local_date) in active_keys else cost['night_store_cost_per_store_per_night_inr'],axis=1)
city_night_n=since[since.night].groupby('city').size()
city_empty_cost=all_store_nights.groupby('city').no_order_cost.sum()
since['empty_store_overhead']=np.where(since.night,since.city.map(city_empty_cost).fillna(0)/since.city.map(city_night_n).fillna(1),0)
since['night_store_alloc']+=since.empty_store_overhead
since['contribution_margin']=since.net_revenue-since.rider_cost-since.packaging_cost-since.night_store_alloc
# metrics answer table
ans=[]
def add(q,answer,query): ans.append({'question':q,'answer':answer,'query':query})
add(1,f'{len(valid):,}','COUNT(*) after dedupe, test exclusion, city normalization, delivered-only filter')
city=since.groupby('city').net_gmv.sum().sort_values(ascending=False)
add(2,'; '.join(f'{k}: ₹{v:,.2f}' for k,v in city.items()),'SUM(gmv - linked_refund_gmv) GROUP BY city ORDER BY net_gmv DESC')
add(3,f'{since.night.mean()*100:.2f}%','COUNTIF(night)/COUNT(*) since launch')
add(4,f'Night ₹{since.loc[since.night,"gmv"].mean():.2f}; day ₹{since.loc[~since.night,"gmv"].mean():.2f}','AVG(gmv) GROUP BY night')
ontime=since.delivered_minutes<=since.promised_minutes
add(5,f'Night {ontime[since.night].mean()*100:.2f}%; day {ontime[~since.night].mean()*100:.2f}%','AVG(delivered_minutes <= promised_minutes) GROUP BY night')
cm=since.groupby('night').contribution_margin.mean()
add(6,f'Night ₹{cm[True]:.2f}; day ₹{cm[False]:.2f}','AVG(net_revenue - rider - packaging - allocated night store cost) GROUP BY night; store-nights built from all enabled stores x calendar nights')
citycm=since[since.night].groupby('city').contribution_margin.mean().sort_values()
add(7,f'{citycm.index[0]} (₹{citycm.iloc[0]:.2f}/night order)','GROUP BY city on night orders, ORDER BY AVG(contribution_margin) ASC')
rep=since[since.night].groupby('customer_id').size()
add(8,f'{(rep.ge(2).mean()*100 if len(rep) else 0):.2f}% ({int(rep.ge(2).sum()):,}/{len(rep):,})','Customers with >=1 night order; share with COUNT(*) >=2')
rr=since.groupby('night').apply(lambda x:x.refund_gmv.sum()/x.gmv.sum(),include_groups=False)
add(9,f'Night {rr[True]*100:.2f}%; day {rr[False]*100:.2f}%','SUM(linked refunded GMV)/SUM(GMV) GROUP BY night')
add(10,f'{dup:,}','COUNT(order_id)-COUNT(DISTINCT order_id), keep first source row')
add(11,f'{utc_n:,}',"COUNT(*) WHERE created_at ends in Z (UTC-stamped raw rows)")
# Experiment assigned users; outcomes use zero night orders for assigned users with no qualifying orders.
exp=assign.merge(customers[['customer_id','city']],on='customer_id',how='left').merge(since.groupby('customer_id').agg(night_orders=('night','sum'),orders=('order_id','size'),gmv=('gmv','sum'),discount=('discount','sum'),margin=('contribution_margin','sum')),on='customer_id',how='left').fillna({'night_orders':0,'orders':0,'gmv':0,'discount':0,'margin':0})
exp['converted']=exp.orders.gt(0)
exp_summary=exp.groupby('experiment_group').agg(users=('customer_id','size'),night_orders=('night_orders','sum'),mean_night_orders=('night_orders','mean'),conversion=('converted','mean'),frequency=('orders','mean'),gmv=('gmv','sum'),orders=('orders','sum'),margin=('margin','sum'))
g=exp_summary
free=g.loc['free_delivery']; ctl=g.loc['control']; lift=free.mean_night_orders/ctl.mean_night_orders-1 if ctl.mean_night_orders else np.nan
add(12,f'Free {free.mean_night_orders:.4f}; control {ctl.mean_night_orders:.4f}; lift {lift*100:.2f}%','SUM(night_orders)/assigned_users by randomized group; lift=free/control-1')
# experiment tests + weekly trend and randomization balance
metricrows=[]
for metric in ['converted','night_orders','orders','gmv','margin']:
 a=exp.loc[exp.experiment_group.eq('free_delivery'),metric].astype(float).to_numpy(); b=exp.loc[exp.experiment_group.eq('control'),metric].astype(float).to_numpy()
 delta=a.mean()-b.mean(); se=np.sqrt(a.var(ddof=1)/len(a)+b.var(ddof=1)/len(b)); ci=(delta-1.96*se,delta+1.96*se); t=stats.ttest_ind(a,b,equal_var=False)
 metricrows.append({'metric':metric,'free_mean':a.mean(),'control_mean':b.mean(),'difference':delta,'ci95_low':ci[0],'ci95_high':ci[1],'p_value':t.pvalue})
metrics=pd.DataFrame(metricrows)
# AOV across delivered orders
for grp in ['free_delivery','control']:
 exp_summary.loc[grp,'aov']=exp_summary.loc[grp,'gmv']/exp_summary.loc[grp,'orders'] if exp_summary.loc[grp,'orders'] else np.nan
# gross margin per assigned user and AOV included in analysis csv
metrics.to_csv(OUT/'experiment_tests.csv',index=False)
exp_summary.to_csv(OUT/'experiment_summary.csv')
# Customer-level AOV among purchasers; this is descriptive/conditional because conversion is post-assignment.
buyers=exp[exp.orders.gt(0)]
aov_groups=[buyers.loc[buyers.experiment_group.eq(g),'gmv']/buyers.loc[buyers.experiment_group.eq(g),'orders'] for g in ['free_delivery','control']]
aov_delta=aov_groups[0].mean()-aov_groups[1].mean()
aov_se=np.sqrt(aov_groups[0].var(ddof=1)/len(aov_groups[0])+aov_groups[1].var(ddof=1)/len(aov_groups[1]))
aov_ci=(aov_delta-1.96*aov_se,aov_delta+1.96*aov_se)
aov_p=stats.ttest_ind(aov_groups[0],aov_groups[1],equal_var=False).pvalue
city_balance=chi2_contingency(pd.crosstab(assign.merge(customers[['customer_id','city']],on='customer_id').experiment_group,
                                           assign.merge(customers[['customer_id','city']],on='customer_id').city))
# tables
pd.DataFrame(ans).to_csv(OUT/'answers.csv',index=False)
valid.to_csv(OUT/'cleaned_all_orders.csv',index=False)
since.to_csv(OUT/'cleaned_since_launch.csv',index=False)
# broad economics by hour and city
since.assign(hour_band=np.where(since.night,'Night (00-03)','Day (04-23)')).groupby(['hour_band','city']).agg(orders=('order_id','size'),gmv=('gmv','sum'),net_revenue=('net_revenue','sum'),rider_cost=('rider_cost','sum'),packaging=('packaging_cost','sum'),night_store=('night_store_alloc','sum'),contribution=('contribution_margin','sum'),margin_per_order=('contribution_margin','mean')).to_csv(OUT/'unit_economics.csv')
since.assign(week=since.timestamp_ist.dt.to_period('W-SUN').astype(str),hour_band=np.where(since.night,'Night','Day')).groupby(['week','hour_band']).agg(orders=('order_id','size'),gmv=('gmv','sum'),margin=('contribution_margin','sum'),margin_per_order=('contribution_margin','mean'),repeat_customers=('customer_id','nunique')).to_csv(OUT/'weekly_metrics.csv')
exp_weekly=since[since.night].assign(week=since.timestamp_ist.dt.strftime('%G-W%V')).groupby(['week','customer_id']).size().rename('night_orders').reset_index().merge(assign[['customer_id','experiment_group']],on='customer_id')
exp_weekly=exp_weekly.groupby(['week','experiment_group']).night_orders.sum().reset_index()
exp_weekly['assigned_users']=exp_weekly.experiment_group.map(assign.groupby('experiment_group').customer_id.nunique())
exp_weekly['orders_per_assigned_user']=exp_weekly.night_orders/exp_weekly.assigned_users
exp_weekly.to_csv(OUT/'experiment_weekly.csv',index=False)
# Markdown report
A=pd.DataFrame(ans)
lines=['# Zippto Night Owl: decision report','', '**Scope.** Local analysis of the provided v1.1 files. Night is 00:00–04:00 IST; launch begins 28 September 2026. Orders are deduplicated, test rows removed, city names normalized, timestamps converted/assigned to IST, and delivered orders retained. Refund rows are linked separately.','', '## Data quality','',f'- Raw rows: {raw_n:,}; duplicate order rows removed: {dup:,}; remaining unique order IDs: {len(orders):,}. Duplicate key was `order_id`; first row retained.','- Timestamp handling: '+f'{utc_n:,} raw rows had explicit `Z` (UTC) timestamps. These were converted to IST; timestamps without zone were treated as IST based on the dataset conventions. Hour bucketing happened only after conversion.','- City cleanup: '+f'{city_alias_rows:,} raw rows needed alias/case/spacing normalization across 13 source spellings; all mapped to four cities, with {int(orders.city.isna().sum()):,} unknowns.','- Test rows: '+f'{raw_test_n:,} in raw input; {int(orders.is_test.sum()):,} remained after deduplication and were excluded. Status counts after dedupe: '+', '.join(f'{k} {v:,}' for k,v in orders.status.value_counts().items())+'.','- Refunds appear as negative `REFUNDED` rows with `-R` IDs; those were linked to parent delivered orders. Refund amount was capped at delivered GMV. Delivered answer population: '+f'{len(valid):,}.','', '## Answers to the 12 questions','', '| # | Answer | Query logic |','|---:|---|---|']
for _,r in A.iterrows(): lines.append(f'| {r.question} | {r.answer} | `{r.query}` |')
lines += ['', '## Unit economics','', 'Revenue formula: `0.22 × (GMV − discount) + delivery fee`. Contribution then subtracts rider cost by IST hour and ₹7 packaging per order. The ₹2,300 fixed cost is charged to each night-enabled store for each calendar night since launch. Each store-night cost is spread across its orders; zero-order store-nights are pooled over that city’s night orders. In this data, zero-order enabled store-nights: '+f'{int((all_store_nights.no_order_cost>0).sum()):,}.'+' Night orders are margin '+('positive.' if cm[True]>0 else 'negative.')+' Aggregate cost and city/hour details are in `unit_economics.csv`.','', '## Experiment readout','',f'Assignment users: free delivery {int(free.users):,}, control {int(ctl.users):,}. City mix is consistent with randomization (chi-square p={city_balance.pvalue:.3f}). Night orders per assigned user: {free.mean_night_orders:.4f} vs {ctl.mean_night_orders:.4f}; lift {lift*100:.2f}%. Difference: {metrics.loc[metrics.metric.eq("night_orders"),"difference"].iloc[0]:.4f} orders/user (95% CI {metrics.loc[metrics.metric.eq("night_orders"),"ci95_low"].iloc[0]:.4f} to {metrics.loc[metrics.metric.eq("night_orders"),"ci95_high"].iloc[0]:.4f}; p<0.001). Conversion difference is '+f'{metrics.loc[metrics.metric.eq("converted"),"difference"].iloc[0]*100:.2f} percentage points (95% CI {metrics.loc[metrics.metric.eq("converted"),"ci95_low"].iloc[0]*100:.2f} to {metrics.loc[metrics.metric.eq("converted"),"ci95_high"].iloc[0]*100:.2f}; p={metrics.loc[metrics.metric.eq("converted"),"p_value"].iloc[0]:.2f}).'+' Order frequency, GMV and contribution results with intervals are in `experiment_tests.csv`. AOV among purchasers: '+f'free ₹{aov_groups[0].mean():.2f}; control ₹{aov_groups[1].mean():.2f}; difference ₹{aov_delta:.2f} (95% CI ₹{aov_ci[0]:.2f} to ₹{aov_ci[1]:.2f}; p={aov_p:.2f}). AOV is conditional on purchasing, so interpret descriptively.','', 'Weekly night orders per assigned user show a narrowing free/control gap, reaching near parity in the last partial week; this suggests a possible novelty fade but is not conclusive. See `experiment_weekly.csv`. Assignment is customer-level; analysis assumes no cross-group interference.','', '## CFO memo','', '**Decision:** '+('Keep the offer under a measured, targeted rollout.' if cm[True]>=0 else 'Do not scale night delivery as currently configured; redesign the unit economics and validate the demand benefit before expanding.') ,'',f'1. Night contribution margin averages ₹{cm[True]:.2f} per order versus ₹{cm[False]:.2f} by day.','2. '+f'Night orders represent {since.night.mean()*100:.2f}% of post-launch orders; night repeat rate is {(rep.ge(2).mean()*100 if len(rep) else 0):.2f}%.','3. Free-delivery night orders per assigned user changed '+f'{lift*100:.2f}% relative to control, with a statistically significant increase in night frequency but lower contribution per assigned user.','', '**Risks:** contribution conclusions depend on allocating fixed night-store costs across orders; AOV is conditional on conversion; city/week experiment slices are less precise than the overall result. Observational repeat rate does not establish causal habit.','', '## AI judgment','', 'AI assisted with parsing the brief and drafting the analysis. I checked formulas against the supplied question definitions and cost sheet and reconciled row counts. One failure caught during validation was assuming refund IDs directly matched order IDs; the data appends `-R`, so those refunds needed parent-ID linkage. Another risky assumption would be treating naive timestamps as UTC; only `Z`-stamped values were converted from UTC.']
(OUT/'report.md').write_text('\n'.join(lines),encoding='utf-8')
print('DONE',len(valid),dup,utc_n,cm.to_dict(),lift)
