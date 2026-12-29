# Reglas de clasificacion y limpieza del catalogo. Lo usa actualiza.py
import re,json,html,unicodedata,collections
def slug(s):
    s=re.sub(r'^\w\w:','',s); s=unicodedata.normalize('NFKD',s).encode('ascii','ignore').decode().lower()
    return re.sub(r'[^a-z0-9]+','-',s.replace("'",'-')).strip('-')
LIDL=set("""lidl deluxe-lidl chef-select chef-select-to-go milbona vitasia vemondo sondey gelatelli nixe alesto crownfield italiamo kania snack-day bio-organic
eridanous baresa bellarom monissa olisone oli-sone dulano ocean-sea fin-carre bon-gelati 1001-delights culinea j-d-gross amanie lupilu chene-d-argent pilos zalama
trattoria-alfredo campo-largo kong-strong ideal-chef golden-sun la-panaderia-de-la-cestera la-cestera harvest-basket sabores-de-tradicion flamische-keksfabrik dutch-style vita-d-or
solevita freshona freeway perlenbacher oaklands el-tequito grafschafter tastino duc-de-coeur favorina linessa certossa combino mcennedy naturis dor d-or maribel sugarland
realvalle my-best-veggie valley-spire meadow-fresh newgate pikok lord-nelson fairglobe saladinettes mister-choc belbake next-level-meat alpen-fest alpenfest deluxe edulis confiserie-firenze simply cien""".split())
ALDI=set("""aldi el-mercado-de-aldi special-de-aldi gutbio gut-bio el-horno-de-aldi asia-green-garden la-cocina-de-aldi la-tabla-de-aldi moser-roth el-cultivador sun-snacks my-vay
golden-bridge goldenbridge wintertraum aldi-central-de-compras-s-l-u ofterdinger il-gusto-dell-italia casa-morando flor-de-navidad biscotto cucina oster-phantasie osterphantasie reichsgraf solrius mamma-mancini
mamma-mancini-de-aldi lyttos la-tabla south-green cowbelle specially-selected cucina-nobile kreta-food aldi-bio milsani choceur westminster sweet-valley knusperone barissimo flete la-villa lavilla frantastique trader-joe-s el-mercado
alles-liebe wonnemeyer karlsquell mein-veggie-tag""".split())
MERC=set("hacendado mercadona el-horno-de-mercadona hacendado-mercadona bosque-verde deliplus compy".split())
BON={'bonarea','bon-area','bona-area','bomarea'}
OWN={'Lidl':LIDL,'Aldi':ALDI,'Mercadona':MERC,'bonÀrea':BON}

STOP=set('de del la el los las con y en a al sin e i para o u por hacendado paquete pack bandeja caja bote brick botella tarro tarrina pieza lata garrafa bolsa malla extra unidad unidades 2 4 6 8 3 1 g kg l ml mini'.split())
def stem(x):
    x=re.sub(r'(ces)$','z',x) if len(x)>5 else x
    return re.sub(r'(es|s)$','',x) if len(x)>4 else x
