# Rebuilds foods.json from the USDA FoodData Central SR Legacy bulk CSV (public domain).
# 1. curl -LO https://fdc.nal.usda.gov/fdc-datasets/FoodData_Central_sr_legacy_food_csv_2018-04.zip && unzip it here
# 2. python3 build_foods.py   (writes ../foods.json)
import csv,json,re,collections,os
D='FoodData_Central_sr_legacy_food_csv_2018-04/'
cat={r['id']:r['description'] for r in csv.DictReader(open(D+'food_category.csv'))}
foods={r['fdc_id']:r for r in csv.DictReader(open(D+'food.csv'))}
nut=collections.defaultdict(dict)
for r in csv.DictReader(open(D+'food_nutrient.csv')):
    if r['nutrient_id'] in ('1008','1003','1004','1005'):
        try: nut[r['fdc_id']][r['nutrient_id']]=float(r['amount'])
        except: pass
port=collections.defaultdict(list)
for r in csv.DictReader(open(D+'food_portion.csv')):
    port[r['fdc_id']].append(r)
CAP={'Beef Products':320,'Lamb, Veal, and Game Products':80,'Pork Products':230,'Poultry Products':260,'Vegetables and Vegetable Products':560,'Fruits and Fruit Juices':330,'Baked Products':330,'Beverages':230,'Sweets':260,'Fast Foods':312,'Dairy and Egg Products':291,'Legumes and Legume Products':230,'Finfish and Shellfish Products':260,'Soups, Sauces, and Gravies':200,'Fats and Oils':130,'Breakfast Cereals':180,'Cereal Grains and Pasta':180,'Snacks':176,'Sausages and Luncheon Meats':140,'Nut and Seed Products':130,'Restaurant Foods':109,'Meals, Entrees, and Side Dishes':81,'Spices and Herbs':63}
COMMON='egg chicken beef pork turkey bacon sausage ham steak salmon tuna shrimp cod tilapia rice bread oats oatmeal pasta spaghetti noodles potato potatoes sweet tomato onion carrot broccoli spinach lettuce cucumber pepper corn peas beans lentils apple banana orange grapes strawberries blueberries avocado milk cheese yogurt butter cream pizza burger hamburger cheeseburger fries sandwich taco burrito peanut almonds walnuts cashews chocolate cookie cake donut muffin bagel cereal granola cracker chips popcorn pretzels honey sugar oil olive coffee tea juice soda cola beer wine water tofu hummus mayonnaise ketchup mustard salsa soup'.split()
BAD=re.compile(r'USDA Commodity|school lunch|Alaska|Navajo|Hopi|Apache|Shoshone|Pima|Northern Plains|Rocky Mountain|NFS|imitation|freeze-dried|dehydrated|Includes foods|whale|seal|moose|caribou|walrus|bear|beaver|squirrel|opossum|raccoon|rabbit|bison|elk|deer|antelope|buffalo|ostrich|emu|pheasant|quail|goose|duck|game meat|CAMPBELL|Gerber|baby',re.I)
PEN=re.compile(r'separable|trimmed to|\bselect\b|\bprime\b|\bchoice\b|all grades|unprepared|undrained|variety meats|by-products|lean and fat|\bsemi-?boneless\b|frozen, unprepared|solids and liquids|prepared with|reduced|low sodium|enriched|unenriched|commercially prepared|ready-to-heat|ready-to-serve|NLEA|without salt|with salt|large end|small end|0" fat|1/\d"|raw, all|bone-in|skin only|giblets|yield',re.I)
def clean(n):
    n=re.sub(r'\s+',' ',n).strip()
    n=re.sub(r"\s*\((Includes|includes|Includes)[^)]*\)","",n)
    n=n.replace('USDA commodity','').replace(' ,',',')
    return n
