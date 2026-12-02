from pathlib import Path
from PIL import Image, ImageDraw, ImageFont
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from docx.enum.table import WD_TABLE_ALIGNMENT, WD_CELL_VERTICAL_ALIGNMENT
from docx.enum.section import WD_SECTION
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
import hashlib, json, re, zipfile

ROOT = Path(__file__).resolve().parents[2]
TMP = ROOT / '.tmp' / 'memoire'
ASSETS = TMP / 'memoire_assets'
ASSETS.mkdir(parents=True, exist_ok=True)
OUT = ROOT / 'Memoire_L3_ASR_Tafitasoa_Worthy.docx'
BLUE = '#17365D'; MID = '#2F75B5'; PALE = '#DCE6F1'; GOLD = '#D6B35A'; INK = '#243247'

def font(size, bold=False):
    candidates = [r'C:\Windows\Fonts\arialbd.ttf' if bold else r'C:\Windows\Fonts\arial.ttf', r'C:\Windows\Fonts\calibrib.ttf' if bold else r'C:\Windows\Fonts\calibri.ttf']
    for x in candidates:
        if Path(x).exists(): return ImageFont.truetype(x, size)
    return ImageFont.load_default()

def diagram(name, title, draw_fn, w=1500, h=860):
    im=Image.new('RGB',(w,h),'#DCE6F1'); d=ImageDraw.Draw(im)
    d.rectangle((0,0,w,66),fill=BLUE); d.text((28,16),title,font=font(26,True),fill='white')
    d.text((w-400,h-30),'UML 2.5 • ENI Gestion universitaire',font=font(14),fill='#405979')
    draw_fn(d,w,h)
    path=ASSETS/f'{name}.png'; im.save(path); return path

def roundbox(d, xy, title, lines=(), fill='#FFFFFF', outline=MID, radius=8, title_fill=BLUE):
    d.rounded_rectangle(xy,radius=radius,fill=fill,outline=outline,width=3)
    x1,y1,x2,y2=xy
    d.rectangle((x1+2,y1+2,x2-2,y1+42),fill=title_fill)
    d.text((x1+12,y1+10),title,font=font(18,True),fill='white')
    y=y1+55
    for line in lines:
        d.text((x1+14,y),line,font=font(15),fill=INK); y+=25

