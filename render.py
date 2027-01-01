"""Generate the static portfolio and Russian profile. Run with python3 render.py."""
import json
import re
from pathlib import Path
from html import escape as esc
from west_quay import project_page
from baroque_atelier import atelier_page, ATELIER, VIEW_CAPTIONS

BASE = Path(__file__).parent
OUT = BASE/'dist'
ROOT = 'https://goykalov.github.io/goikalov-architecture'
NAME = 'Grigorii Goykalov'
EMAIL = 'grisha.goykalov@mail.ru'
CHANNEL = 'https://t.me/grisha_goy'
TELEGRAM = 'https://t.me/GoykalovGrigoriy'
INSTAGRAM = 'https://www.instagram.com/grishagoikalov/'
PINTEREST = 'https://ru.pinterest.com/GoykalovGrisha/'
LYCEUM = 'https://academart.com/ru/lyceum'
ACADEMY_STUDY = 'https://academart.com/ru/works/goykalov-g-2?from=/lyceum/art-lyceum-9-11-grades.-2026'
LINKS = {
    "drill": "https://archi.ru/russia/101312/kto-v-siti-kto-v-gory",
  "tatlin": "https://tatlin.ru/articles/ix_mezhdunarodnyj_konkurs_molodyx_dizajnerov_dizajn-perspektiva",
  "archi": "https://archi.ru/news/103095/v-moskve-nagradili-laureatov-konkursa-molodykh-dizainerov-dizain-perspektiva",
  "lamarty": "https://www.lamarty.ru/lamarty/news/news-1233.html",
  "lecture": "https://klauzura.timepad.ru/event/4286980/",
  "minakov": "https://igorminakov.ru/konkursy/devyatnadtsatyj-konkurs/raboty-pobediteli",
  "zod": "https://zodchestvo.com/festival/",
  "announcement": "https://t.me/klauzura_co/2881"
}
DIMS = json.loads((BASE/'dimensions.json').read_text(encoding='utf-8'))
items = [
 dict(id="nalichnik",name="Nalichnik",type="Generative façade design",year=2026,cover="modelcover",hero="modelcover",
   subtitle="Depth-conditioned ornament and additive fabrication",
   text="We trained a diffusion model on 1,000 images of traditional Russian window surrounds. We then turned the generated ornament into a modular screen for an outdoor air-conditioning unit.",
   note="With V. Pivaev · Tutor N. V. Blinova.", links=[("lecture","The Grasshopper Theory")],
   topic="From relief to prototype",
   body="We split the surround into a crown, two jambs and a sill. The proposed PETG assembly follows the existing window opening. A 1:10 print let us examine the fine tracery and the depth of the relief in raking light.",
   plates=[["carving","relief"],["nalichnik","facade"]]),
 dict(id="garnet",name="Garnet Bracelet",type="Residential interior",year=2026,cover="hearth",hero="hearth",pair="rug",
   subtitle="Section, joinery and daylight in a double-height room",
   text="A timber mezzanine brings the ceiling down over the kitchen and leaves the living room open to the full height of the glazing. A continuous run of built-in joinery connects the two spaces.",
   note="With Kirill Zakhlebaev · First prize, Lamarty category, Design Perspective 2026.",
   links=[("lamarty","Lamarty"),("tatlin","TATLIN"),("archi","Archi.ru")],
   topic="Material junctions",
   body="At the hearth, a low stone plinth meets a full-height timber panel. The relief on the adjacent wall catches light from the side. As the sun moves, the shadow of the mullions crosses the red rug and shifts the focus from the window to the fireplace.",
   plates=[["garnet","rug"],["interior-sketch","kitchen"]]),
 dict(id="hemiun",name="Northern Hemiun",type="Arctic installation",year=2026,cover="frost",hero="frost",pair="rime",
   subtitle="Anamorphic structure on permafrost",
   text="From one viewpoint, the tips of a radial array of posts trace a pyramid. A few steps sideways dissolve the outline. In winter, drifting snow fills the gaps between the posts.",
   note="Concept proposal · Permafrost landscape.", links=[],
   topic="Differential settlement",
   body="The proposal places the posts on helical piles. If the ground thaws unevenly, relative movement between the supports would distort the silhouette. The sharp outline depends on the ground beneath it as much as on the viewer’s position.",
   plates=[["rime"],["winter","snow"],["pavilion"]]),
 dict(id="chamya", name="Chamya", type="Floodplain dwelling", year=2026, cover="board",hero="floodplain",pair="floodplain",
   subtitle="Recursive branching in a glulam support system",
   text="A triangular dwelling sits above a floodplain on branching glulam supports. Three rounds of subdivision turn a single stem into 27 branches beneath a continuous band of weathering steel.",
   note="Third prize, Young Artist category · Igor Minakov Award, 2026.", links=[("minakov","Exhibition at the Repin Academy")],
   topic="Ternary branching",
   body="I used the same three-way division at the scale of the plan and the support. The rooms gather around a central void. Below, the branches fan out towards the floor plate, leaving the ground open to seasonal flooding.",
   plates=[["board"],["sketches","recursion"],["floor","elevation"],["chamya"]]),
 ATELIER,
 dict(id="koporye",name="Koporye Fortress",type="Heritage survey",year=2026,cover="survey",hero="fortress",pair="fortress",
   subtitle="Multi-scale photogrammetry and mesh reconstruction",
   text="I used around 3,000 photographs to reconstruct Koporye Fortress at two scales. A site model records the perimeter walls and gate towers. A denser model isolates the northern curtain wall.",
   note="Presented to the Committee for Urban Planning and Architecture, Saint Petersburg.",links=[],
   topic="The missing wall",
   body="I read the wall alignment in plan from the point cloud, then compared it with the surviving masonry at the tower. The proposed metal mesh traces the lost volume while keeping the irregular edge of the ruin visible through it.",
   plates=[["survey"],["plan","tower"],["wall"]])
]
captions = {
 'modelcover':'The 1:10 printed window surround held against a brick façade',
 'board':'Chamya competition board for the Igor Minakov Award, with the original Russian annotations',
 'frost':'Oblique aerial view through the radial array of snow-covered posts',
 'hearth':'The stone hearth, textured wall and stair in the double-height living room',
 'relief':'Three-dimensional relief model of the crown, jambs and sill',
 'map1':'First source height map in cluster A',
 'map2':'Second source height map in cluster A',
 'map3':'First source height map in cluster B',
 'map4':'Second source height map in cluster B',
 'mapb':'Reconstructed depth map for prototype B',
 'chamya':'Weathering steel and branching timber supports in a woodland clearing',
 'sketches':'Sketches exploring how a tree house meets the ground',
 'recursion':'Three-way branching repeated at each level',
 'elevation':'A study of the steel volume above the timber frame',
 'floor':'Triangular plan and branching geometry',
 'nalichnik':'Window surrounds on an apartment block in winter',
 'print':'The 3D-printed window frame at 1:10 scale',
 'carving':'Ornament at the corner of the window surround',
 'facade':'A repeating window module on an existing apartment block',
 'free':'ControlNet off', 'depth':'Prototype A · Depth map', 'guided':'Depth ControlNet · 0.85',
 'garnet':'The living room and mezzanine, with the kitchen beneath',
 'kitchen':'Kitchen island in the light from the end window',
 'rug':'Afternoon light across the woven rug',
 'interior-sketch':'Early perspective study of the double-height room',
 'winter':'The proposed pavilion in a snowstorm',
 'pavilion':'The posts silhouetted against the northern lights',
 'rime':'At dawn, windblown snow clings to one side of each post',
 'floodplain':'Spring water reaches the branching timber supports beneath the weathering steel house',
 'snow':'Post spacing and radial geometry in plan',
 'fortress':'Surviving masonry of Koporye Fortress',
 'survey':'Photogrammetric model of the gate towers and bridge',
 'plan':'The surveyed walls in plan',
 'tower':'A mesh outline marking the lost section of wall',
 'wall':'Aerial view of the proposed intervention at the tower',
 'study-sagrada':'Sagrada Família, architectural wash',
 'study-david':'Head of David after Michelangelo, graphite',
 'study-academy':'Interior of the Academy of Arts, Saint Petersburg',
 'study-1':'Saint Basil’s Cathedral, red ink',
 'study-2':'Constructing the head, work in progress',
 'study-3':'Vaulted interior, graphite study',
 'study-4':'Michelangelo’s David, plaster cast study',
 'study-5':'Figure group, copy study',
 'study-6':'Geometric solids in perspective',
 'study-7':'Architectural capriccio, copy study',
 'study-8':'Plaster cast in the studio',
 'study-9':'Watercolours and architectural sketches',
 'study-10':'Study of a bearded head in graphite',
 'study-11':'The drawing held up to the original interior'
}
bio = 'I study architecture at the Ioganson Art Lyceum in Saint Petersburg. I use ComfyUI and Rhino to study architecture at different scales, from the profile of a carved window frame to the width of a street.'
tools = 'Rhino · Grasshopper · Python · Blender · D5 Render · Unreal Engine · ComfyUI · ControlNet · FLUX.2'
captions.update(VIEW_CAPTIONS)
awardrows=[
 ('Dec 2026','Zodchestvo','Diploma of the Union of Architects of Russia, Moscow.',[('zod','Festival')]),
 ('Nov 2026','Design Perspective','First prize in the <a href="https://www.lamarty.ru/lamarty/news/news-1233.html" target="_blank" rel="noopener noreferrer">Lamarty category</a> for <a href="/work/garnet/">Garnet Bracelet</a>, with Kirill Zakhlebaev.',[('tatlin','TATLIN'),('archi','Archi.ru')]),
 ('Nov 2026','The Grasshopper Theory','Guest lecture at Klauzura on <a href="/work/nalichnik/#experiment">using Rhino geometry in ComfyUI</a>.',[('lecture','Event'),('announcement','Announcement')]),
 ('Apr 2026','Igor Minakov Award','Third prize in the Young Artist category for <a href="/work/chamya/">Chamya</a>.',[('minakov','Exhibition')]),
 ('2025','Skyscrapers','Winner in the Best Amateur Project category for Drill Tower.',[('drill','Archi.ru')]),
]