def toks(s): return {stem(x) for x in slug(s).split('-') if x and x not in STOP}
CATS=[ # (pasillo, regex nombre, regex categorias OFF)
('Bebé',r'\b(bebe|bebes|papilla|potito|tarrito|leche-de-(inicio|continuacion|crecimiento))\b',r'baby-foods|baby-milks'),
('Higiene y hogar',r'\b(gel-de-(bano|ducha|manos)|champu|desodorante|dentifrico|pasta-de-dientes|jabon|detergente|lejia|suavizante|lavavajillas|crema-(de-manos|facial|hidratante|corporal|solar)|colonia|after-sun|serum|protector-solar|colutorio|enjuague-bucal|acondicionador|mascarilla|toallitas|papel-higienico|maquillaje|pintalabios|body-milk)\b',r'cosmetic|hygiene|shampoo|non-food|toothpaste|cleaning|detergent'),
('Mascotas',r'\b(perro|perros|gato|gatos)\b',r'pet-food|cat-food|dog-food'),
('Cerveza, vino y licores',r'\b(cerveza|cervesa|beer|vino|vi-(negre|blanc)|sidra|cava|vermut|vermouth|ron|ginebra|gin|vodka|whisky|whiskey|licor|sangria|tinto-de-verano|tinto|rioja|crianza|rosado|orujo|brandy|radler|crema-de-licor|clara-con)\b',r'en:(beers|wines|alcoholic-beverages|ciders|spirits|liqueurs|red-wines|white-wines)'),
('Café, té e infusiones',r'\b(cafe|cafes|te|infusion|infusiones|manzanilla|poleo|tila|rooibos|capsulas|cappuccino|capuchino|descafeinado|espresso|ristretto|lungo|cacao-soluble|cacao-en-polvo|matcha)\b',r'en:(coffees|teas|herbal-teas|coffee-|instant-coffee|cocoa-and-chocolate-powders)'),
('Helados y congelados',r'\b(helado|helados|sorbete|polo|polos|congelad[oa]s?|ultracongelad[oa]s?|cono|conos|granizado|gelat)\b',r'en:(ice-creams|frozen-desserts|frozen-foods|ice-pops|frozen-)'),
('Agua, refrescos y zumos',r'\b(agua|aigua|refresco|zumo|zumos|suc|nectar|cola|gaseosa|tonica|limonada|isotonic[oa]|energetic[oa]|bebida-energetica|smoothie|kombucha|gazpacho|salmorejo|te-frio|horchata|mosto|naranjada|citricos|citrics|soda|ginger-ale)\b',r'en:(waters|sodas|fruit-juices|juices|energy-drinks|soft-drinks|fruit-based-beverages|iced-teas|sweetened-beverages|carbonated-drinks|gazpacho|spring-waters|mineral-waters)'),
('Platos preparados',r'\b(pizza|pizzas|lasana|canelones|croqueta|croquetas|empanad(a|as|illa|illas)|tortilla-(de-patata|de-patatas|espanola|con-cebolla|francesa|fresca|calabacin)|paella|ensalada|ensaladilla|wrap|sandwich|bocadillo|sushi|makis?|crema-de-(verduras|calabaza|calabacin|puerro|zanahoria|espinacas|champinones|lentejas|marisco)|sopa|caldo|consome|fabada|callos|cocido-(madrileno|completo)|nuggets|flamenquin|san-jacobo|rollitos|gyozas?|falafel|hummus|guacamole|burrito|fajitas|kebab|macarrones-(a|con)|espaguetis?-(a|con)|risotto|pure-de-patatas?|empedrat|tortellini|ravioli|raviolis|noodles|curry-con|pad-thai|poke|listo-para|albondigas-(en|con)|pisto|fideua|arroz-(tres|con|a-la|negro|caldoso)|hamburguesa-veg|burger-veg|vegana|vegetarian[oa]|tofu|seitan|heura|tempeh)\b',r'en:(meals|pizzas|sandwiches|soups|prepared-salads|quiches|meat-alternatives|meat-analogues|dips|hummus|guacamoles|tofu|broths|omelettes)'),
('Pescado y marisco',r'\b(salmon|merluza|bacalao|gamba|gambas|langostino|langostinos|mejillon|mejillones|pulpo|calamar|calamares|sepia|dorada|lubina|trucha|surimi|gulas?|palitos-de-(cangrejo|mar)|boquerones|lenguado|rape|emperador|pez-espada|panga|perca|fletan|marisco|almejas?|huevas|ahumados|chipirones|rejos|potas?|tilapia|percebes|tonyina|muslitos-de-mar|escalopes-de-salmon|anillas)\b',r'en:(fishes|smoked-fishes|seafood|salmons|surimi|crustaceans|shrimps|mollusc|frozen-fish|fatty-fishes)'),
('Conservas',r'\b(atun|bonito|sardinas?|sardinillas|caballa|anchoas?|berberechos|navajas|zamburinas|melva|esparragos?|alcachofas?|aceitunas?|olivas|pepinillos|encurtidos?|banderillas|pimientos?-(del-)?piquillo|pimientos?-asados?|maiz-dulce|tomate-(triturado|natural|entero|troceado|pelado)|alcaparras|chucrut|remolacha|altramuces|en-escabeche|en-almibar|palmitos|en-conserva)\b',r'en:(canned|tunas|sardines|pickle|olives|anchov|mackerels|pickled)'),
('Quesos',r'\b(queso|quesos|formatge|semicurado|curado-de|stracciatella|harvarti|harvati|mozzarella|havarti|gouda|edam|emmental|parmesano|grana-padano|brie|camembert|cheddar|manchego|burrata|ricotta|requeson|feta|roquefort|gorgonzola|mascarpone|provolone|cabra|philadelphia|cottage|halloumi|mato|rallado|rulo)\b',r'en:(cheeses|cream-cheeses)|-cheeses'),
('Charcutería',r'\b(jamon|pernil|chorizo|salchichon|fuet|longaniza|llonganissa|lomo-(embuchado|iberico|curado|bellota)|cana-de-lomo|mortadela|sobrasada|butifarra|botifarra|bull|cecina|pate|foie|bacon|beicon|panceta|salami|pepperoni|fiambre|embutido|finisimo|finisimos|morcilla|bisbe|secallona|espetec|chistorra|lacon|codillo|york|pastrami|paleta|galantina|chicharron|chicharrones|cabecero|pechuga-de-pavo|pechuga-pavo|pavo-menos-sal|sticks|tacos-de|virutas|salchichas?|frankfurt)\b',r'en:(hams|sausages|prepared-meats|cured|white-hams|salami|bacon|pates|foie|chorizo|serrano|ham)|jambons'),
('Carne',r'\b(pollo|pavo|ternera|cerdo|cordero|conejo|vacuno|buey|vaca|anojo|lechal|pechugas?|muslos?|contramuslos?|jamoncitos|alitas|alas|solomillos?|filetes?|chuletas?|chuletones?|costillas?|costillar|entrecot|hamburguesas?|burgers?|burguer|burger-meat|albondigas|carne|picada|lomo|secreto|presa|pluma|cadera|babilla|redondo|escalopes?|churrasco|morro|higado|codorniz|pato|duroc|llomo|careta|galtes|papada|gallo|gallina|butifarrada|pollastre|escalones|codornices|pinchos?|brochetas?|carrillada|magro|libritos|cachopo|tapilla|falda|osobuco|aguja|contra|llom|vedella|pollastre)\b',r'en:(meats|poultr|chicken|beef|pork|turkeys|burgers|meatballs|hamburgers|fresh-meats)'),
('Yogures y postres',r'\b(yogur|yogures|yoghurt|yogurt|yougurt|iogurt|kefir|skyr|bifidus|natillas|flan|flanes|cuajada|arroz-con-leche|gelatinas?|mousse|crema-catalana|petit|postre|postres|panna-cotta|pudin|pudding|l-casei|tiramisu|quark|copa|profiteroles|tarta-de-queso|cheesecake)\b',r'en:(yogurts|dairy-desserts|desserts|fermented-milk|skyrs|kefir|puddings|flans)|yogurts'),
('Leche, huevos y mantequilla',r'\b(leche|llet|huevos?|ous|mantequilla|margarina|nata|batido|batidos|bebida-(de|vegetal)|avena-drink|clara-de-huevo|claras)\b',r'en:(milks|eggs|butters|creams|plant-based-milk|margarines|dairy-drinks|chicken-eggs|dairies|milk-substitutes|almond-based-drinks|oat-based-drinks|soy-based-drinks|animal-fats)'),
('Cereales, galletas y bollería',r'\b(cereales|muesli|granola|corn-flakes|avena|copos|galletas?|galletes|barritas?|magdalenas?|croissants?|cruasan|cruasanes|bizcochos?|bollos?|donuts?|berlinas?|palmeras?|napolitanas?|ensaimadas?|sobaos?|muffins?|brownies?|cookies?|gofres?|tortitas?-(americanas|de-(maiz|arroz))|pancakes?|roscon|tarta|pastel|hojaldre|churros|cake|panettone|caracolas?|canas?|coca|crepes?|rosquillas|rosquilletas|barquillos|mantecados?|polvorones?|cookie|plumcake|pastas-de-te)\b',r'en:(breakfast-cereals|biscuits|cakes|pastries|viennoiseries|mueslis|cereal-bars|sweet-snacks-biscuits|cookies|bars|muffins|croissants|waffles|rice-cakes|puffed|flakes)|biscuits|cakes'),
('Pan',r'\b(pan|pa|panes|panecillos?|barra|baguettes?|hogaza|chapata|ciabatta|tostadas?|tostas|biscotes|picos|regañas|reganas|regana|colines|bastones|molletes?|pita|tortillas-(de-(trigo|maiz)|integrales)|tortillas|wraps|bagels?|focaccia|brioche|pan-rallado|crackers?|crostini|pulguitas)\b',r'en:(breads|crackers|toasts|flatbreads|breadsticks|crispbreads|wheat-tortillas)|breads'),
('Aperitivos y frutos secos',r'\b(patatas-(fritas|chips|onduladas|sabor|lisas|artesanas)|patates|chips|nachos|doritos|palomitas|pipas|almendras?|nueces|nuez|anacardos?|pistachos?|avellanas?|cacahuetes?|macadamia|frutos-secos|cocktail|coctel|kikos|maiz-(frito|tostado)|cortezas|gusanitos|ganchitos|snacks?|pasas|datiles|orejones|ciruelas-pasas|arandanos-(rojos|deshidratados|secos)|semillas|chia|sesamo|lino|mix|triangulos|aros|pinones|castanas)\b',r'en:(snacks-salty|salty-snacks|crisps|nuts|dried-fruits|popcorn|chips|seeds|peanuts|appetizers|almonds|potato-crisps|corn-chips)|nuts'),
('Chocolate y dulces',r'\b(chocolates?|xocolata|bombones|trufas?|turron|turrones|torro|caramelos?|gominolas|chicles?|regaliz|golosinas?|nubes|chocolatinas?|crema-de-(cacao|avellanas|cacahuete)|mazapan|mazapanes|azucar|sacarina|edulcorante|stevia|eritritol|miel|mel|mermelada|confitura|melmelada|sirope|dulce-de-(leche|membrillo)|membrillo|cacao|conguitos|jalea|piruletas|chocolat|chocolate|nocilla|nutella)\b',r'en:(chocolates|candies|confectioneries|sweet-spreads|honeys|jams|sugars|sweeteners|chocolate|cocoa|turron|gummi|sweets|bonbons|syrups|chewing-gum)'),
('Pasta, arroz y legumbres',r'\b(pasta|macarron|macarrones|espaguetis?|spaghettis?|fideos?|tallarines|helices|penne|fusilli|farfalle|gnocchi|noquis|arroz|arros|quinoa|cuscus|couscous|bulgur|lentejas?|garbanzos?|alubias?|judias-(blancas|pintas)|fabes|soja-texturizada|llenties|cigrons|mongetes|harina|farina|maizena|levadura|galets|conchas|tiburon|rigatoni|linguine|tagliatelle|polenta|semola)\b',r'en:(pastas|rices|legumes|flours|beans|lentils|chickpeas|quinoa|spaghetti|noodles|doughs|cereal-grains)'),
('Salsas, aceites y especias',r'\b(salsa|salsas|mayonesa|mahonesa|maionesa|ketchup|mostaza|alioli|allioli|aceite|oli|vinagre|vinagreta|pesto|tomate-frito|sofrito|sal|pimienta|pimenton|oregano|especias|curry|canela|comino|curcuma|perejil|albahaca|ajo-(en-polvo|granulado|molido)|laurel|tomillo|romero|soja|bolonesa|carbonara|barbacoa|bbq|mojo|chimichurri|aderezo|crema-balsamica|bicarbonato|sazonador|tahini|bechamel|brava|sriracha|nuez-moscada|colorante|azafran|vainilla|tzatziki)\b',r'en:(sauces|condiments|vegetable-oils|olive-oils|vinegars|spices|salts|dressings|mayonnaises|fats|tomato-sauces|groceries|culinary)'),
('Fruta y verdura',r'\b(manzanas?|peras?|platanos?|bananas?|naranjas?|mandarinas?|limon|limones|lima|fresas?|fresones|frambuesas?|arandanos?|moras?|cerezas?|uvas?|kiwis?|pina|mango|papaya|melon|sandia|aguacates?|melocotones|melocoton|nectarinas?|ciruelas?|albaricoques?|granada|higos|coco|tomates?|lechuga|espinacas?|rucula|canonigos|brotes|acelgas?|col|coliflor|brocoli|brecol|judias?-verdes?|judias?|zanahorias?|cebollas?|cebolleta|ajos?|puerros?|calabacin|calabacines|calabaza|berenjenas?|pepinos?|pimientos?|patatas?|boniato|champinones|champinon|setas?|apio|guisantes|habas|habitas|verduras?|hortalizas|menestra|edamame|fruta|frutas|escarola|endibias?|kale|rabanos?|jengibre|mezclum|cilantro|maiz|poma|pomes)\b',r'en:(fruits|vegetables|fresh-|salads|leaf-vegetables|mushrooms|potatoes|tomatoes|bananas|apples|berries|lettuces|fruit)'),
]
CATS=[(a,re.compile(b.replace(r'\b(',r'(?:^|-)(').replace(r')\b',r')(?:-|$)')),re.compile(c)) for a,b,c in CATS]
def cat0(name,ct):
    n=slug(name)
    # frase inicial manda: busca la coincidencia mas temprana en el nombre
    best=None
    for i,(a,b,c) in enumerate(CATS):
        m=b.search(n)
        if m:
            p=m.start()
            if best is None or p<best[0]: best=(p,i,a)
    hits=[a for a,b,c in CATS if c.search(ct)]
    if best:
        if best[0]==0 or not hits or best[2] in hits: return best[2]
        return hits[0] if len(hits)==1 else best[2]
    return hits[0] if hits else 'Otros'
