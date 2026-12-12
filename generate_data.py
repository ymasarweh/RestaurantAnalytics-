"""Synthetic 14-day dataset for Kaizen & Coffee (San Mateo flagship). Prices come from the
public menu; unit costs, volumes, par, waste and labor are ILLUSTRATIVE ASSUMPTIONS.
Run: python generate_data.py   (seeded, always produces the same files)"""
import csv, math, random
from datetime import date, timedelta
from pathlib import Path
random.seed(7); OUT = Path(__file__).parent
SL, SE, CF, ES, MA, TE, TO = "Signature Lattes","Seasonal Signatures","Coffee","Espresso","Matcha / Hojicha","Tea","Toast"
# item, category, price, est. unit cost, avg Thursday units, waste fraction of leftover prep, min par
M = [("Tahitian Vanilla Bean Latte",SL,7,2.00,9,.12,0),("Black Sesame Latte",SL,7,2.10,11,.12,0),
("Miso Caramel Latte",SL,7,2.05,10,.12,0),("Okinawa Brown Sugar Latte",SL,7,2.05,12,.12,0),
("Mission Mocha",SE,7.5,2.35,8,.12,0),("Pumpkin Five Spice Latte",SE,7.5,2.20,9,.20,0),
("Shiso Mint Espresso Tonic (Iced)",SE,8,1.75,8,.12,0),("Shiso Mint Latte",SE,7.5,2.15,7,.12,0),
("Pour Over (blend)",CF,6,1.20,14,.10,0),("Cold Brew (blend)",CF,5,1.05,20,.20,0),
("Single-Origin Pour Over",CF,13,4.60,4,.15,5),("Slow-Drip Cold Brew",CF,8,2.60,5,.20,6),
("Cold Brew w/ Kaizen Cold Foam (Iced)",CF,6.5,1.55,12,.20,0),
("Espresso",ES,4.5,1.10,10,.10,0),("Single-Origin Espresso",ES,6.5,2.10,5,.15,6),("Cortado",ES,5,1.55,12,.10,0),
("Flat White",ES,5.5,1.80,18,.10,0),("Latte",ES,6,1.85,30,.10,0),("Mocha",ES,8,2.55,6,.12,0),
("Matcha Latte",MA,7,2.10,18,.20,0),("Strawberry Matcha (Iced)",MA,8,2.50,14,.20,0),("Hojicha Latte",MA,7.5,2.05,10,.15,0),
("Earl Grey Matcha",MA,8,2.40,8,.20,0),("Black Sesame Matcha",MA,8,2.55,6,.20,5),
("Earl Grey Supreme",TE,4,.55,5,.08,0),("Moonlight Jasmine",TE,5,.70,4,.08,4),
("Iron Goddess of Mercy",TE,5,.75,3,.08,4),("Scarlet",TE,6,.80,3,.08,4),
("PB & Banana Toast",TO,7,2.10,7,.35,0),("Avocado Toast",TO,15,5.20,12,.50,0),
("Open-Faced Egg Sando",TO,15,4.30,9,.40,0),("Smoked Salmon Toast",TO,16,6.10,6,.50,6),("Ube Toast",TO,12,3.60,8,.40,5)]
DEM={0:.85,1:.9,2:.95,3:1,4:1.05,5:1.3,6:1.2}   # true demand by weekday
PAR={0:1,1:1,2:1,3:1,4:1.1,5:1.1,6:1.1}          # what the team preps: flat weekday/weekend rule
BUF=1.2; START=date(2026,10,12); SPECIAL={date(2026,10,21):.85,date(2026,10,24):1.08}
ROLES={"Barista Lead":(8,8,24),"Barista":(12,18,21),"Toast/Kitchen":(6,8,21),"Support":(2,5,20)}
def w(name,head,rows):
    with open(OUT/name,"w",newline="") as f: c=csv.writer(f); c.writerow(head); c.writerows(rows)
w("menu_costs.csv",["item","category","price","unit_cost"],[(i,c,f"{p:.2f}",f"{k:.2f}") for i,c,p,k,*_ in M])
sales,labor=[],[]
for n in range(14):
    d=START+timedelta(n); dw=d.weekday(); noise=random.lognormvariate(0,.05)*SPECIAL.get(d,1)
    for i,c,p,k,b,wf,mp in M:
        mean=b*DEM[dw]*noise; dem=max(0,round(random.gauss(mean,math.sqrt(mean))))
        par=max(mp,math.ceil(b*PAR[dw]*BUF+.5*math.sqrt(b))); sold=min(dem,par)
        waste=round(max(par-sold,0)*wf)+(random.random()<.15)
        sales.append([d.isoformat(),d.strftime("%a"),i,c,par,sold,waste,"Y" if dem>par else "N"])
    for r,(wk,we,rate) in ROLES.items():
        h=(we if dw>=4 else wk)+(random.choice([0,0,0,1,-1]) if r!="Barista Lead" else 0)
        labor.append([d.isoformat(),d.strftime("%a"),r,h,f"{rate:.2f}"])
w("sales_daily.csv",["date","day_of_week","item","category","par_units","units_sold","units_wasted","stocked_out"],sales)
w("labor_daily.csv",["date","day_of_week","role","hours","hourly_rate"],labor)
# Bundle as JS so dashboard/index.html works by double-click (no server needed)
js=lambda f:(OUT/f).read_text().replace("`","")
(OUT.parent/"dashboard"/"data.js").write_text("window.DATA={menu:`%s`,sales:`%s`,labor:`%s`};"%(js("menu_costs.csv"),js("sales_daily.csv"),js("labor_daily.csv")))
print(len(M),"items |",len(sales),"sales rows |",len(labor),"labor rows")