mark = '<svg aria-hidden="true" viewBox="0 0 48 48" fill="none" stroke="currentColor" stroke-width="2.9"><path d="M45 20.7A21.15 21.15 0 1 0 45.1 24.9H24"/></svg>'
grid = '<svg aria-hidden="true" width="14" height="14" viewBox="0 0 14 14" fill="currentColor"><path d="M0 0h5.65v5.65H0zM8.35 0H14v5.65H8.35zM0 8.35h5.65V14H0zM8.35 8.35H14V14H8.35z"/></svg>'
paper = '<svg aria-hidden="true" viewBox="0 0 18 21" width="16" height="19" fill="none" stroke="currentColor" stroke-width="1.25" stroke-linejoin="round"><path d="M2 1.5h8l6 6v12H2zM10 1.5v6h6M5 11h8M5 14.5h8"/></svg>'
plus='<svg aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.3"><path d="M2 10h16M10 2v16"/></svg>'
expand='<svg aria-hidden="true" viewBox="0 0 20 20" fill="none" stroke="currentColor" stroke-width="1.6"><path d="M2.5 8V2.5H8m4 0h5.5V8m0 4v5.5H12m-4 0H2.5V12"/></svg>'

JPEGS = set(VIEW_CAPTIONS) | {'study-sagrada', 'study-david', 'study-academy'}