rows=[]
for fid,f in foods.items():
    c=cat.get(f['food_category_id'],'')
    if c in ('Baby Foods','American Indian/Alaska Native Foods'):continue
    n=nut.get(fid,{})
    if len(n)<4:continue
    name=clean(f['description'])
    if BAD.search(name):continue
    k,p,fa,ca=n['1008'],n['1003'],n['1004'],n['1005']
    if k>900 and c not in('Fats and Oils',):pass
    ps=[];seen=set()
    for r in sorted(port.get(fid,[]),key=lambda r:int(r['seq_num'] or 99)):
        m=(r['modifier'] or r['portion_description'] or '').strip()
        if not m or re.search(r'yield|refuse|cubic inch|NLEA|^oz$|^lb$|undetermined|\bfl oz$|Gerber|Heinz|Beech|Strained|junior',m,re.I) and not re.match(r'^fl oz',m):
            if not re.match(r'^fl oz',m):continue
        try:g=float(r['gram_weight']);a=float(r['amount'])
        except:continue
        if g<=0 or g>2000:continue
        m=re.sub(r'\s*\([^)]*\)','',m).strip() if len(m)>28 else m
        lab=re.sub(r'\s*\(1 serving\)','',(('%g '%a)+m).strip())
        if lab in seen or len(lab)>34:continue
        seen.add(lab);ps.append([lab,round(g,1)])
        if len(ps)>=6:break
    segs=name.split(',')
    first=segs[0].lower()
    score=len(segs)*2.2+len(name)/14+(1.2 if PEN.search(name) else 0)-(2 if ps else 0)
    ws=re.findall(r'[a-z]+',name.lower())
    fw=re.findall(r'[a-z]+',first)
    idx=None
    for w in fw[:2]:
        for cand in (w,w.rstrip('s'),w.rstrip('es')):
            if cand in COMMON:idx=COMMON.index(cand);break
        if idx is not None:break
    if idx is not None:score-=5+(len(COMMON)-idx)/len(COMMON)*4
    elif any(w in COMMON for w in ws[:6]):score-=1.5
    if re.search(r'\b[A-Z]{3,}\b',name):score+=2.5
    if c=='Fast Foods':score-=1
    rows.append((c,score,[name,round(k),round(p,1),round(fa,1),round(ca,1),ps]))
out=[]
by=collections.defaultdict(list)
for r in rows:by[r[0]].append(r)
for c,l in by.items():
    l.sort(key=lambda r:r[1]);out+=l[:CAP.get(c,100)]