def num(x):
    try: v=float(x); return v if v==v and v>=0 else None
    except: return None
def nice(s):
    s=html.unescape(html.unescape(s)).replace('\\','').strip(' .,-*·"')
    s=re.sub(r'\s+',' ',s)
    L=[c for c in s if c.isalpha()]
    if L and (sum(c.isupper() for c in L)/len(L)>.55 or s.islower() or s.istitle()): s=s.lower()
    s=re.sub(r'\b(bbq|xxl|xl|igp|dop|uht|ipa)\b',lambda m:m[0].upper(),s)
    return s[:1].upper()+s[1:]

def cat(name,ct): # correcciones de pasillo
    n=slug(name)
    R=[('Mascotas',r'(^|-)(perros?|gatos?|pienso|cachorro|gatito|aves|arena-(para|gatos|aglomerante)|lecho-gatos)(-|$)'),
     ('Higiene y hogar',r'(^|-)(champu|gel-(ducha|bano|fijador)|desodorante|detergente|suavizante|lavavajillas|lejia|limpiador\w*|limpiacristales|limpiahogar|fregasuelos|friegasuelos|estropajos?|bayetas?|papel-(higienico|aluminio|cocina|horno|regalo)|servilletas?|bolsas?-(basura|congelacion|para)|ambientador|insecticida|colonia|eau|cepillos?|dentifrico|colutorio|enjuague|compresas?|tampones|protegeslips|salvaslips|panales|toallitas|maquinillas?|cuchillas|crema-(facial|manos|corporal|hidratante|solar|depilatoria|antiarrugas|dia|noche)|serum|mascarilla|acondicionador|jabon|locion|aceite-corporal|quitaesmalte|esmalte|coloracion|tinte|velas?|pilas?|bombillas?|mechero|encendedor|film|quitamanchas|limpia\w*|quitagrasas|antical|recambio|fregona|escoba|guantes|panuelos|pintalabios|maquillaje|corrector|sombra|mascara-pestanas|lapiz|espuma-(afeitar|cabello)|laca|cera|bandas-cera|tiritas|algodon|discos|bastoncillos|mantel|vasos|platos-(papel|carton)|capsulas-(valeriana|colageno|omega)|comprimidos|complemento|amoniaco|salfuman|aguarras|perfumador|desatascador|desengrasante|contorno-ojos|protector-(labial|solar)|leche-(corporal|solar)|body|hilo-dental|preservativos|lubricante|biberon|chupete|repelente|abrillantador|blanqueador|colgador|antipolillas|ceras?|betun|barreno|palillos|pajitas|filtros|pinzas|perfume|parfum|polvos|unas|cabello|facial|esponja|gasas|suero-fisiologico|agua-(micelar|oxigenada|destilada)|alcohol-(96|sanitario)|tonico|exfoliante|after-shave|afeitad\w*)(-|$)'),
     ('Bebé',r'(^|-)(tarrito|potito|papilla|leche-(inicio|continuacion|crecimiento)|pouch|smileat|nidina|hero-(solo|baby)|6-meses|bebe)(-|$)'),
     ('Cerveza, vino y licores',r'(^|-)(cerveza|vino|cava|vermut|vermouth|ron|ginebra|gin|whisky|vodka|licor|brandy|anis|orujo|sidra|sangria|tequila|champagne|champan|pacharan|aperol|ribera-del-duero|rioja|verdejo|rueda|albarino|lambrusco|prosecco|tinto-verano|coac|conac)(-|$)'),
     ('Agua, refrescos y zumos',r'^(agua-(mineral|con-gas|de-coco|coco|natural)|refresco|zumo|nectar|bebida-(isotonica|energetica|refrescante|pina|naranja|te|aloe)|gaseosa|tonica|smoothie|kombucha|gazpacho|salmorejo|mosto|horchata|granizado|limonada)'),
     ('Café, té e infusiones',r'^(cafe|te|infusion|capsulas?-cafe|bebida-de-cafe|cacao-(soluble|en-polvo|polvo)|manzanilla|tila|poleo|rooibos|manzanilla)(-|$)'),
     ('Leche, huevos y mantequilla',r'^(leche|bebida-(de-)?(avena|soja|almendras?|arroz|avellanas?|coco)|batido|huevos?|mantequilla|margarina|nata|clara)(-|$)'),
     ('Chocolate y dulces',r'^(chocolate|bombones|caramelos?|chicles?|golosinas?|turron|gominolas|miel|azucar|mermelada|confitura|crema-(de-)?(cacao|cacahuete|avellanas)|edulcorante|sirope)(-|$)'),
     ('Cereales, galletas y bollería',r'^(galletas?|cereales|muesli|barritas?|magdalenas?|croissants?|napolitanas?|tortitas|copos|bizcocho|tarta|muffins?|rosquillas|polvoron\w*|mantecados?|palmeritas?|donuts?|granola|donettes)(-|$)'),
     ('Aperitivos y frutos secos',r'^(patatas-fritas|snack|nachos|palomitas|pipas|cocktail|almendras?|nueces|nuez|cacahuetes?|pistachos?|anacardos?|avellanas?|cortezas|frutos-secos|mezcla-frutos)(-|$)'),
     ('Salsas, aceites y especias',r'^(salsa|aceite|vinagre|mayonesa|ketchup|mostaza|tomate-frito|sofrito|sal|pimenton|pimienta|oregano|especias?|sazonador|curry|canela|alioli|caldo|pastillas-caldo|crema-balsamica)(-|$)'),
     ('Helados y congelados',r'(ultracongelad|(^|-)helados?(-|$)|(^|-)congelad)'),
     ('Pan',r'^(\d+-)?(pan|panes|barra|baguettes?|hogaza|panecillos?|tostadas?|picos|colines|tortillas-(trigo|maiz|de-(trigo|maiz)|integral)|chapata|mollete)(-|$)'),
     ('Yogures y postres',r'^(yogur|bifidus|kefir|skyr|natillas|flan|gelatina|arroz-con-leche|mousse|postre|cuajada|l-casei|petit)(-|$)'),
     ('Quesos',r'^(queso|mozzarella|burrata|ricotta|requeson|mascarpone|mato)(-|$)'),
     ('Conservas',r'^(atun|bonito|mejillones-(en-)?escabeche|sardinas|sardinillas|berberechos|aceitunas|pepinillos|esparragos|maiz-dulce|anchoas|caballa|banderillas|encurtidos)(-|$)')]
    for a,r in R:
        if re.search(r,n): return a
    return cat0(name,ct)