def image_path(key):
    return f'/images/{key}.{"jpg" if key in JPEGS else "webp"}'

def photo(key, size='46vw', alt=None, first=False, klass='', thumb=False):
    width,height = DIMS[key]
    alt = captions[key] if alt is None else alt
    props = 'loading="eager" fetchpriority="high"' if first else 'loading="lazy" decoding="async"'
    if thumb:
        props='decoding="async" fetchpriority="low"'
        width,height=DIMS[key+'-160']
        key += '-160'
        variants=[]
    else:
        variants=[(w,n) for n,(w,h) in DIMS.items() if n.startswith(key+'-') and w>160]+[(width,key)]
    variants.sort()
    candidates = ', '.join(f'{image_path(n)} {w}w' for w,n in variants)
    responsive=f' srcset="{candidates}" sizes="{size}"' if len(variants)>1 else ''
    return f'<img class="{klass}" src="{image_path(key)}"{responsive} width="{width}" height="{height}" alt="{esc(alt)}" {props}>'

def link(key,txt):
    return f'<a href="{LINKS[key]}" target="_blank" rel="noopener noreferrer">{txt}</a>'

def refs(items):
    lead='<span class="press-label">Press</span>' if items and items[0][0] =='tatlin' else ''
    return '<div class="refs">'+lead+''.join(link(k,name) for k,name in items)+'</div>' if items else ''

captions['quay-harbour']='West Quay from the water, with a granite landing between the brick and limestone blocks.'
def header(path):
    home=path=='/'
    work_current=' aria-current="page"' if path=='/work/' else (' aria-current="location"' if path.startswith('/work/') else '')
    art_current=' aria-current="page"' if path=='/drawings/' else ''
    return f"""<a class="skip" href="#main">Skip to content</a>
<header class="top wrap">
<a href="/" class="signature" aria-label="Grigorii Goykalov, home">{mark}{'' if home else '<span>Grigorii Goykalov</span>'}</a>
<nav id="menu" aria-label="Main"><a href="/work/"{work_current}>{grid} Projects</a><a href="/drawings/"{art_current}>Artworks</a><a href="/#recognition">Recognition</a><a href="/#about">About</a><a href="/#contact">Contact</a></nav>
<a href="/portfolio.pdf" target="_blank" rel="noopener" class="pdf" aria-label="Open English portfolio PDF">{paper}<span>Portfolio </span>PDF</a>
<button id="menu-switch" type="button" aria-expanded="false" aria-controls="menu" hidden>Menu <span aria-hidden="true"></span></button>
</header>"""

def footer(home):
    return f"""<footer class="wrap" id="contact">
<div class="contacts"><h2>Contact</h2><a class="address" href="mailto:{EMAIL}">{EMAIL}</a>
<div class="social"><a href="{TELEGRAM}" target="_blank" rel="noopener noreferrer">Telegram</a><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer">Journal</a><a href="{INSTAGRAM}" target="_blank" rel="noopener noreferrer">Instagram</a></div></div>
<div class="fine"><span>© 2026 Grigorii Goykalov</span><a href="#top">Back to top</a></div></footer>"""

RU_LISTING = 'Гойкалов Григорий'
RU_NAME = 'Григорий Гойкалов'
GITHUB = 'https://github.com/goykalov'
PERSON_ID = ROOT+'/#grigorii-goykalov'
SITE_ID = ROOT+'/#website'
LANGUAGES = {'en':'/', 'ru':'/ru/', 'x-default':'/'}

def urban_link(ru=False):
    action = 'Смотреть' if ru else 'View study'
    language = ' hreflang="en"' if ru else ''
    film_label = 'Посмотреть ролик об Urban Morphology, 15 секунд' if ru else 'Play the Urban Morphology film, 15 seconds'
    lon, lat = json.loads((BASE/'studies/urban-morphology/geometry/harbour.json').read_text(encoding="utf-8"))['origin']
    point = f'https://www.openstreetmap.org/?mlat={lat}&amp;mlon={lon}#map=17/{lat}/{lon}'
    district = 'Ленэкспо · Санкт-Петербург' if ru else 'Lenexpo · Saint Petersburg'
    address = 'Большой проспект В.О., 103' if ru else '103 Bolshoy Prospekt, Vasilyevsky Island'
    map_label = 'Открыть участок на карте' if ru else 'Open site on map'
    return f'''<div class="urban-entry">
<a class="urban-link"{language} href="/work/urban-morphology/">
  <img src="/images/quay-harbour-760.webp" width="760" height="380" alt="">
  <span class="urban-caption"><span class="urban-name">Urban Morphology</span><span class="urban-tools">{"Гавань · 3D и ComfyUI" if ru else "West Quay · 3D + ComfyUI"}</span></span>
  <span class="urban-act">{action} <svg viewBox="0 0 24 24" aria-hidden="true" width="21" height="21" stroke="currentColor" stroke-width="1.5" fill="none"><path d="M3 12H21M12 3L21 12L12 21"/></svg></span>
</a>
<a class="urban-place" href="{point}" target="_blank" rel="noopener noreferrer" aria-label="{map_label}. {district}, {address}">
  <svg width="18" height="21" viewBox="0 0 20 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5"><path d="M18 9c0 6-8 13-8 13S2 15 2 9a8 8 0 1 1 16 0Z"/><circle cx="10" cy="9" r="2.8"/></svg>
  <span>{district} ↗<small>{address}</small></span>
</a>
<a class="urban-film"{language} href="/work/urban-morphology/#film" aria-label="{film_label}"><svg width="11" height="12" viewBox="0 0 11 12" fill="currentColor" aria-hidden="true"><path d="M1 0v12l10-6Z"/></svg>0:15</a></div>'''

