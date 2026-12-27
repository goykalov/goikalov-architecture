"""Baroque Atelier case study. All measurements and guides come from the six saved recipes."""
from html import escape
import json
import math

ATELIER = dict(id="baroque-atelier", name="Baroque Atelier", type="Generative interiors", year=2026,
               cover="atelier08", hero="atelier08", pair="atelier06",
               text="Ten views of three Baroque interiors. Explore the Python scripts and Grasshopper definitions that draw plaster relief across a wall, a cove and a vault.")
PROJECT = 'https://github.com/goykalov/baroque-atelier'
REV = '52e32fa40bda5b19a039698796aade52ea42f37e'
VIEW_CAPTIONS = {
    'atelier01': 'Window light falls across the interlaced arcade in white plaster.',
    'atelier02': 'A ribbed vault above a plaster salon in direct sunlight.',
    'atelier03': 'White acanthus leaves and a lattice of stems above the portal.',
    'atelier04': 'Overcast light across the woven vault and the paneled wall.',
    'atelier05': 'A vertical view of three ceiling fields in white plaster.',
    'atelier06': 'Sage panels behind the relief of the interlaced arcade.',
    'atelier07': 'Blue-grey plaster in the ribbed vault and the wall panels below.',
    'atelier08': 'A limestone-toned ceiling with carved acanthus leaves above the portal.',
    'atelier09': 'Muted clay behind the white relief on the walls of the woven hall.',
    'atelier10': 'Mineral green in the central ceiling field and the flanking ovals.',
}
HALLS = [('interlaced-arcade', 'Interlaced arcade'), ('ribbed-vault', 'Ribbed vault'), ('woven-vault', 'Woven vault')]
ROUTES = [('portal', 'Portal'), ('corners', 'Corners'), ('axis', 'Long axis')]
DEFINITIONS = [('Atelier-Sketch.gh','Sketch and atlas'), ('Atelier-Carved.gh','Carved hall'), ('Atelier.gh','Classic hall')]


def github(path, label):
    address = PROJECT + ('/' + path if path else '')
    return f'<a href="{address}" target="_blank" rel="noopener noreferrer">{escape(label)} <span aria-hidden="true">↗</span></a>'


def source(path, label):
    return github(f'blob/{REV}/{path}',label)


def line_item(file, name, category):
    return f'<a class="ba-download" download href="{file}"><span>{name}</span><small>{category} ↓</small></a>'


def route_plate(folder, key, title, stats):
    """Match the coordinate system of palace_sketch.SketchSurface, using metres."""
    recipe = json.loads((folder/'recipes'/f'{key}.recipe.json').read_text(encoding='utf-8'))
    length, width, height = recipe['export']['size_m']
    rad = min(height*.115, min(length,width)*.075)
    spring, cove = height-rad, math.pi*rad/2
    roof = length - 2*rad + cove
    paths=[]
    for i, guide in enumerate(recipe['sketch']['guides']):
        pts = [(width/2*u, v*(roof if v>=0 else spring)) for u,v in guide]
        d=sum(math.dist(a,b) for a,b in zip(pts,pts[1:]))
        assert round(d,3)==stats['guide_lengths_m'][i]
        xy=[(425+100*u,635-100*v) for u,v in pts]
        coords=' '.join(f'{x:.2f},{y:.2f}' for x,y in xy)
        dots=''.join(f'<circle cx="{x:.2f}" cy="{y:.2f}" r="5"/>' for x,y in xy)
        paths.append(f'<polyline points="{coords}"/>'+dots)
    y=635-cove*100
    # Zoom the left-hand stem around a guide point on the ceiling.
    centre_x=425+425*recipe['sketch']['guides'][0][4][0]
    centre_y=635-100*roof*recipe['sketch']['guides'][0][4][1]
    crop=f'{max(0,centre_x-126):.1f} {centre_y-118:.1f} 252 237.176'
    diagram=f'''<svg viewBox="0 0 850 800" data-detail="{crop}" class="ba-sheet" role="img" aria-label="{title}. Two acanthus stems on the unfolded surface, running up the wall, across the cove and onto the ceiling.">
    <g class="ba-grid">
      <path d="M0 {y:.2f}H850V635H0Z" fill="#242522"/>
      <path d="M0 {y:.2f}H850M0 635H850M425 8V792" fill="none" stroke="#65645e" stroke-dasharray="6 6" stroke-width="1.2"/>
      <path d="M33 53H133M33 47V59M133 47V59" fill="none" stroke="#c0bdb4" stroke-width="2"/>
      <g fill="#c0bdb4" font-size="21"><text x="83" y="39" text-anchor="middle">1 m</text>
      <text x="816" y="48" text-anchor="end">Ceiling</text><text x="816" y="593" text-anchor="end">Cove</text><text x="816" y="766" text-anchor="end">Wall</text></g>
    </g>
    <image href="{key}.webp" width="850" height="800"/>
    <g class="ba-trace" fill="none" stroke="#ff9d67" stroke-width="2.2">{''.join(paths)}</g>
    </svg>'''
    return f'''<div class="ba-route" data-route="{key}">
    <div class="ba-drawing">{diagram}</div>
    <div class="ba-readings">
      <h3>{dict(portal="From the portal", corners="From the corners", axis="Along the vault")[key]}</h3>
      <dl>
        <div><dt>Length of each guide</dt><dd>{stats['guide_lengths_m'][0]:.2f} m</dd></div>
        <div><dt>Relief elements on both guides</dt><dd>{stats['guide_pieces']:,}</dd></div>
        <div><dt>Ceiling relief triangles</dt><dd>{stats['triangles_by_zone']['Потолок']:,}</dd></div>
      </dl>
      <a class="line-link" href="recipes/{key}.recipe.json" download>Download {title.lower()} recipe ↓</a>
    </div></div>'''