FMT=set('paquete pack bandeja caja bote brick brics brik briks botella botellas botellin tarro tarrina tarrinas pieza lata latas garrafa garrafon bolsa malla tableta tubo frasco sobre sobres barqueta cubeta racion raciones unidad unidades u paq ud uds granel tramo dosificador spray saco estuche'.split())
NUMU=r'-(pack|paq)(-de)?-\d+(-u)?(-(brics|briks|brik|de-[\d-]+-(cl|ml|l|g|kg)))?|-\d+(-\d+)?-(u|ud|uds|g|kg|ml|cl|l)(-de-[\d-]+-(g|kg|ml|cl|l|m))?(?=-|$)|-\d+-lavados?|-\d+-raciones'
def base(s,tienda):
    s='-'+s; q=[m[0][1:].replace('-',' ') for m in re.finditer(NUMU,s)]; s=re.sub(NUMU,'',s)
    w=[x for x in s.split('-') if x]
    f=[x for x in w if x in FMT]; w=[x for x in w if x not in FMT]
    return '-'.join(w),' '.join(q)
AC=json.load(open(__file__.replace('reglas.py','acentos.json')))
def bonito(b): 
    t=' '.join(AC.get(w,w) for w in b.split('-'));t=re.sub(r'\b0 0\b','0,0',t);t=re.sub(r'\bs$','',t).strip();return t[:1].upper()+t[1:]