def artworks_link(ru=False):
    title = 'Художественные работы' if ru else 'Artworks'
    media = 'Архитектурная отмывка, рисунок и акварель' if ru else 'Architectural washes, drawings and watercolours'
    action = 'Смотреть' if ru else 'View gallery'
    alt = 'Собор Василия Блаженного, красная тушь' if ru else captions['study-1']
    return f"""<a class="art-entry" id="artworks" href="/drawings/" hreflang="en">
<img src="/images/study-1-520.webp" alt="{alt}" width="520" height="693" loading="lazy" decoding="async">
<div><h2>{title}</h2><p>{media}</p></div>
<span>{action}<svg viewBox="0 0 24 24" aria-hidden="true" width="24" height="24" stroke="currentColor" stroke-width="1.5" fill="none"><path d="M3 12H21M12 3L21 12L12 21"/></svg></span>
</a>"""

def person(ru):
    name = RU_NAME if ru else NAME
    return {
        '@type':'Person', '@id':PERSON_ID, 'name':name,
        'givenName':'Григорий' if ru else 'Grigorii',
        'familyName':'Гойкалов' if ru else 'Goykalov',
        'alternateName':[NAME if ru else RU_NAME, RU_LISTING, 'Grigory Goykalov', 'Grigoriy Goykalov'],
        'url':ROOT+'/',
        'sameAs':[CHANNEL, INSTAGRAM, GITHUB],
        'knowsAbout':['Вычислительная архитектура' if ru else 'Computational architecture',
                      'Фотограмметрия' if ru else 'Photogrammetry',
                      'Rhino','Grasshopper','Python','ComfyUI','ControlNet']
    }

def metadata(path, title, description, cover, extra, lang):
    ru=lang=='ru'
    profile=path in ('/','/ru/')
    schema={
        '@context':'https://schema.org',
        '@type':'ProfilePage' if profile else 'WebPage' if extra else 'CollectionPage',
        '@id':ROOT+path+'#page', 'url':ROOT+path, 'name':title,
        'inLanguage':lang, 'description':description,
        'isPartOf':{'@type':'WebSite','@id':SITE_ID,'name':NAME, 'alternateName':RU_NAME, 'url':ROOT+'/'}
    }
    if profile:
        schema['mainEntity']=person(ru)
        schema['mainEntity']['sameAs'].append(PINTEREST)
        schema['mainEntity']['knowsAbout'].extend(['D5 Render','Unreal Engine'])
        schema['mainEntity']['award'] = (
            ['Небоскрёбы 2025 — Лучший любительский проект, Drill Tower',
             'Дизайн-перспектива 2026 — первое место в номинации Lamarty, Гранатовый браслет']
            if ru else
            ['Skyscrapers 2025 — Best Amateur Project, Drill Tower',
             'Design Perspective 2026 — First prize in the Lamarty category, Garnet Bracelet']
        )
    else:
        schema['author']=person(False)
    if extra:
        collaborators={'nalichnik':['V. Pivaev'], 'garnet':['Kirill Zakhlebaev'],
                       ATELIER['id']:['Vitality-ytilatiV','vadimzeibel']}
        credits=[{'@type':'Person','@id':PERSON_ID,'name':NAME}]
        credits.extend({'@type':'Person','name':n} for n in collaborators.get(extra['id'],[]))
        schema['mainEntity']={
            '@type':'CreativeWork','@id':ROOT+path+'#project','name':extra['name'],
            'url':ROOT+path, 'description':description, 'image':ROOT+'/images/'+cover,
            'author':credits, 'dateCreated':str(extra['year'])
        }
    return json.dumps(schema,ensure_ascii=False)

def ru_header():
    return f"""<a class="skip" href="#main">К содержанию</a>
<header class="top wrap">
<a href="/" class="signature" hreflang="en" aria-label="Grigorii Goykalov, English portfolio">{mark}</a>
<nav id="menu" aria-label="Навигация"><a href="#work">{grid} Проекты</a><a href="/drawings/" hreflang="en">Искусство</a><a href="#recognition">Награды</a><a href="#about">Обо мне</a><a href="#contact">Контакты</a></nav>
<a href="/" lang="en" hreflang="en" class="pdf">English</a>
<button id="menu-switch" type="button" aria-expanded="false" aria-controls="menu" hidden>Меню <span aria-hidden="true"></span></button>
</header>"""

def ru_footer():
    return f"""<footer class="wrap" id="contact">
<div class="contacts"><h2>Контакты</h2><a class="address" href="mailto:{EMAIL}">{EMAIL}</a>
<div class="social"><a href="{TELEGRAM}" target="_blank" rel="noopener noreferrer">Telegram</a><a href="{CHANNEL}" target="_blank" rel="noopener noreferrer">Канал</a><a href="{GITHUB}" target="_blank" rel="noopener noreferrer">GitHub</a></div></div>
<div class="fine"><span>© 2026 {RU_NAME}</span><a href="#top">Наверх</a></div></footer>"""

def portable_links(html, path):
    """Keep local links inside the site even when hosted at a subdirectory."""
    prefix = '../' * (path.count('/') - 1) or './'
    html = re.sub(r'(\b(?:src|href|poster)=")/(?!/)', lambda m: m[1]+prefix, html)
    def candidates(match):
        entries = [item.strip() for item in match[1].split(',')]
        return 'srcset="'+', '.join(prefix+x[1:] if x.startswith('/') else x for x in entries)+'"'
    return re.sub(r'srcset="([^"]*)"', candidates, html)