def source_section(folder):
    hallfiles=[]
    for slug,title in HALLS:
        fn='recipes/'+slug+'.recipe.json'
        recipe=json.loads((folder/fn).read_text(encoding='utf-8'))
        assert recipe['export']['size_m']==[12,8.5,6.8]
        hallfiles.append(line_item(fn,title,'JSON'))
    graphs=[line_item('definitions/'+name, label,'GH') for name,label in DEFINITIONS]
    files=[
        ('atelier/palace_atlas.py','Compare compositions'),
        ('atelier/palace_sketch.py','Map curves across the cove'),
        ('atelier/palace_carving.py','Build relief profiles'),
        ('atelier/palace_branching.py','Branch stems recursively'),
        ('atelier/palace_room.py','Assemble the room mesh'),
        ('atelier/palace_free.py','Export an OBJ from a recipe'),
        ('tools/palace_render_blender.py','Render in Blender Cycles'),
        ('tools/compare_guides.py','Measure the three routes'),
        ('tools/compare_atlas.py','Compare selection methods'),
    ]
    script_links=''.join(f'<li><span>{label}</span>{source(path,path.split("/")[-1])}</li>' for path,label in files)
    return f'''<section id="files" class="ba-section">
    <div class="ba-split">
      <div><p class="ba-overline">04 &nbsp; / &nbsp; Source files</p><h2>Rebuild a hall</h2></div>
      <div><p>Start with the complete project so the definitions can find their Python modules and assets. In Rhino 9, open <strong>Atelier-Sketch.gh</strong> in Grasshopper and load a JSON recipe. On Windows, <strong>Start Atelier.cmd</strong> opens the standalone editor with Python 3.9+ and Tcl/Tk.</p>
      <div class="ba-links"><a href="{PROJECT}/archive/{REV}.zip">Full project ZIP ↓</a>{github('','GitHub')}{source('docs/README.ru.md','Инструкция')}</div></div>
    </div>
    <div class="ba-kit">
      <a class="ba-download" href="Baroque_Atelier_Toolkit.zip" download><span>Scripts, definitions and recipes</span><small>ZIP &nbsp; / &nbsp; 702 KB ↓</small></a>
      <p class="ba-small">The compact archive includes 35 Python files, three Grasshopper definitions and 33 JSON files. Use the full project above for the Windows launcher, artwork and sculpture mesh.</p>
    </div>
    <div class="ba-library">
       <div><h3>Grasshopper definitions</h3>{''.join(graphs)}</div>
       <div><h3>Hall recipes</h3>{''.join(hallfiles)}</div>
    </div>
    <div class="ba-code">
      <div><h3>Python scripts</h3><p>From the project directory, these two commands rebuild the arcade and render a study of the plaster in raking light. The second command uses Blender on the system path.</p>
      <pre tabindex="0" aria-label="Export the interlaced arcade and render a neutral material study"><code>python atelier/palace_free.py --recipe examples/carved/interlaced-arcade.recipe.json --out arcade.obj

blender -b -P tools/palace_render_blender.py -- arcade.obj arcade.png --clay --raking-light</code></pre>
      <p class="ba-small">The saved arcade mesh contains 10,683,871 triangles. Use draft detail for editing. The commands reproduce the geometry and Cycles stage. ImageGen finishing is a separate step.</p></div>
      <ul>{script_links}</ul>
    </div>
    <details class="ba-more"><summary>More tools, examples and tests</summary>
      <div class="ba-extra">
        <div><h3>Design tools</h3>{source('atelier/palace_launcher.pyw','Windows editor')}{source('atelier/palace_rhino.py','Rhino integration')}{source('tools/build_grasshopper.py','Grasshopper builder')}{source('atelier/palace_search.py','Local search and Qwen')}{github('tree/'+REV+'/atelier','All modules')}</div>
        <div><h3>Sketch library</h3>{source('examples/sketch/salon.recipe.json','Combined hall')}{source('examples/sketch/acanthus.motif.json','Acanthus family')}{source('examples/sketch/sprig.motif.json','Branch with attachments')}{github('tree/'+REV+'/examples/variation','Six atlas recipes')}{source('docs/SHOWCASE.md','Earlier halls and revisions')}</div>
        <div><h3>Checks and notes</h3>{source('docs/SKETCH.md','Sketch workflow')}{source('docs/VARIATION.md','Variation study')}{source('examples/variation/comparison.json','Atlas measurements')}{github('tree/'+REV+'/tests','Geometry tests')}{source('docs/ATTRIBUTION.md','Art and software credits')}</div>
      </div>
    </details>
    <p class="ba-small ba-source">Barocco Atelier &nbsp; / &nbsp; {github('tree/'+REV,'Source revision '+REV[:7])} &nbsp; · &nbsp; Design preview for Windows and Rhino 9. The export contains polygonal concept geometry.</p>
    </section>'''

