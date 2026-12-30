"""Monthly rolling forecasts and paired annual treasury scenarios."""
from random import Random
from math import ceil
import csv

def quantile(xs):
    return sorted(xs)[ceil(.95*len(xs))-1]

def backtest(rows):
    for i in range(60,len(rows)):
        limit=quantile([x for _,x in rows[i-60:i]])
        day,actual=rows[i]
        yield day,limit,actual,int(actual>limit)

def annual(series):
    # Draw entire currency vectors together. Each monthly invoice basket resets.
    basket=[sum(values)/len(values) for values in zip(*[[x for _,x in r] for r in series.values()])]
    rng=Random(2026)
    return sorted(sum(rng.choices(basket,k=12))/12 for _ in range(10000))

def export(series,base):
    with (base/'backtest.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['currency','settlement','forecast95','realized','exceeded'])
        for c,r in series.items():
            writer.writerows((c,*row) for row in backtest(r))
    paths=annual(series)
    with (base/'scenarios.csv').open('w',newline='') as f:
        writer=csv.writer(f)
        writer.writerow(['cover_pct','premium_bps','mean_extra_EUR','VaR95_EUR','ES95_EUR','gap_10pct_drop_EUR'])
        for fee in (0,25,50,100):
            for pct in (0,25,50,75,100):
                h=pct/100
                def cost(x):
                    return 1200000*((1-h)*x+h*fee/10000)
                writer.writerow([pct,fee,*[round(cost(x),2) for x in
                    (sum(paths)/len(paths),quantile(paths),sum(paths[-500:])/500)],
                    round(max(0,cost(1/.9-1)-36000),2)])