def make(path,title,description,content,cover='modelcover.webp', extra=None):
    target=OUT/path.strip('/')
    target.mkdir(parents=True,exist_ok=True)
    home=path=='/'
    ru=path=='/ru/'
    lang='ru' if ru else 'en'
    card_key=Path(cover).stem
    if card_key=='modelcover':
        card='nalichnik-brick.jpg'
        card_width,card_height=960,1080
    elif card_key=='quay-harbour':
        card='link-westquay.jpg'
        card_width,card_height=DIMS[card_key]
    elif card_key in VIEW_CAPTIONS:
        card=cover
        card_width,card_height=DIMS[card_key]
    else:
        card=f'link-{card_key}.jpg'
        card_width,card_height=(1536,1024) if card_key=='urban' else (1200,630)
    card_alt='Белый макет резного наличника в масштабе 1:10 на фоне кирпичной стены' if ru else captions[card_key]
    alternates=''
    if home or ru:
        alternates='\n'.join(f'<link rel="alternate" hreflang="{code}" href="{ROOT+address}">' for code,address in LANGUAGES.items())
        alternates+='\n<meta property="og:locale:alternate" content="'+('en_US' if ru else 'ru_RU')+'">'
    if ru:
        alternates+='\n<link rel="preload" href="/fonts/manrope-cyrillic.woff" as="font" type="font/woff" crossorigin>'
    urban_assets = '<link rel="stylesheet" href="/work/urban-morphology/urban.css?v=11">' if path=='/work/urban-morphology/' else ''
    if home or ru or path=='/work/':
        urban_assets='<link rel="stylesheet" href="/urban-link.css?v=3"><link rel="stylesheet" href="/project-grid.css">'
    if path == art(ATELIER):
        urban_assets = '<link rel="stylesheet" href="/work/baroque-atelier/atelier.css"><script defer src="/work/baroque-atelier/atelier.js"></script>'
    if home or ru or path == '/drawings/':
        urban_assets += '<link rel="stylesheet" href="/artworks.css">'
    cut_css = '<link rel="stylesheet" href="/section-cut.css?v=2">' if home else ''
    cut_js = '<script defer src="/section-cut.js?v=2"></script>' if home else ''
    schema=metadata(path,title,description,cover,extra,lang)
    document=f"""<!doctype html>
<html lang="{lang}" id="top">
<head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(title)}</title>
<meta name="description" content="{esc(description)}">
<meta name="theme-color" content="#101010">
<meta name="author" content="{RU_LISTING if ru else NAME}">
<meta name="robots" content="index,follow,max-image-preview:large">
<link rel="canonical" href="{ROOT+path}">
<link rel="sitemap" type="application/xml" href="{ROOT}/sitemap.xml">
{alternates}
<meta property="og:locale" content="{'ru_RU' if ru else 'en_US'}">
<meta property="og:type" content="website"><meta property="og:site_name" content="{RU_NAME if ru else NAME}">
<meta property="og:title" content="{esc(title)}"><meta property="og:description" content="{esc(description)}">
<meta property="og:url" content="{ROOT+path}"><meta property="og:image" content="{ROOT}/images/{card}">
<meta property="og:image:type" content="image/jpeg"><meta property="og:image:width" content="{card_width}"><meta property="og:image:height" content="{card_height}">
<meta property="og:image:alt" content="{esc(card_alt)}"><meta name="twitter:image" content="{ROOT}/images/{card}">
<meta name="twitter:image:alt" content="{esc(card_alt)}"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/favicon.svg">
<link rel="preload" href="/fonts/manrope-regular.woff" as="font" type="font/woff" crossorigin>
<link rel="stylesheet" href="/site.css?v=18">
{cut_css}{urban_assets}
<script type="application/ld+json">{schema}</script>
<script defer src="/site.js?v=17"></script>
{cut_js}
</head>
<body class="{'home' if home else 'russian' if ru else 'inside'}">{ru_header() if ru else header(path)}
<main id="main" class="wrap" tabindex="-1">
{content}
</main>{ru_footer() if ru else footer(home)}
</body></html>"""
    if path=='/work/urban-morphology/':
        document=document.replace('href="/portfolio.pdf"','href="/work/urban-morphology/West_Quay.pdf"').replace('<span>Portfolio </span>PDF','<span>Study </span>PDF').replace('Open English portfolio PDF','Open the West Quay study PDF')
    document=document.replace('href="/portfolio.pdf"', 'href="/portfolio.pdf?v=2"')
    (target/'index.html').write_text(portable_links(document, path), encoding='utf-8')


def art(p):
    return f'/work/{p["id"]}/'

def summary(p):
    return f'{p["type"]}<span class="divider" aria-hidden="true"></span>{p["year"]}'

def slide(p,i):
    a=photo(p['cover'],'(max-width: 700px) 92vw, 37vw' if p['id'] not in ('garnet','koporye',ATELIER['id']) else '(max-width: 700px) 92vw, 61vw',first=(i==0))
    target=art(p)
    if p['id']=='nalichnik':
        second="""<a class="film-slot" href="/media/printing.mp4" aria-label="Play video of the Nalichnik model being printed">
<video id="hero-video" width="1280" height="736" muted loop playsinline preload="none" disablepictureinpicture disableremoteplayback poster="/images/prototype-640.webp" aria-hidden="true"><source src="/media/printing.mp4" type="video/mp4"></video></a>"""
    else:
        pair_size='58vw' if p['id'] in ('chamya','hemiun') else '36vw'
        if p is ATELIER: pair_size='45vw'
        second=f'<a href="{target}" class="side-frame" aria-hidden="true" tabindex="-1">{photo(p["pair"],pair_size,alt="")}</a>'
    return f"""<div class="slide {p['id']}">
<div class="stage-media">
<a class="cover-frame" href="{target}" aria-label="View {p['name']}">{a}</a>
{second}</div>
<a class="caption" href="{target}"><div class="project-name">{p['name']}<span class="plus">{plus}</span></div><div class="meta">{summary(p)}</div></a>
</div>"""