def atelier_page(out, photo, expand):
    folder=out/'work'/ATELIER['id']
    stats=json.loads((folder/'recipes/guide-comparison.json').read_text(encoding='utf-8'))
    diagrams=''.join(route_plate(folder,k,label,stats[k]) for k,label in ROUTES)
    switches=''.join(f'<button type="button" data-choice="{key}" aria-pressed="{str(key=="portal").lower()}">{name}</button>' for key,name in ROUTES)

    def view(number, title, lead=False):
        key=f'atelier{number:02}'
        label=escape(VIEW_CAPTIONS[key])
        size='(max-width: 850px) 94vw, 55vw' if lead else '(max-width: 700px) 94vw, 46vw'
        cap='' if lead else f'<figcaption>{title}</figcaption>'
        return f'''<figure data-plate="{number}"><a class="enlarge" href="/images/{key}.jpg" data-title="{label}" aria-label="Enlarge image. {label}">{photo(key,size,first=number==8)}<span class="expand">{expand}</span></a>{cap}</figure>'''

    gallery=[
        (1,'Interlaced arcade','Window light','Muted sage'),
        (2,'Ribbed vault','Afternoon light','Blue-grey'),
        (4,'Woven vault','Overcast light','Muted clay'),
        (5,'Ceiling study','White plaster','Mineral green')
    ]
    rows=''.join(f'''<div class="ba-pair">
      {view(n,hall+' · '+white)}{view(n+5,hall+' · '+colour)}</div>'''
      for n,hall,white,colour in gallery)
    team=' &nbsp;·&nbsp; '.join(f'<a href="https://github.com/{handle}" target="_blank" rel="noopener noreferrer">{name}</a>' for handle,name in [('goykalov','Grigorii Goykalov'),('Vitality-ytilatiV','Vitality-ytilatiV'),('vadimzeibel','vadimzeibel')])
    return f'''<article class="ba">
    <div class="ba-intro">
      <div class="ba-title">
        <p class="meta">Generative interiors<span class="divider" aria-hidden="true"></span>2026</p>
        <h1>Baroque Atelier</h1>
        <p class="ba-lead">How can a line above a doorway grow into the relief of a vaulted ceiling?</p>
        <p>We built a tool in Python and Grasshopper to draw plasterwork across a room. A curve sets the path. Branches, leaves and mouldings follow it around the cove and onto the ceiling.</p>
        <nav class="ba-links" aria-label="Baroque Atelier sections"><a href="#views">Ten views ↓</a><a href="#process">Process ↓</a><a href="#guides">Try the guides ↓</a><a href="#files">Files ↓</a></nav>
        <p class="ba-team"><span>Project team</span>{team}</p>
      </div>
      <div class="ba-feature">
        {view(8,'Limestone',True)}{view(3,'White plaster',True)}
        <div class="ba-options" hidden>
          <span>Portal detail</span>
          <div class="ba-choices" role="group" aria-label="Portal finish">
            <button type="button" data-finish="8" aria-pressed="true">Limestone</button>
            <button type="button" data-finish="3" aria-pressed="false">White plaster</button>
          </div>
        </div>
      </div>
    </div>

    <section class="ba-section" id="views">
      <div class="ba-split">
        <div><p class="ba-overline">01 &nbsp; / &nbsp; Material studies</p><h2>Three halls, ten views</h2></div>
        <div><p>We generated three interiors locally within the same <strong>12 × 8.5 × 6.8 m</strong> room. In white plaster, the shadows reveal the depth of the carving. Sage, blue-grey, limestone and muted clay bring out the shapes of the recessed fields.</p>
          <p class="ba-small">All ten views start with the exported geometry rendered in Blender Cycles. ImageGen refined the light and materials. Switch finishes on the portal detail above, or open any view to browse the full set.</p>
        </div>
      </div>
      {rows}
    </section>

    <section class="ba-section" id="process">
      <div class="ba-split">
        <div><p class="ba-overline">02 &nbsp; / &nbsp; Process</p><h2>From room to relief</h2></div>
        <div><p>The room stays the same size throughout the study. Its character changes with the spacing of the supports, the section of the vault and the direction of the ornament.</p></div>
      </div>
      <div class="ba-steps">
        <div><h3>Set the room</h3><p>Enter three dimensions or reference a closed rectangular volume in Rhino. Local rules generate bays, supports and ceiling fields from a brief. An optional offline Qwen3 8B model can propose a composition or a family of motifs.</p></div>
        <div><h3>Compare the atlas</h3><p>Python checks the size, hierarchy and spacing of fields. The atlas keeps up to six distinct schemes. We can combine the walls of one with the vault of another, then reserve space for a painting, a light or a door with a closed curve.</p></div>
        <div><h3>Draw the ornament</h3><p>We unfold the wall, curved cove and ceiling onto one plane. A guide crosses both seams. A Python sweep gives each stem a raised profile. At a junction, the adjoining meshes share the same section so the relief runs continuously around the bend.</p></div>
        <div><h3>Shape the carving</h3><p>Grasshopper sliders control the reach, branching angle and depth of an acanthus sprig. A shell has flutes and an opening angle. At higher detail, grooves and a central vein give each leaf its own section. The motif can be saved and used again.</p></div>
        <div><h3>Revise one zone</h3><p>A request to clear the centre of the vault can change the ceiling alone. Matching objects in the adjoining zones keep their Rhino IDs. A test compares the vertices and faces of the portal and cove before and after the edit.</p></div>
        <div><h3>Save and render</h3><p>Each hall travels with a JSON recipe, an OBJ mesh and its MTL materials. Reopening the recipe restores the settings and seed. The Blender script frames the exported geometry for the overall view, the portal or a view straight up.</p></div>
      </div>
    </section>

    <section class="ba-section" id="guides">
      <div class="ba-split">
        <div><p class="ba-overline">03 &nbsp; / &nbsp; Python study</p><h2>Three ways across the cove</h2></div>
        <div><p>In a separate test, we kept the wall recesses, ribbed vault and acanthus family fixed. Moving just two guide curves changes where the leaves gather. The longer route carries the garlands further across the ceiling.</p>
        <p class="ba-small">Unfolded views of the actual relief meshes at sketch detail. The counts cover only the ornament grown along the two lines.</p></div>
      </div>
      <div class="ba-control" hidden>
        <div class="ba-choices" role="group" aria-label="Guide layout">{switches}</div>
        <div class="ba-choices" role="group" aria-label="Drawing layers and scale">
           <button type="button" data-toggle="guides" aria-pressed="true">Guide lines</button>
           <button type="button" data-toggle="detail" aria-pressed="false">Detail</button>
        </div>
      </div>
      <div class="ba-experiment">{diagrams}</div>
      <div class="ba-links ba-method">{source('tools/compare_guides.py','Measurement script')}<a href="recipes/guide-comparison.json" download>All measurements ↓</a>{source('atelier/palace_sketch.py','Sketch geometry')}</div>
    </section>
    {source_section(folder)}
    </article>'''