out.sort(key=lambda r:r[1])
STAPLES=[r'^Egg, whole, raw, fresh',r'^Egg, whole, cooked, hard-boiled',r'^Egg, whole, cooked, scrambled',r'^Egg, whole, cooked, fried',r'^Egg, white, raw, fresh',r'^Chicken, broilers or fryers, breast, meat only, cooked, roasted',r'^Chicken, broiler or fryers, breast, skinless, boneless, meat only, cooked, grilled',r'^Chicken, broilers or fryers, thigh, meat only, cooked, roasted',r'^Chicken, broilers or fryers, drumstick, meat and skin, cooked, roasted',r'^Chicken, broilers or fryers, wing, meat and skin, cooked, roasted',r'^Beef, ground, 80% lean meat / 20% fat, patty, cooked, broiled',r'^Beef, ground, 90% lean meat / 10% fat, patty, cooked, broiled',r'^Beef, ground, 85% lean meat / 15% fat, patty, cooked, broiled',r'^Rice, white, long-grain, regular, enriched, cooked',r'^Rice, brown, long-grain, cooked',r'^Pasta, cooked, enriched, without added salt',r'^Bread, whole-wheat, commercially prepared$',r'^Bread, white, commercially prepared$',r'^Cereals, oats, regular and quick, unenriched, cooked with water',r'^Cereals, oats, regular and quick, not fortified, dry',r'^Milk, whole, 3.25%',r'^Milk, reduced fat, fluid, 2%',r'^Milk, lowfat, fluid, 1%',r'^Milk, nonfat, fluid, with added vitamin A',r'^Bananas, raw',r'^Apples, raw, with skin',r'^Oranges, raw, all commercial varieties',r'^Strawberries, raw',r'^Blueberries, raw',r'^Grapes, red or green',r'^Avocados, raw, all commercial varieties',r'^Potatoes, baked, flesh and skin',r'^Sweet potato, cooked, baked in skin, flesh, without salt',r'^Broccoli, cooked, boiled',r'^Spinach, raw',r'^Carrots, raw',r'^Tomatoes, red, ripe, raw, year round average',r'^Cheese, cheddar$',r'^Cheese, mozzarella, whole milk$',r'^Cheese, cottage, lowfat, 2%',r'^Yogurt, plain, whole milk',r'^Yogurt, Greek, plain, nonfat',r'^Butter, salted',r'^Oil, olive, salad or cooking',r'^Peanut butter, smooth style, with salt',r'^Nuts, almonds$',r'^Nuts, walnuts, english',r'^Fish, salmon, Atlantic, farmed, cooked, dry heat',r'^Fish, tuna, light, canned in water, without salt, drained solids',r'^Crustaceans, shrimp, mixed species, cooked',r'^Pork, cured, bacon, pre-sliced, cooked, pan-fried',r'^Pork, fresh, loin, center loin \(chops\), bone-in, separable lean and fat, cooked, broiled',r'^Pork, cured, ham, ',r'^Turkey, all classes, breast, meat and skin, cooked, roasted',r'^Sugars, granulated',r'^Honey$',r'^Beverages, coffee, brewed, prepared with tap water',r'^Beverages, carbonated, cola',r'^Orange juice, canned, unsweetened',r'^Alcoholic beverage, beer, regular, all',r'^Tofu, raw, firm',r'^Lentils, mature seeds, cooked, boiled, without salt',r'^Beans, black, mature seeds, cooked, boiled, without salt',r'^Beans, kidney, all types, mature seeds, cooked, boiled, without salt',r'^Hummus, commercial',r'^Ice creams, vanilla$',r'^Bagels, plain',r'^Pancakes, plain',r'^Popcorn, microwave, regular \(butter\) flavor',r'^Crackers, saltines',r"^Fast foods, hamburger; single, regular patty; plain",r"^McDONALD'S, french fries",r'^Pizza, cheese topping, regular crust, frozen, cooked',r'^Potatoes, french fried, all types, salt added in processing, frozen, home-prepared, oven heated',r'^Beef, loin, top loin steak, boneless, lip off, separable lean only, trimmed to 0" fat, all grades, cooked, grilled',r'^Fish, cod, Atlantic, cooked, dry heat',r'^Cucumber, with peel, raw',r'^Peppers, sweet, red, raw',r'^Onions, raw',r'^Lettuce, cos or romaine, raw',r'^Corn, sweet, yellow, cooked, boiled, drained, without salt',r'^Cheese, parmesan, grated',r'^Cheese, swiss',r'^Cheese, pasteurized process, American, without added vitamin D',r'^Cream, fluid, heavy whipping',r'^Salad dressing, mayonnaise, regular',r'^Catsup',r'^Tortillas, ready-to-bake or -fry, flour',r'^Chocolate, dark, 70-85% cacao solids',r'^Cookies, chocolate chip, commercially prepared, regular, lower fat|^Cookies, chocolate chip, commercially prepared, regular, higher fat, enriched',r'^Cereals ready-to-eat, granola, homemade',r'^Sausage, Italian, pork, mild, cooked, pan-fried',r'^Frankfurter, beef, heated|^Frankfurter, beef$',r'^Pears, raw',r'^Peaches, yellow, raw',r'^Watermelon, raw',r'^Pineapple, raw, all varieties',r'^Mangos, raw',r'^Cauliflower, cooked, boiled',r'^Mushrooms, white, raw',r'^Peas, green, cooked, boiled',r'^Beans, snap, green, cooked, boiled',r'^Seeds, chia',r'^Seeds, sunflower seed kernels, dried',r'^Nuts, cashew nuts, raw|^Nuts, cashew nuts, dry roasted',r'^Soy milk|^Beverages, almond milk, unsweetened',r'^Syrups, maple|^Syrups, table blends, pancake']
rowsall=[]
for f in foods.values():pass
allf={r[2][0]:r for r in rows}
front=[];seenn=set()
for pat in STAPLES:
    m=[r for r in allf.values() if re.search(pat,r[2][0])]
    if not m:print('NO STAPLE',pat);continue
    m.sort(key=lambda r:r[1]);r=m[0]
    if r[2][0] not in seenn:front.append(r);seenn.add(r[2][0])
out=front+[r for r in out if r[2][0] not in seenn]
data={'v':1,'src':'USDA FoodData Central, SR Legacy (April 2018), public domain (CC0). Per 100 g: [name,kcal,protein g,fat g,carbs g,[[portion label,grams]...]]','f':[r[2] for r in out]}
json.dump(data,open('../foods.json','w'),separators=(',',':'),ensure_ascii=False)
print(len(out),os.path.getsize('../foods.json'))
for r in out[:25]:print(r[2][0],r[2][1],r[2][5][:2])
import gzip;print('gz',len(gzip.compress(open('../foods.json','rb').read())))