def home():
    first = slide(items[0],0)
    others = ''.join(f'<template id="slide-{i}">{slide(p,i)}</template>' for i,p in enumerate(items[1:],1))
    select=''.join(f"""<a class="thumb {p['id']}" href="{art(p)}" aria-label="Show {p['name']}" data-title="{p['name']}" aria-current="{'true' if i==0 else 'false'}">{photo(p['cover'], alt='',thumb=True)}</a>""" for i,p in enumerate(items))
    events=''.join(f'<li><span class="date">{date}</span><div class="info"><h3>{name}</h3><p>{text}</p></div>{refs(links)}</li>' for date,name,text,links in awardrows)
    body=f"""<div class="masthead"><h1>{NAME}</h1>
<p class="field">Computational Architecture<br><span>Saint Petersburg, Russia</span></p></div>
{urban_link()}
<section class="stage" aria-label="Selected projects" aria-roledescription="carousel">
<div class="stage-view" aria-live="polite" aria-atomic="true">{first}</div>
{others}
<div class="reel" role="group" aria-label="Choose a project">{select}</div>
</section>
<section class="ledger" id="recognition">
<h2>Recognition</h2>
<ul>{events}</ul></section>
{artworks_link()}
<section class="profile" id="about">
<h2>About</h2>
<div class="bio"><p>{bio}</p>
<div class="profile-links"><a class="line-link" href="/work/urban-morphology/#files">ComfyUI workflows</a>
<a class="line-link" href="/work/baroque-atelier/#files">Python &amp; Grasshopper</a>
<a class="line-link" href="{PINTEREST}" target="_blank" rel="noopener noreferrer">Pinterest</a>
<a class="line-link" href="/ru/" hreflang="ru"><span lang="ru">Григорий Гойкалов</span> · Russian profile</a>
<a class="line-link" href="{GITHUB}" target="_blank" rel="noopener noreferrer">GitHub</a></div></div>
<div class="toolbox"><h3>Tools</h3><p>{tools}</p>
<h3>Training</h3><p>Revit for Architects, ITMO University, 2026.</p></div>
</section>"""
    make('/',NAME+' — Computational Architecture','Grigorii Goykalov studies computational architecture in Saint Petersburg. Explore controlled image generation, parametric models and architectural drawings.',body)

def tile_size(p, ru=False):
    if not ru and p['id']=='koporye':
        return '(max-width: 1050px) 94vw, 46vw'
    if not ru and p['id'] in ('hemiun','chamya',ATELIER['id']):
        return '(max-width: 700px) 94vw, 46vw'
    return '(max-width: 700px) 94vw, (max-width: 1050px) 46vw, 31vw'

def index():
    cards=''.join(f"""<a class="tile {p['id']}" href="{art(p)}"><div class="tile-image">{photo(p['cover'],tile_size(p),first=(i==0))}</div>
<div class="tile-label"><h2>{p['name']}</h2><span>{p['year']}</span></div><p>{p['type']}</p></a>""" for i,p in enumerate(items))
    cards='<a class="tile urban" href="/work/urban-morphology/"><div class="tile-image"><img src="/images/quay-passage.webp" srcset="/images/quay-passage-760.webp 760w, /images/quay-passage-1280.webp 1280w, /images/quay-passage.webp 2496w" sizes="(max-width: 700px) 94vw, 45vw" width="2496" height="1664" alt="The passage to the harbour between limestone and brick"></div><div class="tile-label"><h2>Urban Morphology</h2><span>2026</span></div><p>Vasilyevsky Island · Site model and ComfyUI</p></a>'+cards
    make('/work/','Selected projects — '+NAME,'Seven architecture, interior and computational design projects by Grigorii Goykalov.',f"""<div class="page-title"><h1>Selected projects</h1><a class="line-link" href="/drawings/">Artworks</a></div>
<div class="tiles">{cards}</div>""")

def figure(key,sc='46vw',eager=False,small='94vw'):
    label=captions[key]
    return f"""<figure class="image-{key}"><a href="{image_path(key)}" class="enlarge" data-title="{esc(label)}" aria-label="Enlarge image. {esc(label)}">{photo(key,'(max-width: 700px) '+small+', '+sc,first=eager)}
<span class="expand">{expand}</span></a>{"" if eager and not key.startswith('study-') else f"<figcaption>{label}</figcaption>"}</figure>"""

def movie(name, label,poster,w,h):
    return f"""<figure class="film"><video controls playsinline muted preload="none" poster="/images/{poster}.webp" width="{w}" height="{h}" aria-label="{label}"><source src="/media/{name}.mp4" type="video/mp4"><a href="/media/{name}.mp4">{label}</a></video><figcaption>{label}</figcaption></figure>"""

def experiment():
    def samples(a,b,c,letter):
        return f"""<div class="sources"><div>{photo(a,'110px')}{photo(b,'110px')}</div><div>{photo(c,'128px')}</div>
        <span>Source pair {letter}</span><span>Prototype {letter}</span></div>"""
    return f"""<section class="experiment" id="experiment"><div><h2>Depth conditioning in ComfyUI</h2>
<p>At Klauzura I showed how a depth map guides the shape of a window opening. With the prompt and seed fixed, I changed only the ControlNet strength. At 0.85 the opening reappeared, while the carving and glazing bars changed.</p></div>
<div class="plates triple">{figure("depth","28vw")}{figure("free","28vw")}{figure("guided","28vw")}</div>
<p class="settings">Stable Diffusion 1.5 · Seed 42 · 24 steps · CFG 5.5 · 512 × 512</p>
<details class="underlay" id="definition">
<summary>Inside the Grasshopper definition</summary>
<div class="definition">
<div><h3>Mesh sampling</h3><p>I aligned four OBJ meshes in Rhino. A Python component in Grasshopper cast a 128 × 128 grid of parallel rays against each mesh and recorded the first surface hit on a common height scale.</p></div>
<div><h3>Principal component analysis</h3><p>Two principal components explained 84.85% of the variation in these four maps. With k = 2, k-means separated the four samples into two pairs.</p></div>
<div><h3>Centroid reconstruction</h3><p>I projected each cluster centre back into image space and applied a source silhouette as a mask. I fed prototype A directly to Depth ControlNet as a PNG, without a depth estimator.</p></div>
</div><div class="pairing">{samples("map1","map2","depth","A")}{samples("map3","map4","mapb","B")}</div>
</details></section>"""