def arrow(d,a,b,label=None,color=BLUE):
    d.line((a,b),fill=color,width=3)
    import math
    ang=math.atan2(b[1]-a[1],b[0]-a[0]); ln=13
    p1=(b[0]-ln*math.cos(ang-.5),b[1]-ln*math.sin(ang-.5)); p2=(b[0]-ln*math.cos(ang+.5),b[1]-ln*math.sin(ang+.5))
    d.polygon((b,p1,p2),fill=color)
    if label: d.text(((a[0]+b[0])//2,(a[1]+b[1])//2-20),label,font=font(13,True),fill=color)

def draw_usecase(d,w,h):
    d.rounded_rectangle((300,110,1190,740),radius=16,fill='#EEF4FA',outline=BLUE,width=4)
    d.text((330,125),'Plateforme de gestion universitaire ENI',font=font(22,True),fill=BLUE)
    actors=[('Étudiant',(130,300)),('Enseignant',(130,550)),('Scolarité',(1320,260)),('Administrateur',(1320,520))]
    for label,(x,y) in actors:
        d.ellipse((x-24,y-56,x+24,y-8),fill='#F9E8B5',outline=BLUE,width=3); d.line((x,y-8,x,y+55),fill=BLUE,width=3); d.line((x-35,y+15,x+35,y+15),fill=BLUE,width=3); d.line((x,y+55,x-28,y+92),fill=BLUE,width=3); d.line((x,y+55,x+28,y+92),fill=BLUE,width=3); d.text((x-55,y+100),label,font=font(15,True),fill=INK)
    uc=[('Consulter emploi du temps',(490,250)),('Suivre demande document',(850,250)),('Consulter informations',(490,380)),('Gérer étudiants / inscriptions',(850,390)),('Gérer référentiels',(490,530)),('Traiter documents',(850,535)),('Gérer comptes et rôles',(650,665))]
    for label,(x,y) in uc:
        d.ellipse((x-150,y-33,x+150,y+33),fill='white',outline=MID,width=3); d.text((x-130,y-12),label,font=font(15,True),fill=BLUE)
    for p in [(130,350),(130,600)]:
        for q in [(490,250),(490,380)]: d.line((p,q),fill='#6983A0',width=2)
    for p in [(1320,310),(1320,570)]:
        for q in [(850,390),(850,535),(650,665)]: d.line((p,q),fill='#6983A0',width=2)

def draw_class(d,w,h):
    boxes=[((40,130,360,390),'Student',['id : UUID','matricule : unique','nom, prénom','email, téléphone','archived : bool']),((410,130,730,390),'Enrollment',['id : UUID','date_inscription','statut','année universitaire','student / filière / niveau']),((780,130,1100,390),'Filiere',['id : UUID','code, nom','département','responsable']),((1150,130,1460,390),'Departement',['id : UUID','code, nom','responsable']),((410,490,730,760),'Seance',['jour, début, fin','salle, type','année','filière / niveau','matière / enseignant']),((40,490,360,760),'Teacher',['id : UUID','nom, email','spécialité','matières','archived']),((780,490,1100,760),'Matiere',['code, libellé','crédits, coefficient','semestre','filière / niveau']),((1150,490,1460,760),'DocumentRequest',['type, motif','statut','demande_par','traite_par','horodatages'])]
    for xy,t,ls in boxes: roundbox(d,xy,t,ls)
    arrow(d,(360,235),(410,235),'1 — 0..*'); arrow(d,(730,235),(780,235),'* — 1'); arrow(d,(1100,235),(1150,235),'* — 1')
    arrow(d,(360,580),(410,580),'1 — 0..*'); arrow(d,(730,580),(780,580),'* — 1'); arrow(d,(890,390),(890,490),'1 — 0..*'); arrow(d,(1090,630),(1150,630),'étudiant')

def draw_deploy(d,w,h):
    roundbox(d,(60,170,340,380),'Utilisateur',['Navigateur desktop','tablette / mobile'],fill='#EDF6FF')
    roundbox(d,(420,170,710,380),'Cloudflare DNS',['eni-fianarantsoa.com','proxy DNS / TLS'],fill='#FFF5DC',outline='#B58A30',title_fill='#8B6D25')
    roundbox(d,(800,130,1160,470),'GKE Autopilot • namespace eni',['Ingress HTTPS + certificat','Service frontend','React / Nginx','Service backend','Django REST + API'],fill='#E8F4EE',outline='#39825B',title_fill='#28734D')
    roundbox(d,(1240,150,1460,350),'PostgreSQL',['StatefulSet','volume persistant'],fill='#EAF0FB')
    roundbox(d,(810,560,1140,760),'Secret Manager',['Clé OpenAI','CSI + identité de service'],fill='#F4EAF8',outline='#86509A',title_fill='#714084')
    roundbox(d,(420,560,710,760),'GitHub Actions',['push main','sécurité, build, déploiement'],fill='#F1F1F1',outline='#555',title_fill='#444')
    arrow(d,(340,270),(420,270),'HTTPS'); arrow(d,(710,270),(800,270),'TLS'); arrow(d,(1160,260),(1240,250),'SQL privé'); arrow(d,(980,470),(980,560),'secret monté'); arrow(d,(710,650),(800,420),'OIDC / kubectl')

def draw_sequence(d,w,h):
    parts=[('Étudiant',180),('React',480),('API Django',800),('PostgreSQL',1140)]
    for label,x in parts:
        d.rounded_rectangle((x-85,110,x+85,170),radius=8,fill=BLUE,outline='white',width=2); d.text((x-55,128),label,font=font(18,True),fill='white'); d.line((x,170,x,760),fill='#6E86A2',width=2)
    msgs=[(180,480,235,'Choisir une filière et un niveau'),(480,800,325,'POST /api/inscriptions/'),(800,1140,415,'Valider les références et droits'),(1140,800,505,'Créer Enrollment + audit'),(800,480,595,'Réponse JSON (statut)'),(480,180,685,'Afficher confirmation / erreur')]
    for a,b,y,label in msgs:
        arrow(d,(a,y),(b,y),label)

DIAGRAMS={
 'cas_utilisation': diagram('01_cas_utilisation','Diagramme de cas d’utilisation',draw_usecase),
 'classes': diagram('02_modele_domaine','Diagramme de classes — domaine universitaire',draw_class),
 'deploiement': diagram('03_deploiement','Diagramme de déploiement — cible GKE',draw_deploy),
 'sequence': diagram('04_sequence_inscription','Diagramme de séquence — inscription',draw_sequence),
}

def shade(cell, fill):
    tcPr=cell._tc.get_or_add_tcPr(); shd=OxmlElement('w:shd'); shd.set(qn('w:fill'),fill); tcPr.append(shd)

def set_repeat_table_header(row):
    trPr=row._tr.get_or_add_trPr(); el=OxmlElement('w:tblHeader'); el.set(qn('w:val'),'true'); trPr.append(el)

doc=Document()
sec=doc.sections[0]
sec.page_width=Inches(8.27); sec.page_height=Inches(11.69)
sec.top_margin=Inches(.98); sec.bottom_margin=Inches(.98); sec.left_margin=Inches(1.18); sec.right_margin=Inches(.98)
styles=doc.styles
normal=styles['Normal']; normal.font.name='Times New Roman'; normal.font.size=Pt(12); normal.font.color.rgb=RGBColor(36,50,71)
normal.paragraph_format.alignment=WD_ALIGN_PARAGRAPH.JUSTIFY; normal.paragraph_format.line_spacing=1.5; normal.paragraph_format.space_after=Pt(6)
for nm,size,col,align in [('Title',26,'17365D',WD_ALIGN_PARAGRAPH.CENTER),('Heading 1',16,'17365D',WD_ALIGN_PARAGRAPH.CENTER),('Heading 2',13,'17365D',WD_ALIGN_PARAGRAPH.LEFT),('Heading 3',12,'2F75B5',WD_ALIGN_PARAGRAPH.LEFT)]:
    s=styles[nm]; s.font.name='Times New Roman'; s.font.size=Pt(size); s.font.bold=True; s.font.color.rgb=RGBColor.from_string(col); s.paragraph_format.alignment=align; s.paragraph_format.keep_with_next=True
styles['Heading 1'].paragraph_format.space_before=Pt(18); styles['Heading 1'].paragraph_format.space_after=Pt(12)
styles['Heading 2'].paragraph_format.space_before=Pt(12); styles['Heading 2'].paragraph_format.space_after=Pt(6)

def p(text='',style=None,align=None,bold=False,italic=False):
    x=doc.add_paragraph(style=style)
    if text:
        r=x.add_run(text); r.bold=bold; r.italic=italic
    if align is not None: x.alignment=align
    return x
def heading(text,level=1): return doc.add_heading(text,level=level)
def page(): doc.add_page_break()
def bullet(text): doc.add_paragraph(text,style='List Bullet')
def numbered(text): doc.add_paragraph(text,style='List Number')
def table(headers,rows,widths=None):
    t=doc.add_table(rows=1,cols=len(headers)); t.alignment=WD_TABLE_ALIGNMENT.CENTER; t.style='Table Grid'
    for i,h in enumerate(headers):
        c=t.rows[0].cells[i]; c.text=h; shade(c,'17365D'); c.vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
        for r in c.paragraphs[0].runs: r.font.bold=True; r.font.color.rgb=RGBColor(255,255,255); r.font.size=Pt(10)
    set_repeat_table_header(t.rows[0])
    for row in rows:
        cells=t.add_row().cells
        for i,val in enumerate(row):
            cells[i].text=str(val); cells[i].vertical_alignment=WD_CELL_VERTICAL_ALIGNMENT.CENTER
            for para in cells[i].paragraphs:
                para.paragraph_format.space_after=Pt(2); para.paragraph_format.line_spacing=1.1
                for r in para.runs: r.font.size=Pt(9.5)
    p('')
    return t
def figure(path,caption,width=6.1):
    x=doc.add_paragraph(); x.alignment=WD_ALIGN_PARAGRAPH.CENTER; x.paragraph_format.keep_together=True
    x.add_run().add_picture(str(path),width=Inches(width))
    c=p(caption,align=WD_ALIGN_PARAGRAPH.CENTER); c.paragraph_format.space_before=Pt(3); c.paragraph_format.space_after=Pt(12)
    for r in c.runs: r.bold=True; r.font.size=Pt(10); r.font.color.rgb=RGBColor.from_string('17365D')
def pagefield(paragraph):
    paragraph.alignment=WD_ALIGN_PARAGRAPH.CENTER
    r=paragraph.add_run(); fld=OxmlElement('w:fldSimple'); fld.set(qn('w:instr'),'PAGE'); r._r.addnext(fld)

# Cover
for _ in range(2): p('')
if (ROOT/'images.jpg').exists():
    q=doc.add_paragraph(); q.alignment=WD_ALIGN_PARAGRAPH.CENTER; q.add_run().add_picture(str(ROOT/'images.jpg'),width=Inches(.8))
p('UNIVERSITÉ DE FIANARANTSOA',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('ÉCOLE NATIONALE D’INFORMATIQUE',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('MÉMOIRE DE FIN D’ÉTUDES',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('POUR L’OBTENTION DU DIPLÔME DE LICENCE PROFESSIONNELLE EN INFORMATIQUE',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('Parcours : Administration des systèmes, réseaux et sécurité (ASR)',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('')
q=p('CONCEPTION ET RÉALISATION D’UNE PLATEFORME DE GESTION UNIVERSITAIRE ASSISTÉE PAR L’INTELLIGENCE ARTIFICIELLE',style='Title'); q.paragraph_format.space_before=Pt(24); q.paragraph_format.space_after=Pt(24)
p('Présenté par',align=WD_ALIGN_PARAGRAPH.CENTER)
p('TOLOJANAHARY Sedraniaina Tafitasoa Worthy',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('')
table(['Encadrement','Qualité'],[['Monsieur RAZAFINDRAMONJA Clément Aubert','Encadreur professionnel'],['Monsieur RABETAFIKA Haja','Encadreur académique']])
p('Année universitaire : 2026–2027',align=WD_ALIGN_PARAGRAPH.CENTER,bold=True)
p('Date de soutenance : À compléter',align=WD_ALIGN_PARAGRAPH.CENTER)
page()

# CV
heading('CURRICULUM VITAE',1)
cv=doc.add_table(rows=1,cols=2); cv.alignment=WD_TABLE_ALIGNMENT.CENTER; cv.style='Table Grid'
pic=ROOT/'3229.png'
cv.cell(0,0).paragraphs[0].alignment=WD_ALIGN_PARAGRAPH.CENTER
cv.cell(0,0).paragraphs[0].add_run().add_picture(str(pic),width=Inches(1.5))
cv.cell(0,1).text='TOLOJANAHARY Sedraniaina Tafitasoa Worthy\nÉtudiant en Licence 3 Informatique — parcours ASR\nÉcole Nationale d’Informatique, Fianarantsoa'
for r in cv.cell(0,1).paragraphs[0].runs: r.bold=True
heading('Profil',2); p('Étudiant motivé et curieux, intéressé par l’administration des systèmes, les réseaux, la cybersécurité et le développement d’applications. Souhaite mettre en pratique ses acquis dans un environnement professionnel et poursuivre son apprentissage.')
heading('Formation',2)
table(['Période','Formation'],[['2024–2025','Licence 1, Informatique professionnelle — ENI Fianarantsoa'],['2025–2026','Licence 2, Informatique professionnelle — ENI Fianarantsoa'],['2026–2027','Licence 3, parcours Administration des systèmes, réseaux et sécurité — ENI Fianarantsoa']])
heading('Compétences',2)
for x in ['Bases de données relationnelles et SQL','Développement Web : HTML, CSS ; programmation Java, PHP et Python','Systèmes d’exploitation, virtualisation et administration Windows Server','Notions de sécurité : IDS/IPS, analyse de logiciels malveillants en machine virtuelle','Configuration et supervision d’équipements réseau','Communication et écoute attentive']: bullet(x)
heading('Projets réalisés',2)
for x in ['Simulation de configuration de routeurs avec GNS3','Application Web avec React et PHP','Administration de serveurs Microsoft Windows Server 2019','Mise en place d’un IDS/IPS fondé sur des signatures','Analyse de logiciels malveillants dans une machine virtuelle','Application de supervision de l’état d’un système','Plateforme VoIP autonome : Asterisk 22, PostgreSQL, Python AGI, Piper TTS et tableau de bord Web ; gestion d’utilisateurs, conférence, facturation prépayée et recharge USSD']: bullet(x)
heading('Langues et centres d’intérêt',2); p('Malagasy : langue maternelle • Français : niveau intermédiaire • Anglais : niveau élémentaire. Centres d’intérêt : basketball, lecture sur les technologies et la cybersécurité.')
page()

heading('AVANT-PROPOS',1)
p('Le présent document est un mémoire de travail de Licence 3 construit à partir du dépôt logiciel de la plateforme ENI et des informations du CV fourni. Les éléments institutionnels, les dates de stage, les effectifs, les résultats de tests et les captures d’écran doivent être validés par l’étudiant et les encadreurs avant le dépôt définitif. Les mentions « à compléter » sont volontairement conservées lorsqu’aucune source vérifiable n’était disponible.')
heading('RÉSUMÉ',1)
p('Ce mémoire décrit la conception et la réalisation d’une plateforme Web de gestion universitaire destinée à centraliser des opérations de scolarité et à faciliter l’accès à l’information. Le système étudié associe une interface moderne en React, une API et une application métier Django, une base PostgreSQL et un déploiement prévu sur Google Kubernetes Engine (GKE). Les fonctions représentées dans le code couvrent les comptes et les rôles, les étudiants et enseignants, les départements, filières et niveaux, les inscriptions, les emplois du temps, les documents administratifs, un tableau de bord et des fonctions d’assistance utilisant l’intelligence artificielle. L’architecture comporte une chaîne GitHub Actions orientée vers l’analyse de code, la construction d’images et le déploiement. L’étude expose les choix de conception et les limites de validation : au moment de la préparation de ce document, le domaine public renvoyait une erreur HTTP 502, PostgreSQL local n’était pas accessible et aucune capture authentifiée ni mesure de performance reproductible n’a pu être produite. Les résultats opérationnels doivent donc être complétés par des essais encadrés et des preuves datées avant toute soutenance.')
p('Mots-clés : gestion universitaire, Django, React, PostgreSQL, Kubernetes, GKE, sécurité, intelligence artificielle.',italic=True)
heading('ABSTRACT',1)
p('This draft describes the design and implementation of a web platform for university administration. The codebase combines a React user interface, a Django application and REST API, PostgreSQL persistence, and deployment resources for Google Kubernetes Engine. The modeled functions include role-based accounts, student and teacher records, departments, programmes, academic levels, enrollment, timetables, administrative documents, dashboards, and AI-assisted information services. The document distinguishes repository evidence from deployment and test results that still require supervised validation. At the time this draft was prepared, the public domain returned HTTP 502 and no authenticated production screenshots or reproducible performance measurements were available.')
p('Keywords: university administration, Django, React, PostgreSQL, Kubernetes, GKE, security, artificial intelligence.',italic=True)
heading('REMERCIEMENTS',1)
p('Je remercie l’École Nationale d’Informatique et l’Université de Fianarantsoa pour le cadre de formation. J’adresse mes remerciements à Monsieur RAZAFINDRAMONJA Clément Aubert, encadreur professionnel, et à Monsieur RABETAFIKA Haja, encadreur académique, pour leurs conseils et leur accompagnement. Les remerciements personnels et institutionnels complémentaires seront ajoutés par l’auteur avant la version finale.')
page()
heading('SOMMAIRE',1)
for x in [
    'INTRODUCTION GÉNÉRALE',
    'PARTIE I — PRÉSENTATION ET CADRAGE',
    'Chapitre 1 — Présentation de l’établissement',
    'Chapitre 2 — Cadre du projet et organisation',
    'Chapitre 3 — Problématique, objectifs et besoins',
    'PARTIE II — ANALYSE ET CONCEPTION',
    'Chapitre 4 — Analyse de l’existant et solution',
    'Chapitre 5 — Analyse conceptuelle',
    'PARTIE III — RÉALISATION ET VALIDATION',
    'Chapitre 6 — Environnement technique et architecture',
    'Chapitre 7 — Développement et fonctions métier',
    'Chapitre 8 — Vérification, résultats et limites',
    'CONCLUSION GÉNÉRALE', 'RÉFÉRENCES BIBLIOGRAPHIQUES',
    'RÉFÉRENCES WEBOGRAPHIQUES', 'GLOSSAIRE', 'ANNEXES']:
    xpara=p(x); xpara.paragraph_format.left_indent=Inches(.18) if x.startswith('Chapitre') else Inches(0)
    xpara.paragraph_format.space_after=Pt(4); xpara.paragraph_format.line_spacing=1.1
page()
heading('LISTE DES FIGURES',1)
for x in ['Figure 1 — Cas d’utilisation de la plateforme','Figure 2 — Modèle de classes du domaine','Figure 3 — Architecture de déploiement cible','Figure 4 — Séquence d’inscription','Figure 5 — Capture réelle de l’interface : à insérer après rétablissement du service']: bullet(x)
heading('LISTE DES TABLEAUX',1)
for x in ['Tableau 1 — Besoins fonctionnels synthétiques','Tableau 2 — Product backlog','Tableau 3 — Dictionnaire synthétique des données','Tableau 4 — Plan de vérification et preuves attendues']: bullet(x)
heading('LISTE DES ABRÉVIATIONS',1)
table(['Abréviation','Signification'],[['API','Application Programming Interface'],['ASR','Administration des systèmes, réseaux et sécurité'],['CI/CD','Intégration continue / déploiement continu'],['GKE','Google Kubernetes Engine'],['IA','Intelligence artificielle'],['JWT','JSON Web Token'],['OIDC','OpenID Connect'],['RBAC','Role-Based Access Control'],['REST','Representational State Transfer'],['SAST / DAST','Analyse statique / dynamique de sécurité'],['TLS','Transport Layer Security'],['UML','Unified Modeling Language']])

heading('INTRODUCTION GÉNÉRALE',1)
p('La gestion des activités universitaires mobilise des données liées aux personnes, aux formations, aux inscriptions, aux cours et aux documents. Lorsque ces informations sont traitées dans des outils distincts ou sur support papier, le suivi des dossiers et la production d’indicateurs deviennent plus difficiles. Une application centralisée peut fournir un référentiel commun, limiter les saisies répétées et améliorer la traçabilité, sous réserve de règles d’accès adaptées.')
p('Le projet étudié vise une plateforme web pour l’École Nationale d’Informatique de Fianarantsoa. Le dépôt contient une application Django, une interface React, des modèles PostgreSQL et des manifestes Kubernetes. Une brique d’assistance conversationnelle s’appuie sur un service IA avec un mode local de repli. La question directrice est la suivante : comment concevoir une plateforme sécurisée et évolutive qui centralise les principaux processus de gestion universitaire tout en contrôlant l’accès aux données et en intégrant une assistance intelligente ?')
heading('Objectifs',2)
p('L’objectif général est d’étudier et de présenter la réalisation d’une plateforme de gestion universitaire. Les objectifs spécifiques sont : analyser les besoins métier ; structurer les données académiques ; proposer une architecture web et cloud ; décrire l’authentification et les rôles ; intégrer des fonctionnalités d’aide documentaire et conversationnelle ; établir un plan de vérification permettant de mesurer la qualité fonctionnelle et la sécurité.')
heading('Démarche et délimitation',2)
p('La démarche adoptée pour ce mémoire est l’analyse du dépôt fourni, la lecture des modèles, routes, permissions, composants d’interface et manifestes d’infrastructure, puis la synthèse en diagrammes et scénarios. Cette étude documentaire n’équivaut pas à une campagne de recette. Les mesures de charge, les essais complets avec utilisateurs et la disponibilité du site sont à effectuer en environnement contrôlé. Les parties I, II et III présentent successivement le contexte, l’analyse-conception, puis la réalisation et la validation.')

heading('PARTIE I — PRÉSENTATION ET CADRAGE',1)
heading('Chapitre 1 — Présentation de l’établissement',1)
heading('1.1. Identification',2)
p('L’École Nationale d’Informatique (ENI) est une composante de l’Université de Fianarantsoa. Le parcours indiqué dans le CV de l’auteur est la Licence professionnelle en Informatique, option Administration des systèmes, réseaux et sécurité. Les informations administratives précises — textes de création, effectifs, organigramme officiel et coordonnées — devront être complétées à partir des sources institutionnelles validées.')
heading('1.2. Mission de formation et domaines',2)
p('La formation en informatique associe des enseignements théoriques et pratiques. Le profil ASR s’intéresse à la configuration et à l’administration des systèmes, aux réseaux, à la sécurité et aux services numériques. Le projet de gestion universitaire constitue un cas d’application qui mobilise aussi le développement web, les bases de données et les pratiques de déploiement.')
heading('1.3. Place du projet dans le parcours ASR',2)
p('Le sujet rapproche les compétences d’administration et de sécurité des besoins logiciels d’un établissement. Le déploiement sur Kubernetes, la gestion des secrets, les politiques réseau, l’authentification fédérée pour la livraison et les outils d’analyse de sécurité permettent d’aborder des sujets cohérents avec le parcours. Le mémoire doit néanmoins être présenté comme un travail de Licence 3 et non comme un diplôme de Master.')
heading('Chapitre 2 — Cadre du projet et organisation',1)
heading('2.1. Sujet et périmètre',2)
p('Le système porte sur le suivi des personnes, des structures académiques, des inscriptions annuelles, des séances d’enseignement et des documents. Il comporte des espaces adaptés aux rôles d’administrateur, de scolarité, d’enseignant et d’étudiant. Le périmètre technique observé inclut également une interface React, une API Django, PostgreSQL, les conteneurs et l’infrastructure GKE.')
heading('2.2. Acteurs concernés',2)
table(['Acteur','Responsabilités principales'],[['Administrateur','Gérer les utilisateurs, les rôles, les référentiels autorisés et les journaux.'],['Scolarité','Mettre à jour les dossiers, inscriptions, documents et informations pédagogiques.'],['Enseignant','Consulter les séances et les informations auxquelles son rôle donne accès.'],['Étudiant','Consulter son emploi du temps, ses démarches, les informations et l’assistance.'],['Responsable de validation','Vérifier et autoriser l’émission des documents officiels.']])
heading('2.3. Organisation du travail',2)
p('Le code est organisé en applications Django distinctes (comptes, noyau académique, inscriptions, emplois du temps, documents, tableau de bord et assistant IA), tandis que l’interface React regroupe les pages par domaine. Cette séparation fonctionnelle facilite l’identification des responsabilités. Le calendrier réel, les périodes de stage, le nom d’un éventuel organisme d’accueil et le rôle exact de l’auteur dans chaque livraison restent à documenter.')
heading('Chapitre 3 — Problématique, objectifs et besoins',1)
heading('3.1. Problématique',2)
p('La dispersion des dossiers et l’absence d’une vue consolidée peuvent ralentir l’inscription, la recherche d’informations et la production des attestations. Une numérisation mal maîtrisée introduirait toutefois des risques : divulgation de données personnelles, erreurs de mise à jour, conflits d’horaires ou dépendance à un service externe. Le projet doit donc concilier centralisation, contrôle d’accès et continuité.')
heading('3.2. Besoins fonctionnels',2)
table(['Domaine','Besoin couvert par le modèle applicatif'],[['Comptes','Connexion, profil, changement de mot de passe, rôles et journalisation.'],['Référentiels','Années universitaires, niveaux, départements, filières et matières.'],['Scolarité','Dossiers étudiants et enseignants, inscriptions et historique.'],['Planning','Séances avec matière, groupe, enseignant, salle et horaires ; détection de chevauchements.'],['Documents','Modèles, demandes à traiter, documents générés et validation humaine.'],['Pilotage','Indicateurs agrégés, répartitions et synthèse IA à partir des données disponibles.'],['Assistance','Chat, recherche et assistant administratif avec contrôle de rôle.']])
heading('3.3. Exigences non fonctionnelles',2)
for x in ['Confidentialité : authentification et autorisations côté serveur, minimisation des données communiquées au modèle IA.','Intégrité : contraintes relationnelles, validation des formulaires et règles métier cohérentes.','Disponibilité : fonctionnement des fonctions non-IA quand le fournisseur IA est indisponible.','Maintenabilité : séparation en applications, API et interface web versionnées.','Sécurité de livraison : analyse du code et des images, secrets hors dépôt et identité OIDC pour GitHub Actions.','Ergonomie : interface React responsive et navigation conditionnée au rôle.']: bullet(x)
heading('3.4. Moyens et critères de réussite',2)
p('Les technologies attestées par le dépôt sont Python/Django, React, PostgreSQL, conteneurs, GitHub Actions et manifestes GKE. La réussite finale doit être appréciée avec des critères vérifiables : parcours fonctionnels réussis, contrôle d’accès conforme aux rôles, génération de documents contrôlée, absence de conflit simple sur les séances, sauvegarde et restauration démontrées, et disponibilité mesurée selon un scénario convenu.')
heading('3.5. Chronogramme prévisionnel',2)
table(['Étape','Activités','Période'],[['1','Cadrage et collecte des besoins','À renseigner'],['2','Modélisation des données et des parcours','À renseigner'],['3','Développement des modules et API','À renseigner'],['4','Sécurisation et intégration cloud','À renseigner'],['5','Recette, corrections et rédaction','À renseigner']])

heading('PARTIE II — ANALYSE ET CONCEPTION',1)
heading('Chapitre 4 — Analyse de l’existant et solution',1)
heading('4.1. Analyse de l’existant',2)
p('Le dépôt montre une application répartie entre un backend Django et un frontend React. Le backend expose des routes web et REST ; la couche de données comprend des modèles pour les utilisateurs, les entités pédagogiques, les inscriptions, les séances et les documents. Les manifestes décrivent les services frontend/backend, PostgreSQL, des politiques réseau et l’exposition web. Cette description porte sur les fichiers, non sur un audit des pratiques antérieures de l’établissement.')
heading('4.2. Limites et risques',2)
p('Un système de dossiers séparés peut rendre les mises à jour et les recherches moins fluides. Pour la plateforme elle-même, les risques principaux concernent les droits trop larges, les comptes inactifs, les indisponibilités du cluster, la gestion des migrations, la cohérence des données et les hallucinations d’un assistant IA. Le contrôle humain des textes officiels est essentiel. La vérification de production effectuée pour ce document a reçu HTTP 502 ; la disponibilité actuelle n’est donc pas démontrée.')
heading('4.3. Solution retenue',2)
p('La solution suit une architecture client-serveur. React gère la navigation et les interactions. Django applique les règles métier, l’authentification et les autorisations, puis persiste les données dans PostgreSQL. L’environnement GKE orchestre les conteneurs, tandis que les éléments de configuration et secrets sont gérés séparément. Le service IA reçoit un contexte agrégé et dispose d’un mode local de repli selon les services présents dans le code.')
heading('Chapitre 5 — Analyse conceptuelle',1)
heading('5.1. Méthode de conception',2)
p('Le découpage fonctionnel peut être piloté par un backlog et des incréments successifs : socle identité et référentiels ; dossiers et inscriptions ; planning et documents ; tableau de bord et assistance ; sécurisation et déploiement. Cette organisation est une proposition de lecture du développement. Les dates et comptes rendus de sprint n’étant pas dans les sources, aucun sprint daté n’est présenté comme réalisé.')
heading('5.2. Backlog fonctionnel synthétique',2)
table(['Priorité','Élément','Critère d’acceptation proposé'],[['Haute','Authentification et rôles','Un compte n’accède qu’aux routes permises à son rôle.'],['Haute','Dossier étudiant et inscription','Le personnel recherche, filtre et rattache un étudiant à une année, une filière et un niveau.'],['Haute','Référentiels académiques','Une filière dépend d’un département ; les niveaux et années sont administrables.'],['Moyenne','Emploi du temps','Une séance précise son groupe, sa matière, son enseignant, sa salle et son horaire.'],['Moyenne','Demande et émission documentaire','Une demande suit un état ; un document officiel est vérifié par un responsable.'],['Moyenne','Tableau de bord','Les indicateurs sont filtrables et agrégés selon les données disponibles.'],['Moyenne','Assistant IA','L’accès est authentifié, les données personnelles sont minimisées et un repli local existe.']])
heading('5.3. Règles de gestion',2)
for x in ['Un compte possède un rôle applicatif parmi administrateur, scolarité, enseignant et étudiant.','Une inscription relie un étudiant à une année, une filière, un niveau et un statut ; le couple étudiant–année est unique dans le modèle.','La validation d’une inscription met à jour la filière et le niveau courants du dossier étudiant.','Une séance est rattachée à une année, une filière, un niveau et une matière ; l’enseignant peut être absent si non affecté.','Le contrôle de chevauchement compare les créneaux d’un même jour et signale une salle, un enseignant ou un groupe en conflit.','Une demande de document passe par les états en attente, validée ou refusée.','Un document généré indique s’il a été produit par IA et s’il a été validé par un responsable.','Le contexte IA décrit par le service privilégie des indicateurs agrégés et des informations de formation plutôt que des dossiers individuels détaillés.']: numbered(x)
heading('5.4. Dictionnaire synthétique des données',2)
table(['Entité','Attributs significatifs','Rôle'],[['User','identifiant, nom d’utilisateur, email, rôle, actif','Compte et autorisation.'],['Student','matricule, identité, coordonnées, filière, niveau, archive','Dossier étudiant.'],['Teacher','identité, spécialité, matières et statut d’archive','Dossier enseignant.'],['Departement / Filiere','code, nom, responsable, rattachement','Organisation pédagogique.'],['AnneeUniversitaire / Niveau','libellé, dates, courante / code, ordre','Référentiels académiques.'],['Enrollment','étudiant, année, filière, niveau, statut, date','Historique annuel d’inscription.'],['Matiere / Seance','code, semestre, crédits / horaire, salle, groupe','Offre pédagogique et calendrier.'],['DocumentRequest / GeneratedDocument','type, état, acteurs, contenu, validation','Cycle de demande et archivage.'],['ChatSession / ChatMessage','auteur, contenu, rôle, horodatage','Historique de l’assistance.'],['AuditLog','acteur, action, objet, adresse réseau, date','Traçabilité des événements sensibles.']])
heading('5.5. Cas d’utilisation',2)
p('Les acteurs principaux consultent les informations en fonction de leur rôle. Le personnel de scolarité gère les dossiers et les inscriptions ; l’administrateur gère également les comptes et référentiels réservés. L’étudiant consulte son emploi du temps et les services d’assistance. Le traitement des documents officiels implique une validation humaine.')
figure(DIAGRAMS['cas_utilisation'],'Figure 1 — Diagramme de cas d’utilisation (synthèse conceptuelle).')
heading('5.6. Modèle de domaine',2)
p('Le noyau de données relie l’étudiant à ses inscriptions annuelles, elles-mêmes rattachées aux référentiels de formation. Une filière dépend d’un département. Les séances combinent une matière, un groupe, un créneau, une salle et éventuellement un enseignant. Les demandes administratives s’attachent à un dossier étudiant ; les documents produits conservent une indication de validation.')
figure(DIAGRAMS['classes'],'Figure 2 — Diagramme de classes UML simplifié dérivé des modèles Django.')
heading('5.7. Séquence métier : inscription',2)
p('Le parcours démarre à l’interface, qui envoie une requête authentifiée à l’API. Le backend vérifie les droits et les références, applique les règles métier puis enregistre l’inscription. Une réponse de succès ou d’erreur permet à l’interface d’actualiser l’écran. La séquence ci-dessous expose le flux logique ; les opérations exactes varient selon les vues et sérialiseurs concernés.')
figure(DIAGRAMS['sequence'],'Figure 3 — Diagramme de séquence simplifié du parcours d’inscription.')

heading('PARTIE III — RÉALISATION ET VALIDATION',1)
heading('Chapitre 6 — Environnement technique et architecture',1)
heading('6.1. Environnement de développement',2)
p('Le dépôt contient un projet Django et un projet frontend fondé sur React et Vite. Le backend fournit une API REST et des pages Django pour les parcours concernés. Le frontend comprend des vues de connexion, tableau de bord, étudiants, enseignants, structures, inscriptions, séances, documents et IA. PostgreSQL est la base cible déclarée dans la configuration ; l’environnement local doit disposer d’un serveur accessible et de variables valides pour exécuter l’application.')
heading('6.2. Architecture applicative',2)
p('La requête traverse le navigateur et l’interface React, puis l’API Django. Les mécanismes d’authentification transmettent un jeton et les permissions sont vérifiées côté serveur. Les modèles d’applications encapsulent les données métier ; PostgreSQL les conserve. Les services IA appellent OpenAI uniquement si la clé est configurée, avec un mode de réponse locale dans le cas contraire. Les documents peuvent être suivis comme demandes et objets générés, leur délivrance officielle devant être contrôlée.')
heading('6.3. Architecture de déploiement',2)
p('Les manifestes observés ciblent un namespace Kubernetes dédié et décrivent le stockage PostgreSQL, les déploiements frontend/backend, les services, les contrôles réseau et une entrée web avec configuration TLS gérée. Le projet GKE et le domaine eni-fianarantsoa.com figurent dans le contexte de déploiement. La figure décrit la cible d’architecture telle que représentée dans le dépôt et ne prouve pas que tous les composants sont actuellement disponibles.')
figure(DIAGRAMS['deploiement'],'Figure 4 — Architecture cible, à rapprocher de l’état effectif du cluster lors de la recette.',6.2)
heading('6.4. Sécurité applicative et données',2)
p('Les comptes utilisent le modèle utilisateur Django étendu par un rôle. Les vues API appliquent des permissions comme authentifié, membre du personnel ou administrateur. Le service IA documente une règle de minimisation et de contextualisation des réponses. La configuration prévoit le chargement de secrets depuis des fichiers montés ou l’environnement. Les journaux d’audit enregistrent plusieurs catégories d’actions sensibles. Ces mesures doivent être vérifiées sur chaque chemin de code et ne remplacent pas une revue de sécurité indépendante.')
heading('Chapitre 7 — Développement et fonctions métier',1)
heading('7.1. Comptes et autorisations',2)
p('Le modèle User distingue les rôles ADMIN, SCOLARITE, ENSEIGNANT et ETUDIANT et fournit des propriétés facilitant les contrôles de groupe. L’API comporte des opérations de connexion, de profil et de changement de mot de passe. L’interface protège les routes et masque certaines rubriques selon le rôle. La protection décisive reste côté serveur : une route dissimulée dans le navigateur doit également refuser un appel direct non autorisé.')
heading('7.2. Référentiels, étudiants et enseignants',2)
p('Les objets du noyau comprennent les années universitaires, niveaux, départements, filières, enseignants, étudiants et matières. Des marqueurs d’archivage sont présents sur plusieurs objets. Les vues et sérialiseurs organisent les opérations de lecture et d’écriture. Les filtres, index et limites de pagination devront être confirmés pour de grands volumes à l’aide d’un jeu de données de recette.')
heading('7.3. Inscriptions et emplois du temps',2)
p('Enrollment associe l’étudiant à l’année, la filière, le niveau et un état. Une contrainte empêche de créer plusieurs inscriptions pour un même étudiant et une même année. Une inscription validée met à jour la situation courante du dossier. Seance définit le jour, les heures, la salle, le type et les liens de formation ; une méthode de détection compare les intervalles horaires et signale les conflits simples de salle, d’enseignant ou de groupe.')
heading('7.4. Documents administratifs',2)
p('Le module de documents comprend des types comme attestation d’inscription, certificat de scolarité, fiche, convocation, annonce et courrier. Les modèles stockent un corps réutilisable et des variables de substitution. Les demandes suivent trois statuts. Les documents générés peuvent conserver du texte, un indicateur d’origine IA, un statut de validation et un archivage. La génération par IA doit rester un brouillon tant qu’un responsable n’a pas validé la version officielle.')
heading('7.5. Tableau de bord et intelligence artificielle',2)
p('Le tableau de bord expose des indicateurs agrégés : effectifs, enseignants, départements, filières, inscriptions, matières et états des demandes. L’assistance propose des fonctions de chat, recherche intelligente, rédaction et analyse. Le contexte métier transmis au modèle comprend des dénombrements, des libellés de filières et des niveaux. Le principe est de ne pas fournir de détails personnels non nécessaires ; cette politique doit être revue avec les responsables et testée par inspection des requêtes réelles.')
heading('7.6. Configuration, secrets et déploiement',2)
p('Les manifests GKE organisent le frontend, le backend, PostgreSQL, des contrôles réseau, le stockage et les ressources d’exposition publique. Le workflow GitHub Actions est configuré pour s’exécuter sur les changements de la branche main, utilise une permission OIDC pour l’authentification Google et contient des étapes de scan des secrets, du code, des manifestes et des images. Les migrations sont déclenchées pendant le déploiement. La bonne exécution de chaque étape doit être confirmée à partir des logs GitHub les plus récents et de l’état du cluster.')
heading('Chapitre 8 — Vérification, résultats et limites',1)
heading('8.1. Méthode de vérification recommandée',2)
p('La recette doit partir d’une base de test isolée et d’utilisateurs fictifs. Pour chaque scénario, il faut noter la précondition, les actions, le résultat attendu, le résultat observé, la date, la version et la preuve. Les essais de sécurité doivent vérifier les accès directs aux API, l’isolement des rôles, la validation des entrées, l’absence de secrets dans le dépôt et la capacité à couper l’IA sans interrompre les autres fonctions.')
table(['Scénario','Preuve à conserver','État dans ce mémoire'],[['Connexion et contrôle par rôle','Captures et réponse API de chaque profil','À exécuter sur environnement accessible'],['Création et recherche d’un dossier étudiant','Enregistrement fictif et résultat de filtre','À exécuter'],['Inscription validée et historique','Fiche générée et relations cohérentes','À exécuter'],['Conflit de salle / enseignant / groupe','Deux séances témoins et signalement','À exécuter'],['Demande documentaire et validation','Cycle complet, journal et PDF de test','À exécuter'],['IA et mode de repli','Réponse autorisée puis essai sans clé','À exécuter'],['Sécurité et chaîne CI/CD','Logs des scans, résultat déploiement, rapport ZAP','À récupérer dans GitHub Actions'],['Disponibilité publique','Capture navigateur horodatée et statut HTTP','Non validée : HTTP 502 observé pendant la préparation']])
heading('8.2. Résultats établis par l’inspection du code',2)
p('La lecture des sources confirme l’existence des modèles principaux, des routes d’API, des vues React pour les domaines majeurs et des manifestes d’infrastructure. Le code de séance comprend une comparaison temporelle de conflits simples. Le modèle de demande documentaire inclut un cycle d’état et le document généré porte une marque de validation. Les sources de l’assistant prévoient un contexte agrégé et un mécanisme local de réponse lorsque le fournisseur distant n’est pas configuré.')
heading('8.3. Résultats non établis',2)
p('Aucune donnée d’effectif ou de performance n’est rapportée, car les jeux de données mesurés et la méthodologie ne sont pas disponibles. Aucun résultat de test CI n’est déclaré comme réussi sur la seule base des fichiers de workflow. Le domaine public a répondu HTTP 502 lors de la vérification. PostgreSQL local n’était pas accessible dans cet environnement de préparation, et l’interface React locale ne pouvait pas être jointe par le navigateur de cette session. Il n’existe donc pas ici de capture réelle d’un écran authentifié. Ces constats doivent être remplacés ou complétés par des preuves récentes une fois le service rétabli.')
heading('8.4. Limites et perspectives',2)
p('Les limites portent sur la disponibilité de l’environnement et l’absence de preuve reproductible de recette complète. Les perspectives sont l’ajout de tests automatisés de parcours, la vérification des règles RBAC par rôle, la définition d’une politique de sauvegarde/restauration, la mesure de charge, l’examen des journaux Wazuh et l’amélioration du suivi d’état de l’application. Les procédures officielles de scolarité et les règles universitaires doivent être revues par les responsables avant d’être présentées comme réponses définitives de l’assistant.')
heading('8.5. Captures réelles de l’application',2)
p('Emplacement prévu pour les captures authentiques : connexion, tableau de bord, dossier étudiant, inscription, planning et cycle de demande de document. À la date de préparation, le domaine public renvoyait une erreur 502 et la base locale n’était pas disponible. Les captures doivent être prises après remise en service, en masquant toute donnée personnelle réelle. Ne pas remplacer cette section par des écrans reconstitués ou des données fictives présentées comme réelles.')

heading('CONCLUSION GÉNÉRALE',1)
p('Ce mémoire de Licence 3 a présenté l’étude d’une plateforme de gestion universitaire structurée autour d’une interface React, d’un backend Django, d’une base PostgreSQL et d’une cible de déploiement GKE. L’analyse du code révèle des objets et parcours couvrant l’identité, les référentiels, les inscriptions, les emplois du temps, les demandes documentaires, les indicateurs et l’assistance IA. Les contrôles par rôle, l’audit, les politiques réseau et la gestion externe de secrets constituent des axes importants de l’architecture.')
p('Le travail documentaire établit la cohérence générale du modèle et décrit des règles concrètes, notamment l’unicité d’une inscription par étudiant et année, la synchronisation de l’affectation après validation et la détection de certains chevauchements. Il ne permet cependant pas d’affirmer que la plateforme est actuellement opérationnelle en production ni que tous les scénarios ont été testés. L’erreur HTTP 502 observée, l’absence de PostgreSQL local et l’impossibilité de capturer un parcours authentifié conduisent à réserver les conclusions de recette jusqu’à la collecte de preuves datées.')
p('La suite du travail devra consister à rétablir l’accès à l’environnement, exécuter les scénarios proposés, enregistrer les résultats de la chaîne CI/CD, ajouter des captures réelles et faire valider les informations institutionnelles, la chronologie et les choix techniques par les encadreurs. Le mémoire final pourra alors remplacer les éléments « à compléter » et présenter des résultats expérimentaux reproductibles.')
heading('RÉFÉRENCES BIBLIOGRAPHIQUES',1)
for x in ['Django Software Foundation, Django documentation, modèles, vues, sécurité et déploiement.','Meta Open Source, React documentation.','PostgreSQL Global Development Group, PostgreSQL documentation.','Kubernetes Authors, Kubernetes Concepts and Workload Resources.','Google Cloud, Google Kubernetes Engine documentation.','OWASP Foundation, OWASP Top 10 et Application Security Verification Standard.','GitHub, GitHub Actions documentation : permissions, secrets et OpenID Connect.','Sources du projet ENI : modèles Django, vues API, composants React, workflows et manifestes Kubernetes, consultés pour la préparation de ce document.']: numbered(x)
heading('RÉFÉRENCES WEBOGRAPHIQUES',1)
for x in ['https://docs.djangoproject.com/','https://react.dev/','https://www.postgresql.org/docs/','https://kubernetes.io/docs/','https://cloud.google.com/kubernetes-engine/docs','https://docs.github.com/actions/security-for-github-actions/security-harden-deployments/oidc-in-google-cloud-platform','https://owasp.org/www-project-top-ten/']: bullet(x)
heading('GLOSSAIRE',1)
table(['Terme','Définition'],[['API REST','Interface HTTP organisée autour de ressources et d’opérations standard.'],['Déploiement','Mise à disposition d’une version logicielle dans un environnement cible.'],['GKE','Service Google Cloud d’orchestration Kubernetes.'],['JWT','Jeton signé utilisé pour représenter une session ou des autorisations.'],['Kubernetes','Système d’orchestration de conteneurs.'],['Migration','Évolution versionnée du schéma de base de données.'],['OIDC','Protocole d’identité utilisé ici pour fédérer l’accès du workflow cloud.'],['RBAC','Contrôle des autorisations à partir de rôles.'],['Scolarité','Service chargé du suivi administratif des études.'],['Secret Manager','Service de stockage et d’accès contrôlé aux secrets.']])
heading('ANNEXES',1)
heading('Annexe A — Plan des captures à recueillir',2)
for x in ['Capture A1 : page de connexion sans identifiant ni mot de passe visible.','Capture A2 : tableau de bord avec données de démonstration explicitement marquées.','Capture A3 : recherche et fiche d’un étudiant fictif.','Capture A4 : création/consultation d’une inscription fictive.','Capture A5 : emploi du temps avec un scénario de conflit simple.','Capture A6 : demande de document, validation et document PDF de test.','Capture A7 : exécution de la chaîne GitHub Actions avec commit, date et conclusion.','Capture A8 : ressources Kubernetes et certificat, en masquant les identifiants sensibles.']: bullet(x)
heading('Annexe B — Éléments à faire valider avant dépôt',2)
for x in ['Intitulé officiel du diplôme et dénomination exacte du parcours pour l’année concernée.','Nom légal de l’établissement d’accueil et périodes de stage, le cas échéant.','Fonction et titre exacts des deux encadreurs.','Date officielle de soutenance et composition du jury si requise.','Résultats mesurés des tests et preuve de disponibilité du déploiement.','Références institutionnelles ENI et procédures administratives utilisées.','Droits de reproduction des logos, captures et documents insérés.']: bullet(x)
heading('Annexe C — Informations techniques',2)
p('Configuration décrite dans les fichiers : frontend React/Vite ; backend Django et API REST ; base PostgreSQL ; images conteneurisées ; déploiement cible GKE dans le namespace eni ; entrée HTTPS et certificat géré ; workflows GitHub Actions. Les valeurs de secrets, mots de passe, jetons et identifiants privés ne doivent jamais figurer dans le mémoire.')

# Header/footer and metadata
for s in doc.sections:
    h=s.header.paragraphs[0]; h.text='ENI Fianarantsoa — Licence 3 Informatique — Parcours ASR'; h.alignment=WD_ALIGN_PARAGRAPH.RIGHT
    for r in h.runs: r.font.name='Times New Roman'; r.font.size=Pt(9); r.font.color.rgb=RGBColor(100,112,130)
    pagefield(s.footer.paragraphs[0])
doc.core_properties.title='Conception et réalisation d’une plateforme de gestion universitaire assistée par l’intelligence artificielle'
doc.core_properties.author='TOLOJANAHARY Sedraniaina Tafitasoa Worthy'
doc.core_properties.subject='Mémoire de Licence 3 Informatique — parcours ASR'
doc.core_properties.keywords='ENI, Fianarantsoa, Django, React, PostgreSQL, GKE, ASR'
doc.save(OUT)

source=ROOT/'Memoire_M2_ASR_WORTHY.docx'
sha=hashlib.sha256(source.read_bytes()).hexdigest()
artifact=f'''# Mémoire L3 — artifact record\n\n## Template\n- Source: `{source.name}`\n- SHA-256: `{sha}`\n- Observed in Word: A4 portrait; margins approximately left 1.18in, right/top/bottom 0.98in; Times New Roman 12; 1.5 spacing; blue headings; formal cover, CV, contents and lists, three parts, eight chapters, conclusion, references, glossary, annexes.\n- Reused as a structural and visual reference only. Its author, project, company, dates, results and jury facts were excluded.\n\n## Content mapping\n- Cover: ENI, Licence 3 (user confirmed), ASR, author and two rapporteurs supplied by user; defense date explicitly left to complete.\n- CV: only facts read from `Design sans titre.pptx`; portrait from `3229.png`; no contact details invented.\n- Main body: project specifics derived from Django models/API, React routes, AI service, GitHub Actions workflow and GKE manifests in the workspace.\n- Evidence: production endpoint returned HTTP 502 during preparation; local PostgreSQL was not listening and the browser could not reach Vite. No fabricated application screenshot or test result was inserted. A capture checklist is provided.\n- Diagrams: four blue UML-style PNGs generated from repository structure. Visual Paradigm 17 launch did not expose a controllable window; therefore no claim is made that it authored or exported the diagrams.\n\n## Output\n- `{OUT.name}`\n- Word document generated with python-docx.\n- Render/visual QA status: pending; LibreOffice is unavailable and Word reports product activation failure. Inspect in a licensed Word installation and update generated contents/page numbering before submission.\n- This file is an academic draft. Institutional facts, dates, stage details, screenshots, test evidence and supervisor-approved final content remain to be confirmed.\n'''
(TMP/'artifact.md').write_text(artifact,encoding='utf-8')
(TMP/'template-reference.sha256').write_text(sha+'  '+source.name+'\n',encoding='utf-8')
print(json.dumps({'output':str(OUT),'bytes':OUT.stat().st_size,'words':sum(len(x.text.split()) for x in doc.paragraphs),'tables':len(doc.tables),'diagrams':{k:str(v) for k,v in DIAGRAMS.items()},'reference_sha256':sha},ensure_ascii=False,indent=2))
