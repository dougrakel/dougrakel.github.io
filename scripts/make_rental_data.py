"""Generate the made-up listings for the Eastside Rental Map demo.

Usage: python3 make_rental_data.py <output listings.js>
"""
import json, random, sys
random.seed(20261221)
OUT = sys.argv[1]
CITIES = [  # (name, zip, lat, lng, jitter_lat, jitter_lng, weight) inland centers, kept off the lakes
 ("Bellevue","98004",47.606,-122.170,0.012,0.012,4),("Bellevue","98007",47.612,-122.135,0.012,0.012,4),("Bellevue","98006",47.565,-122.150,0.012,0.014,3),
 ("Kirkland","98033",47.680,-122.180,0.012,0.010,3),("Kirkland","98034",47.718,-122.185,0.012,0.012,4),
 ("Redmond","98052",47.680,-122.120,0.014,0.014,5),("Redmond","98053",47.672,-122.040,0.015,0.020,2),
 ("Bothell","98011",47.758,-122.205,0.010,0.012,3),("Bothell","98021",47.790,-122.210,0.012,0.014,2),
 ("Woodinville","98072",47.757,-122.150,0.012,0.014,3),("Sammamish","98074",47.618,-122.035,0.015,0.014,3),
 ("Sammamish","98075",47.585,-122.030,0.012,0.014,2),("Issaquah","98027",47.535,-122.040,0.012,0.014,3),
 ("Newcastle","98056",47.533,-122.165,0.008,0.010,2),("Kenmore","98028",47.766,-122.232,0.005,0.007,2),
]
PRE = ["Maple","Cedar","Alder","Hemlock","Fern","Willow","Aspen","Juniper","Larkspur","Huckleberry","Bramble","Foxglove","Trillium","Salal","Madrona","Sitka","Osprey","Heron","Kestrel","Quail","Lupine","Thimbleberry","Nettle","Birch","Spruce","Clover","Wren","Finch","Sparrow","Elderberry"]
SUF = ["Hollow","Crest","Ridge","Glen","Meadow","Brook","Knoll","Vale","Grove","Run","Bluff","Terrace","Hill","Point","Bend"]
TYP = ["Ln","Dr","Ct","Way","Pl","Loop","Rd","Ave"]
SITES = {"a":"Listing Site A","b":"Listing Site B","c":"Listing Site C","d":"Listing Site D","e":"Listing Site E","f":"Listing Site F"}
SOFT, HARD = 4500, 5000
used=set(); listings=[]
def name():
    while True:
        n=f"{random.choice(PRE)} {random.choice(SUF)} {random.choice(TYP)}"
        if n not in used: used.add(n); return n
weights=[c[6] for c in CITIES]
for i in range(104):
    c=random.choices(CITIES,weights)[0]
    beds=random.choices([3,4,5],[5,4,1])[0]; baths=random.choice([2,2,2.5,2.5,3,3.5]) if beds>3 else random.choice([2,2,2.5])
    sqft=int(random.gauss(1500+beds*350,250)//10*10)
    price=int(min(HARD, max(2400, random.gauss(2900+beds*350+(sqft-2400)*0.25,350)))//25*25)
    nsite=random.choices([1,2,3],[5,3,1])[0]
    sites=random.sample(list(SITES),nsite)
    active = random.random()>0.09
    src={}
    for j,s in enumerate(sites):
        p = price if j==0 else int(min(HARD,price+random.choice([-100,-50,0,0,50,75,100])))
        src[s]={"price":p,"active":active}
    low=min(v["price"] for v in src.values())
    day=random.randint(1,50)
    listings.append({
      "key":f"h{i:03d}","address":f"{random.randint(100,24999)} {name()}","city":c[0],"zip":c[1],
      "lat":round(c[2]+random.uniform(-c[4],c[4]),5),"lng":round(c[3]+random.uniform(-c[5],c[5]),5),
      "beds":beds,"baths":baths,"sqft":sqft,"price":low,"tier":"in" if low<=SOFT else "stretch",
      "garage":random.choices(["yes","mentioned","unverified"],[6,2,2])[0],"active":active,"sources":src,
      "first_seen":f"2026-{11 if day<=30 else 12}-{(day if day<=30 else day-30):02d}"})
data={"generated_at":"2026-12-20","soft_max":SOFT,"hard_max":HARD,"site_names":SITES,"listings":listings}
open(OUT,"w").write("window.RENTMAP = "+json.dumps(data)+";\n")
print(len(listings), sum(l["active"] for l in listings), sum(l["tier"]=="stretch" for l in listings), min(l["price"] for l in listings), max(l["price"] for l in listings))