def branches():
    # Elevation of a ternary tree. Projected branch lengths are illustrative.
    lines=[]
    def segment(start,end,generation):
        x1,y1=start
        x2,y2=end
        lines.append(f'<path class="generation g{generation}" data-level="{generation}" stroke-width="{[4.2,2.7,1.8,1.25][generation]}" d="M{x1:.2f} {y1}L{x2:.2f} {y2}"/>')
        if generation<3:
            for d in (-1,0,1):
                segment(end,(x2+d*162/(3**generation),[135,74,28][generation]),generation+1)
    segment((270,255),(270,202),0)
    return f"""<figure class="branch-study" id="branching"><svg viewBox="0 0 540 286" role="img" aria-label="A glulam stem splitting into three branches at each level" fill="none" stroke="currentColor">
<path stroke="#555" stroke-dasharray="3 4" d="M12 28H528M12 74H528M12 135H528M12 202H528M12 255H528"/>
<g stroke-linecap="round">{''.join(lines)}</g></svg>
<figcaption><span>T(n + 1) = 3 · T(n)</span><span class="branch-count" aria-live="polite">27 tips</span></figcaption>
<div class="iteration" hidden><label for="level">Iterations</label><input id="level" type="range" min="0" max="3" step="1" value="3"><output for="level">3</output></div></figure>"""

def method(p):
    insight=branches() if p['id']=='chamya' else ''
    return f"""<section class="process-note {p['id']}-note"><h2>{p['topic']}</h2><p>{p['body']}</p>{insight}</section>"""

def detail(p,i):
    if p is ATELIER:
        content=atelier_page(OUT, photo, expand)
    else:
        content=standard_case(p)
    nex=items[(i+1)%len(items)]
    content+=f"""<nav class="next" aria-label="Project navigation"><a href="/work/">{grid} All projects</a>
<a class="next-link" href="{art(nex)}"><span>Next project</span>{nex['name']}</a></nav>"""
    cover_ext='.jpg' if p is ATELIER else '.webp'
    make(art(p),p['name']+' — '+p['type']+' — '+NAME,p['text'],content,p['cover']+cover_ext,p)

def standard_case(p):
    content=f"""<div class="case-head"><div class="case-copy">
<div class="meta">{summary(p)}</div>
<h1>{p['name']}</h1><p class="case-subtitle">{p['subtitle']}</p>
<p class="story">{p['text']}</p>
<p class="byline">{p['note']}</p>{refs(p['links'])}</div>
{figure(p['hero'],'54vw',True)}</div>"""
    if p['id']=='nalichnik':
        content+=experiment()+method(p)
        content+='<div class="fabrication" id="fabrication">'+figure('print','29vw')+movie("printing","Layer-by-layer fabrication of the 1:10 prototype","prototype-640",1280,736)+'</div>'
    else:
        content+=method(p)
    for pa in p['plates']:
        content+='<div class="plates '+('pair' if len(pa)>1 else 'single')+'">'+''.join(figure(k,'45vw' if len(pa)>1 else '81vw') for k in pa)+'</div>'
    return content


def drawings():
    studies = ['sagrada','david','academy',1,7,3,4,2,10,11,6,8,5,9]
    row=''.join(figure('study-'+str(n),'(max-width: 1050px) 45vw, 30vw',i==0,
                       small='92vw' if n in ('sagrada',9) else '44vw') for i,n in enumerate(studies))
    row+=movie("drawing-process","Drawing an architectural capriccio","drawing-420",720,1280)
    make('/drawings/','Artworks — '+NAME,'Architectural drawings, watercolours, studies of plaster casts and sketches from life by Grigorii Goykalov.',f"""<div class="page-title art-title"><h1>Artworks</h1><a class="line-link" href="/work/">All projects</a></div>
<div class="art-sources">
<p>The Academy of Arts Foundation features <a href="{ACADEMY_STUDY}" hreflang="ru" target="_blank" rel="noopener noreferrer">my work</a> in its <a href="{LYCEUM}" hreflang="ru" target="_blank" rel="noopener noreferrer">Ioganson Lyceum archive</a>.</p>
<a class="art-pinterest" href="{PINTEREST}" target="_blank" rel="noopener noreferrer">Pinterest <svg aria-hidden="true" viewBox="0 0 16 16" width="16" height="16" fill="none" stroke="currentColor" stroke-width="1.35"><path d="M2 14 14 2M3 2h11v11"/></svg></a>
</div>
<div class="drawings">{row}</div>""",'study-7.webp')