def J(a,b): return len(a&b)/len(a|b) if a and b else 0
CRI=[stem(x) for x in 'zero light integral desnatada semidesnatada entera lactosa gluten ecologico ecologica bio vegetal vegana picante dulce curado semicurado tierno viejo pollo pavo cerdo ternera vacuno salmon atun fresa limon naranja pina coco chocolate cacao vainilla cafe almendra avellana avena soja descafeinado negro blanco verde rojo'.split()]+['0']
def compat(a,b): return not any((c in a)!=(c in b) for c in CRI)

MAKE=r'sombra-ojos|pintalabios|barra-labios|maquillaje|esmalte|mascara-pestanas|corrector|colorete|perfilador|iluminador|lapiz-(ojos|labios|cejas)|eau-(de-)?(parfum|toilette)|brocha|unas'
BAZ=r'(^|-)(sarten|olla|cazuela|peluche|juguete|calcetin\w*|pijama|camiseta|pantalon\w*|zapat\w*|botas|chaqueta|jersey|sabanas?|edredon|manta|cojin|almohada|toallas?|lampara|led|usb|bluetooth|cargador|altavoz|auricular\w*|taladro|herramienta\w*|destornillador|macetas?|planta|plantas|orquidea|ramo|bulbos|semillas-de|muneca|puzzle|libro|cuaderno|boligrafo\w*|rotulador\w*|mochila|bolso|maleta|bici\w*|casco|linterna|cortina|alfombra|silla|mesa|estanteria|cama|colchon|ventilador|calefactor|batidora|tostadora|plancha|aspirador|robot|reloj|gafas|paraguas|braga\w*|boxer|sujetador|leggings|vestido|falda|gorro|bufanda|difusor|bomba-slime|juego|set|cafetera|termo|tupper|recipiente|cuchillo\w*|vajilla|copas-de|guirnalda|arbol|decoracion|disfraz|adorno|papel-de-regalo|cesta|caja-de-almacen\w*|organizador|perchas|tendedero|tabla-de-planchar|o-\d\d)(-|$)'
BAZ2=r'(^|-)(cumpleanos|navidad-desechable|disfraz|halloween|halloween-\w+|circuito|piscina|pistola|bol-plata|guirnalda\w*|mantel|velas?-numero|pizarra|instrumentos|mono-de|camisetas|vehiculos|bandana)(-|$)'
S=['Mercadona','Lidl','Aldi','bonÀrea','Básicos']
A=['Fruta y verdura','Carne','Charcutería','Pescado y marisco','Quesos','Leche, huevos y mantequilla','Yogures y postres','Pan','Cereales, galletas y bollería','Chocolate y dulces','Aperitivos y frutos secos','Pasta, arroz y legumbres','Conservas','Salsas, aceites y especias','Platos preparados','Helados y congelados','Agua, refrescos y zumos','Café, té e infusiones','Cerveza, vino y licores','Bebé','Higiene y hogar','Mascotas','Otros']
FIX=[(r'^(filetes?|lomos?|lomitos|medallones|rodajas|escalopines?|supremas?|migas|centros?|ventresca|colas?|preparado|brochetas?|carpaccio|tartar)-(de-)?(lubina|salmon|bacalao|merluza|dorada|abadejo|atun-rojo|emperador|tintorera|rosada|panga|lenguado|trucha|pescado|paella|calamar)|^(lubina|dorada|abadejo|merluza|salmon|bacalao|trucha|rape|langostinos?|gambas?|gambon\w*|calamar\w*|sepia|pulpo|mejillon(es)?|almejas?|chirlas|cigalas|buey-de-mar|nigiri|surimi|palitos-(de-)?(mar|surimi|cangrejo)|huevas|varitas-(de-)?merluza|percebes|navajas|boqueron\w*)(-|$)','Pescado y marisco'),
(r'^tortas-(de-)?aceite|^(ensaimada|coca|roscon|panettone|crepes|gofres|torrijas|barquillos?|neulas|bastones-de-caramelo|cookies|brownie|cupcake|berlina|donut|churros|porras)','Cereales, galletas y bollería'),
(r'^patatas-(bravas|gajo|gratinadas|asadas|rellenas)|^(salteado|trinxat|croquetas?|tortilla-(de-)?patatas?|lasana|canelones|pizza|calzone|ensaladilla|paella|fideua|sopa|crema-(de-)?(verduras?|calabaza|calabacin|zanahoria|puerros?|esparragos|champinones|setas|lentejas|marisco|verde)|pure|hummus|guacamole|menestra-cocinada|empanad\w*|san-jacobos?|nuggets|falafel|gyozas?|rollitos|sushi|espinacas-a-la-crema|albondigas-(en|con)|burger-(vegan|vegetarian)\w*)','Platos preparados'),
(r'(^|-)(gel|lote|brillo-labios|vaselina|mascara|mascarillas|polvo-compacto|recipiente\w*|tenedor(es)?|cucharas?|cuchillos?|toalla\w*|protectores?|basura|bandejas?-de|rectangular|redonda|rasqueta|absorbeolores|borrador|activador|oxigeno-activo|lavavillas|protegeslip|anticongelante|rafia|spray-solar|palmillas|papel-vegetal|pasta-dentifrica|dentrifrico|dentifrico|panal(es)?|compresas?|tampon\w*|insecticida|mosquitos|balsamo-labial|tena|bolsas|discos-wc|wc|lavadoras?|percarbonato|quitaolores|platos?-|vasos?-|bol-|utensilio\w*|esponjas?|bayetas?|tiritas|condon\w*|preservativo\w*|cuchillas|rectangular-negra|recogedor|trapos?|cubo|pulverizador|plumero|escobilla|cerillas|carbon|pastillas-encendido|alargador|cinta-adhesiva|pegamento|vitaminas?|magnesio|colageno|melatonina|propolis|jalea-real|multivitaminico)(-|$)','Higiene y hogar'),
(r'^(pasas|ciruelas|datiles|orejones|higos-secos|pinones|semillas|chia|cortezas|torreznillos|tostaditas|snacks?|tiras-de-maiz|triangulos)(-|$)','Aperitivos y frutos secos'),
(r'^(preparado-(de-)?(gelatina|flan|postre)|barritas?|bandas-de-crema)','Cereales, galletas y bollería'),(r'^(impulsor|gasificante|levadura|harina|maicena)','Pasta, arroz y legumbres'),(r'^(kas|trina|fanta|coca-cola|pepsi|sprite|aquarius|nestea|red-bull|monster|schweppes|bitter)','Agua, refrescos y zumos')]
KW=[(re.compile(a),e) for a,e in[(r'gato','🐱'),(r'perro|cachorro','🐶'),(r'cepillo|dentifr|dentrif|colutorio|enjuague|dental','🪥'),(r'papel|servilleta|panuelo|rollo','🧻'),(r'estropajo|bayeta|esponja|fregona|guante','🧽'),(r'bolsas?-','🗑'),(r'escoba|recogedor|mopa|plumero','🧹'),(r'maquinilla|cuchilla|afeit|depila','🪒'),(r'vela','🕯'),(r'pilas?(-|$)','🔋'),(r'bombilla','💡'),(r'detergente|suavizante|ropa|quitamanchas|lavadora','🧺'),(r'lavavajillas|vajilla|plato|vaso|cubierto|bol(-|$)','🍽'),(r'cristales','🪟'),(r'lejia|limpia|fregasuelos|friegasuelos|amoniaco|antical|wc|desatasc|desengras','🪣'),(r'jabon','🧼'),(r'compresa|tampon|tirita|salvaslip|protegeslip|panal|tena|toallita','🩹'),
(r'pizza','🍕'),(r'hamburguesa|burger','🍔'),(r'huevos?(-|$)','🥚'),(r'gamba|langostin|gambon|cigala|cangrejo|surimi','🦐'),(r'calamar|sepia|poton|chipiron','🦑'),(r'pulpo','🐙'),(r'mejill|almeja|berberecho|ostra|vieira|navaja','🦪'),(r'pollo|pavo|pechuga|alitas|muslo','🍗'),(r'salchicha|frankfurt|chorizo|fuet|longaniza|salchichon|butifarra|secallona|morcilla|sobrasada','🌭'),(r'jamon|bacon|panceta|lonchas|paleta|cecina|mortadela|pate','🥓'),(r'galleta|cookie','🍪'),(r'croissant|napolitana|hojaldre|palmera|ensaimada','🥐'),(r'magdalena|muffin|cupcake','🧁'),(r'tarta|bizcocho|pastel|brazo|roscon','🍰'),(r'patatas|chips','🍟'),(r'palomitas','🍿'),(r'cacahuete|anacardo|pistacho','🥜'),(r'almendra|nuez|nueces|avellana|castana|pinones','🌰'),(r'aceituna|oliva','🫒'),(r'espagueti|spaghetti|macarron|pasta|penne|tallarin|lasana|ravioli|tortellini|canelon','🍝'),(r'fideo|noodle|sopa','🍜'),(r'arroz|quinoa|cuscus|risotto','🍚'),(r'garbanzo|lenteja|alubia|judion|fabada','🫘'),(r'ensalada','🥗'),(r'maiz','🌽'),(r'tomate','🍅'),(r'pimiento','🫑'),(r'guisante|judia','🫛'),(r'zanahoria','🥕'),(r'brocoli|coliflor','🥦'),(r'cebolla','🧅'),(r'(^|-)ajos?(-|$)','🧄'),(r'patata','🥔'),(r'champinon|seta','🍄‍🟫'),(r'fresa|frambuesa','🍓'),(r'limon|lima','🍋'),(r'naranja|mandarina','🍊'),(r'manzana','🍎'),(r'platano|banana','🍌'),(r'pina','🍍'),(r'mango','🥭'),(r'coco','🥥'),(r'melocoton','🍑'),(r'uva','🍇'),(r'cereza','🍒'),(r'sandia','🍉'),(r'arandano','🫐'),(r'aguacate','🥑'),(r'miel','🍯'),(r'caramelo|gominola|golosina|chicle|regaliz','🍬'),(r'chocolate|bombon|cacao','🍫'),(r'helado|sorbete','🍨'),(r'yogur|bifidus|skyr','🥣'),(r'flan|natilla|mousse|gelatina|postre','🍮'),(r'mantequilla|margarina','🧈'),(r'leche|batido|bebida-(de-)?(avena|soja|almendra|arroz)','🥛'),(r'zumo|nectar','🧃'),(r'agua','💧'),(r'vino|tinto|rosado|verdejo','🍷'),(r'cava|champ|sidra|prosecco','🍾'),(r'ron|gin|whisk|vodka|licor|brandy','🥃'),(r'(^|-)(te|infusion|manzanilla|tila)(-|$)','🍵'),(r'baguette|barra','🥖'),(r'sal(-|$)|pimienta|especia|canela|azucar','🧂'),(r'oregano|perejil|albahaca|laurel|tomillo','🌿')]]
EA=['🥬','🥩','🥓','🐟','🧀','🥛','🥣','🍞','🍪','🍫','🥜','🍝','🥫','🧂','🍲','🧊','🥤','☕','🍺','🍼','🧴','🐾','🛒']
PRI={'Higiene y hogar':20,'Mascotas':21,'Cerveza, vino y licores':18,'Café, té e infusiones':17,'Quesos':4,'Pescado y marisco':3,'Agua, refrescos y zumos':16}
def ilu(p):
    n=slug(p['nombre']);a=p['pasillo']
    if a in('Quesos','Salsas, aceites y especias','Café, té e infusiones','Charcutería','Carne','Conservas','Bebé') and not re.search('huevo|pollo|pavo|pechuga|salchich|chorizo|fuet|longaniza|hamburg|burger|te-|infusion|manzanilla|tila|aceituna|oregano|perejil|bacon|butif',n): return EA[A.index(a)]
    m=[(x.start(),e) for r,e in KW if(x:=r.search(n))]
    e=min(m,key=lambda t:t[0])[1] if m else EA[A.index(a)]
    if a in('Higiene y hogar','Mascotas') and e not in('🐱','🐶','🪥','🧻','🧽','🗑','🧹','🪒','🕯','🔋','💡','🧺','🍽','🪟','🪣','🧼','🩹'): e=EA[A.index(a)]
    if a=='Agua, refrescos y zumos' and e not in('🧃','💧','🥛'): e='🥤'
    if a=='Cerveza, vino y licores' and e not in('🍷','🍾','🥃'): e='🍺'
    return e

def pasillo(n,p):
    n=slug(n)
    if p not in('Mascotas','Helados y congelados','Conservas','Bebé'):
        for a,b in FIX:
            if re.search(a,n): p=b;break
    if 'conserva' in n or re.search(r'^(sardina|caballa|atun|mejillon\w*)\w*-(en|claro|con)-',n): p='Conservas'
    return p