def russian_profile():
    names={
        'nalichnik':('Наличник','Генерация орнамента в ComfyUI и 3D-печать', 'Белый макет резного наличника на фоне кирпичной стены'),
        'chamya':('Чамья','Дом в пойме на ветвящихся опорах из клеёной древесины','Конкурсный планшет с планом дома и схемой ветвления опор'),
        'baroque-atelier':('Ателье барокко','Генерация интерьеров и рельефа в Python и Grasshopper','Рельеф с листьями аканта на стенах и своде в оттенках известняка'),
        'hemiun':('Северный Хемиун','Анаморфная инсталляция на вечной мерзлоте','Вид сверху на расходящиеся из центра ряды стоек в снегу'),
        'garnet':('Гранатовый браслет','Двусветная гостиная и антресоль. Совместно с Кириллом Захлебаевым','Свет из окна на каминной стене и ковре в гостиной'),
        'koporye':('Крепость Копорье','Фотограмметрия. Реконструкция северной стены по облаку точек','Трёхмерная модель моста и ворот Копорской крепости')
    }
    tiles=[]
    for i,p in enumerate(items):
        name,caption,alt=names[p['id']]
        size=tile_size(p, ru=True)
        image=photo(p['cover'],size,alt=alt,first=i==0)
        tiles.append(f"""<a class="tile {p['id']}" href="{art(p)}" hreflang="en">
<div class="tile-image">{image}</div><div class="tile-label"><h2>{name}</h2><span>{p['year']}</span></div><p>{caption}</p></a>""")
    events=[
        ('Дек 2026','Зодчество','Диплом Союза архитекторов России. Гостиный двор, Москва.',[('zod','Фестиваль')]),
        ('Ноя 2026','Дизайн-перспектива','Первое место в номинации Lamarty за интерьер «Гранатовый браслет» вместе с Кириллом Захлебаевым.',[('tatlin','TATLIN'),('archi','Archi.ru')]),
        ('Ноя 2026','The Grasshopper Theory','На лекции в «Клаузуре» я показал, как карта глубины из Rhino и ControlNet помогают сохранить форму оконного проёма при генерации в ComfyUI.',[('lecture','Программа')]),
        ('Апр 2026','Премия Игоря Минакова','Третье место в номинации «Юный художник» за проект «Чамья».',[('minakov','Выставка')]),
        ('2025','Небоскрёбы','Победа в номинации «Лучший любительский проект» за проект Drill Tower.',[('drill','Archi.ru')])
    ]
    rows=''.join(f'<li><span class="date">{date}</span><div class="info"><h3>{name}</h3><p>{text}</p></div><div class="refs">{"".join(link(k,txt) for k,txt in links)}</div></li>' for date,name,text,links in events)
    body=f"""<div class="masthead"><h1>{RU_NAME}</h1>
<p class="field">Вычислительная архитектура<br><span>Санкт-Петербург</span></p></div>
{urban_link(ru=True)}
<section class="tiles" id="work" aria-label="Избранные проекты. Подробные страницы на английском">{"".join(tiles)}</section>
<section class="ledger" id="recognition"><h2>Награды и выступления</h2><ul>{rows}</ul></section>
{artworks_link(ru=True)}
<section class="profile" id="about">
<h2>Обо мне</h2>
<div class="bio">
<p>Учусь на архитектурном отделении художественного лицея имени Б. В. Иогансона при Российской академии художеств. Фонд «Академия художеств» публикует <a class="art-ref" href="{ACADEMY_STUDY}" target="_blank" rel="noopener noreferrer">мои работы</a> в <a class="art-ref" href="{LYCEUM}" target="_blank" rel="noopener noreferrer">архиве лицея</a>.</p>
<p>Исследую, как перевести рисунок или обмер в алгоритм. Для проекта «Наличник» я написал скрипт на Python в Grasshopper. Он снимает карты высот с объёмных моделей резьбы. По этим картам я сравниваю орнаменты и задаю форму оконного проёма в ComfyUI.</p>
<div class="profile-links"><a class="line-link" href="/work/nalichnik/#experiment" hreflang="en">Эксперимент с ControlNet</a>
<a class="line-link" href="/work/baroque-atelier/#files" hreflang="en">Скрипты Python и Grasshopper</a></div></div>
<div class="toolbox"><h3 lang="en">{NAME}</h3>
<p lang="en">{tools}</p>
<p><a href="/" class="line-link" hreflang="en">Портфолио на английском</a><br>
<a href="{PINTEREST}" class="line-link" target="_blank" rel="noopener noreferrer">Pinterest</a><br>
<a class="line-link" href="/portfolio.pdf" target="_blank" rel="noopener">Портфолио PDF</a></p></div>
</section>"""
    make('/ru/',RU_LISTING+' — архитектурное портфолио, Санкт-Петербург',
         'Григорий Гойкалов — архитектурное портфолио. Вычислительная архитектура, рисунок и фотограмметрия. «Наличник», «Гранатовый браслет» и Urban Morphology.',body)


if __name__=='__main__':
    home()
    russian_profile()
    index()
    for i,p in enumerate(items): detail(p,i)
    drawings()
    make('/work/urban-morphology/','Urban Morphology — West Quay — '+NAME,
         'Explore West Quay on Vasilyevsky Island, Saint Petersburg. See five views, change the passage width in 3D and download the Rhino model and ComfyUI graphs.',
         project_page(BASE, photo, expand, DIMS),'quay-harbour.webp',
         {'id':'urban-morphology','name':'Urban Morphology','year':2026})
    (OUT/'favicon.svg').write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 56 56"><rect width="56" height="56" rx="8" fill="#101010"/><g transform="translate(4 4)" color="#fff">'+mark.replace('viewBox="0 0 48 48"','width="48" height="48" viewBox="0 0 48 48"')+'</g></svg>')
    paths=['/','/ru/','/work/','/work/urban-morphology/']+[art(p) for p in items]+['/drawings/']
    (OUT/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+'\n'.join(f'<url><loc>{ROOT+path}</loc><lastmod>{"2027-01-01" if path == "/work/urban-morphology/" else "2026-12-31" if path in ("/","/ru/","/work/","/work/chamya/","/work/hemiun/") else "2026-12-27" if path in (art(ATELIER),"/drawings/","/work/garnet/") else "2026-12-25" if path == "/work/nalichnik/" else "2026-12-24"}</lastmod></url>' for path in paths)+'\n</urlset>\n')
    (OUT/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: '+ROOT+'/sitemap.xml\n')
    (OUT/'.nojekyll').touch()
