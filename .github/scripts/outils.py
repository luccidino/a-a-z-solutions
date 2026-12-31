import re, os
import json, datetime, pathlib
ROOT = str(pathlib.Path(__file__).resolve().parents[2]) + "/"
SITE = "https://a-a-z-solutions.fr"
tpl = open(ROOT + "gestion-locative/index.html").read()
HEADER = re.search(r"<header>.*?</header>", tpl, re.S).group(0)
HEADER = re.sub(r'\s*<div class="lsw".*?</div>', "", HEADER, flags=re.S)
if '/outils/' not in HEADER: HEADER = HEADER.replace('<a href="/#contact">Contact</a>', '<a href="/outils/">Outils gratuits</a>\n      <a href="/#contact">Contact</a>')
FOOTER = re.search(r"<footer>.*?</html>", tpl, re.S).group(0)
if '/outils/' not in FOOTER: FOOTER = FOOTER.replace('<a href="/mentions-legales.html">', '<a href="/outils/">Outils gratuits</a> · <a href="/mentions-legales.html">')
FAVICON = re.search(r'<link rel="icon"[^>]*>', tpl).group(0)
CSSV = re.search(r'/style\.css\?v=[^"]*', tpl).group(0)

DATA = json.load(open(ROOT + "outils/irl.json"))
IRL = {int(y): v for y, v in DATA["irl"].items() if int(y) >= 2019}
LY = max(IRL); LQ = len(IRL[LY]) - 1; LV = IRL[LY][LQ]
PV = IRL.get(LY - 1, [None] * 4)[LQ]
EV = (LV / PV - 1) * 100 if PV else 0
fr = lambda x: f"{x:.2f}".replace(".", ",")
QN = ["1er", "2e", "3e", "4e"][LQ]
LAB = f"{QN} trimestre {LY}"
NQ = (LQ + 1) % 4; NY = LY + (1 if LQ == 3 else 0)
NEXT = f"{['1er', '2e', '3e', '4e'][NQ]} trimestre {LY + (1 if NQ == 0 else 0)}"
NMONTH = ["avril", "juillet", "octobre", "janvier"][NQ]
NPUB = f"mi-{NMONTH} {LY + (1 if NQ in (0, 3) else 0)}"
MAJ = DATA.get("maj", "")

def head(path, title, desc, ld):
    url = SITE + path
    return f'''<!DOCTYPE html>
<html lang="fr">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{title}</title>
<meta name="description" content="{desc}">
{FAVICON}
<link rel="canonical" href="{url}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="A à Z Solutions">
<meta property="og:title" content="{title}">
<meta property="og:description" content="{desc}">
<meta property="og:url" content="{url}">
<meta property="og:locale" content="fr_FR">
<meta property="og:image" content="{SITE}/partage.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="{CSSV}">
<script type="application/ld+json">
{ld}
</script>
</head>
<body>
{HEADER}
<main>
'''

PROMO = '''
  <section class="block">
    <div class="wrap">
      <div class="contact">
        <h2>Tout ça automatiquement, chaque mois ?</h2>
        <p>A à Z gestion immobilière édite vos quittances à votre logo, calcule les révisions IRL tout seul et relance les impayés. Essai gratuit 30 jours, sur Windows et Mac.</p>
        <a class="btn btn-main" href="/gestion-locative/">Découvrir A à Z gestion immobilière →</a>
      </div>
    </div>
  </section>
</main>
'''

def faq_ld(name, path, desc, qa):
    import json
    return json.dumps({"@context": "https://schema.org", "@graph": [
        {"@type": "WebApplication", "name": name, "url": SITE + path, "description": desc,
         "applicationCategory": "BusinessApplication", "operatingSystem": "Tous (navigateur)",
         "inLanguage": "fr", "isAccessibleForFree": True,
         "offers": {"@type": "Offer", "price": "0", "priceCurrency": "EUR"},
         "publisher": {"@type": "Organization", "name": "A à Z Solutions", "url": SITE + "/"}},
        {"@type": "FAQPage", "mainEntity": [{"@type": "Question", "name": q,
            "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in qa]},
        {"@type": "BreadcrumbList", "itemListElement": [
            {"@type": "ListItem", "position": 1, "name": "Accueil", "item": SITE + "/"},
            {"@type": "ListItem", "position": 2, "name": "Outils gratuits", "item": SITE + "/outils/"},
            {"@type": "ListItem", "position": 3, "name": name, "item": SITE + path}]}]},
        ensure_ascii=False, indent=1)

def faq_html(qa):
    return "\n".join(f"      <details><summary>{q}</summary><p>{a}</p></details>" for q, a in qa)

# ---------------- Révision de loyer ----------------
P1 = "/outils/revision-loyer/"
T1 = f"Calcul de la révision de loyer avec l'IRL {LY} – gratuit | A à Z Solutions"
D1 = f"Calculez gratuitement la révision annuelle de votre loyer avec le dernier indice de référence des loyers (IRL) de l'INSEE : {fr(LV)} au {LAB}. Nouveau loyer, hausse en euros et courrier au locataire prêt à imprimer."
QA1 = [
 ("Comment se calcule la révision du loyer ?", "Nouveau loyer hors charges = loyer actuel hors charges × nouvel IRL ÷ IRL de référence. L'IRL de référence est celui du trimestre indiqué dans le bail, publié lors de la dernière révision (ou de la signature) ; le nouvel IRL est celui du même trimestre, un an plus tard."),
 ("Quel est le dernier IRL publié ?", f"Au {LAB}, l'IRL s'établit à {fr(LV)} en métropole ({'+' if EV>=0 else ''}{fr(EV)} % sur un an). La Corse et les départements d'outre-mer ont leurs propres indices. Le prochain indice, celui du {NEXT}, doit paraître vers la {NPUB}."),
 ("Le propriétaire peut-il toujours réviser le loyer ?", "Seulement si le bail contient une clause de révision. La révision se fait une fois par an, à la date prévue au bail (ou à sa date anniversaire). Le bailleur dispose d'un an pour la demander, et elle n'est pas rétroactive : il ne peut pas réclamer les mois passés."),
 ("Peut-on réviser le loyer d'un logement classé F ou G ?", "Non. Les loyers des logements classés F ou G au diagnostic de performance énergétique (DPE) ne peuvent plus être révisés, en métropole pour les baux signés ou renouvelés depuis le 24 août 2022."),
 ("Les charges sont-elles révisées avec l'IRL ?", "Non. L'IRL ne s'applique qu'au loyer hors charges. Les provisions sur charges sont ajustées séparément, lors de la régularisation annuelle des charges."),
]
opts_t = "".join(f'<option value="{i}"{" selected" if i==LQ else ""}>{i+1}{"er" if i==0 else "e"} trimestre</option>' for i in range(4))
years = sorted(IRL)
opts_y = lambda sel: "".join(f'<option{" selected" if y==sel else ""}>{y}</option>' for y in years)
table_rows = "".join(f"<tr><td>{y}</td>" + "".join(f"<td>{IRL[y][i]:.2f}".replace(".", ",") + "</td>" if i < len(IRL[y]) else "<td>—</td>" for i in range(4)) + "</tr>" for y in reversed(years))

page1 = head(P1, T1, D1, faq_ld("Calculateur de révision de loyer IRL", P1, D1, QA1)) + f'''  <div class="wrap">
    <nav class="crumb"><a href="/">Accueil</a> › <a href="/outils/">Outils gratuits</a> › Révision de loyer</nav>
    <div class="phero">
      <span class="tag">Gratuit · Sans inscription · IRL à jour ({LAB})</span>
      <h1>Calcul de la révision de loyer avec l'IRL</h1>
      <p class="intro">Indiquez votre loyer et le trimestre de référence de votre bail : le nouveau loyer est calculé avec les indices officiels de l'INSEE. Vous pouvez ensuite imprimer le courrier à envoyer à votre locataire.</p>
    </div>
  </div>

  <section class="block noprint">
    <div class="wrap tool">
      <form class="tform" id="f" onsubmit="return false">
        <label>Loyer actuel hors charges (€)<input id="loyer" type="number" min="0" step="0.01" inputmode="decimal" placeholder="ex. 750" value="750"></label>
        <label>Trimestre de référence du bail<select id="trim">{opts_t}</select></label>
        <label>Année de l'ancien indice<select id="y0">{opts_y(LY-1)}</select></label>
        <label>Année du nouvel indice<select id="y1">{opts_y(LY)}</select></label>
        <label>Ancien IRL (modifiable)<input id="irl0" type="number" step="0.01" inputmode="decimal"></label>
        <label>Nouvel IRL (modifiable)<input id="irl1" type="number" step="0.01" inputmode="decimal"></label>
        <p class="hint">Valeurs de la métropole remplies automatiquement. En Corse ou dans les DOM, saisissez vos indices à la main.</p>
      </form>
      <div class="result" id="res" aria-live="polite"></div>
    </div>
  </section>

  <section class="block noprint">
    <div class="wrap">
      <h2>Préparer le courrier au locataire</h2>
      <p>Facultatif : remplissez ces champs pour obtenir une lettre de révision prête à imprimer ou à enregistrer en PDF.</p>
      <form class="tform" onsubmit="return false">
        <label>Nom du bailleur<input id="bn" placeholder="ex. SCI Les Tilleuls"></label>
        <label>Adresse du bailleur<input id="ba" placeholder="ex. 12 rue des Lilas, 75011 Paris"></label>
        <label>Nom du locataire<input id="ln" placeholder="ex. M. Jean Martin"></label>
        <label>Adresse du logement<input id="la" placeholder="ex. 5 avenue de la Gare, 69003 Lyon"></label>
        <label>Date d'effet de la révision<input id="de" type="date"></label>
        <label>Ville (pour « Fait à »)<input id="vi" placeholder="ex. Paris"></label>
      </form>
      <div class="btns" style="margin-top:20px"><button class="btn btn-main" type="button" onclick="window.print()">🖨 Imprimer / enregistrer en PDF</button></div>
    </div>
  </section>

  <div class="wrap"><div class="paper" id="lettre"></div></div>

  <section class="block noprint">
    <div class="wrap">
      <h2>Indices de référence des loyers (métropole)</h2>
      <div class="tscroll"><table class="irl"><thead><tr><th>Année</th><th>T1</th><th>T2</th><th>T3</th><th>T4</th></tr></thead><tbody>{table_rows}</tbody></table></div>
      <p class="hint">Source : INSEE. Indices mis à jour automatiquement{(' le ' + MAJ) if MAJ else ''} ; dernier indice : {LAB} ({fr(LV)}). Prochain indice attendu vers la {NPUB}.</p>
    </div>
  </section>

  <section class="block faq noprint" id="faq">
    <div class="wrap">
      <h2>Questions fréquentes sur la révision du loyer</h2>
{faq_html(QA1)}
    </div>
  </section>
''' + PROMO.replace('<section class="block">', '<section class="block noprint">', 1) + '''
<script>
const IRL = ''' + str({y: v for y, v in IRL.items()}).replace("'", '"') + ''';
const $ = id => document.getElementById(id);
const eur = n => n.toLocaleString("fr-FR", {minimumFractionDigits:2, maximumFractionDigits:2}) + " €";
const fmt = n => n.toLocaleString("fr-FR", {minimumFractionDigits:2, maximumFractionDigits:2});
const T = ["1er","2e","3e","4e"];
function fill(){ const t=+$("trim").value; const a=IRL[$("y0").value], b=IRL[$("y1").value];
  $("irl0").value = a && a[t] ? a[t] : ""; $("irl1").value = b && b[t] ? b[t] : ""; calc(); }
function calc(){
  const L=parseFloat($("loyer").value), i0=parseFloat($("irl0").value), i1=parseFloat($("irl1").value), t=+$("trim").value;
  if(!(L>0 && i0>0 && i1>0)){ $("res").innerHTML = '<p class="warn">' + (!(i1>0) ? "L'indice du " + T[t] + " trimestre " + $("y1").value + " n'est pas encore publié : choisissez une autre année ou saisissez-le." : "Renseignez le loyer et les deux indices.") + '</p>'; $("lettre").innerHTML=""; return; }
  const N=Math.round(L*i1/i0*100)/100, d=N-L, p=(i1/i0-1)*100;
  $("res").innerHTML = `<div class="big">${eur(N)}<small>nouveau loyer hors charges / mois</small></div>
   <div class="kv"><span>Hausse mensuelle</span><b>${d>=0?"+":""}${eur(d)}</b></div>
   <div class="kv"><span>Hausse sur un an</span><b>${d>=0?"+":""}${eur(d*12)}</b></div>
   <div class="kv"><span>Variation</span><b>${p>=0?"+":""}${fmt(p)} %</b></div>
   <p class="formula">${fmt(L)} × ${fmt(i1)} ÷ ${fmt(i0)} = ${fmt(N)}</p>
   <p class="hint">Rappel : la révision n'est possible que si le bail la prévoit, et pas pour un logement classé F ou G au DPE.</p>`;
  lettre(L,N,i0,i1,t);
}
function v(id, def){ const x=$(id).value.trim(); return x ? x.replace(/[<>&]/g, c=>({"<":"&lt;",">":"&gt;","&":"&amp;"}[c])) : def; }
function lettre(L,N,i0,i1,t){
  const de=$("de").value ? new Date($("de").value).toLocaleDateString("fr-FR",{day:"numeric",month:"long",year:"numeric"}) : "[date d'effet]";
  const today=new Date().toLocaleDateString("fr-FR",{day:"numeric",month:"long",year:"numeric"});
  $("lettre").innerHTML = `<div class="from">${v("bn","[Nom du bailleur]")}<br>${v("ba","[Adresse du bailleur]")}</div>
  <div class="to">${v("ln","[Nom du locataire]")}<br>${v("la","[Adresse du logement]")}</div>
  <p class="date">Fait à ${v("vi","[ville]")}, le ${today}</p>
  <p><b>Objet : révision annuelle du loyer</b></p>
  <p>Madame, Monsieur,</p>
  <p>Conformément à la clause de révision prévue à votre bail pour le logement situé ${v("la","[adresse du logement]")}, votre loyer est révisé chaque année en fonction de l'indice de référence des loyers (IRL) publié par l'INSEE.</p>
  <p>L'indice de référence retenu est celui du ${T[t]} trimestre ${$("y0").value}, soit ${fmt(i0)}. Le nouvel indice du ${T[t]} trimestre ${$("y1").value} s'établit à ${fmt(i1)}.</p>
  <p>Votre loyer mensuel hors charges passe donc de ${eur(L)} à <b>${eur(N)}</b> (${fmt(L)} × ${fmt(i1)} ÷ ${fmt(i0)}), à compter du ${de}. Le montant des provisions pour charges reste inchangé.</p>
  <p>Je vous prie d'agréer, Madame, Monsieur, l'expression de mes salutations distinguées.</p>
  <p class="sign">${v("bn","[Nom du bailleur]")}<br><span>Signature</span></p>`;
}
["trim","y0","y1"].forEach(id=>$(id).addEventListener("change",fill));
["loyer","irl0","irl1","bn","ba","ln","la","de","vi"].forEach(id=>$(id).addEventListener("input",calc));
$("y0").addEventListener("change",()=>{ const y=+$("y0").value+1; if(IRL[y]) $("y1").value=y; fill(); });
fill();
</script>
''' + FOOTER

# ---------------- Quittance ----------------
P2 = "/outils/quittance-loyer/"
T2 = "Quittance de loyer gratuite en PDF – modèle à remplir en ligne | A à Z Solutions"
D2 = "Générez gratuitement une quittance de loyer conforme en PDF : bailleur, locataire, loyer, charges et période. Modèle prêt à imprimer, sans inscription, avec reçu en cas de paiement partiel."
QA2 = [
 ("Le propriétaire est-il obligé de fournir une quittance ?", "Oui, si le locataire la demande. La quittance doit être remise gratuitement et distinguer le loyer et les charges (article 21 de la loi du 6 juillet 1989). Elle peut être envoyée par e-mail si le locataire est d'accord."),
 ("Quelles mentions doit contenir une quittance de loyer ?", "Le nom et l'adresse du bailleur, le nom du locataire, l'adresse du logement, la période concernée, le détail du loyer hors charges et des charges, le montant total payé et la date du paiement, puis la signature du bailleur."),
 ("Que faire si le locataire n'a payé qu'une partie du loyer ?", "Il ne faut pas délivrer de quittance, qui atteste d'un paiement complet. On remet un reçu indiquant la somme versée. Ce générateur le fait automatiquement si vous cochez « paiement partiel »."),
 ("Mes informations sont-elles envoyées sur Internet ?", "Non. La quittance est préparée directement dans votre navigateur. Seules les coordonnées du bailleur peuvent être gardées sur votre appareil pour vous éviter de les ressaisir le mois suivant."),
 ("Comment enregistrer la quittance en PDF ?", "Cliquez sur « Imprimer / enregistrer en PDF », puis choisissez « Enregistrer au format PDF » comme imprimante (sur iPhone : partager, puis « Enregistrer dans Fichiers »)."),
]
mois = ["janvier","février","mars","avril","mai","juin","juillet","août","septembre","octobre","novembre","décembre"]
opts_m = "".join(f'<option value="{i}">{m}</option>' for i, m in enumerate(mois))
page2 = head(P2, T2, D2, faq_ld("Générateur de quittance de loyer", P2, D2, QA2)) + f'''  <div class="wrap">
    <nav class="crumb"><a href="/">Accueil</a> › <a href="/outils/">Outils gratuits</a> › Quittance de loyer</nav>
    <div class="phero">
      <span class="tag">Gratuit · Sans inscription · PDF prêt à imprimer</span>
      <h1>Quittance de loyer gratuite en PDF</h1>
      <p class="intro">Remplissez le formulaire : la quittance se crée en direct à droite. Imprimez-la ou enregistrez-la en PDF pour l'envoyer à votre locataire. Rien n'est envoyé sur Internet.</p>
    </div>
  </div>

  <section class="block">
    <div class="wrap tool q">
      <form class="tform noprint" onsubmit="return false">
        <h3>Bailleur</h3>
        <label>Nom ou société<input id="bn" placeholder="ex. SCI Les Tilleuls"></label>
        <label>Adresse<input id="ba" placeholder="ex. 12 rue des Lilas, 75011 Paris"></label>
        <h3>Locataire et logement</h3>
        <label>Nom du locataire<input id="ln" placeholder="ex. M. Jean Martin"></label>
        <label>Adresse du logement loué<input id="la" placeholder="ex. 5 avenue de la Gare, 69003 Lyon"></label>
        <h3>Paiement</h3>
        <label>Mois<select id="mo">{opts_m}</select></label>
        <label>Année<input id="an" type="number" min="2000" max="2100"></label>
        <label>Loyer hors charges (€)<input id="lo" type="number" min="0" step="0.01" inputmode="decimal" placeholder="ex. 750"></label>
        <label>Charges (€)<input id="ch" type="number" min="0" step="0.01" inputmode="decimal" placeholder="ex. 50"></label>
        <label>Date du paiement<input id="dp" type="date"></label>
        <label>Mode de paiement<select id="mp"><option>virement</option><option>prélèvement</option><option>chèque</option><option>espèces</option><option>autre</option></select></label>
        <label class="chk"><input id="pp" type="checkbox"> Paiement partiel</label>
        <label id="ppl" hidden>Montant réellement payé (€)<input id="pm" type="number" min="0" step="0.01" inputmode="decimal"></label>
        <label>Fait à (ville)<input id="vi" placeholder="ex. Paris"></label>
        <label class="chk"><input id="mem" type="checkbox" checked> Mémoriser le bailleur sur cet appareil</label>
        <div class="btns"><button class="btn btn-main" type="button" onclick="window.print()">🖨 Imprimer / enregistrer en PDF</button></div>
      </form>
      <div class="paper" id="doc"></div>
    </div>
  </section>

  <section class="block faq noprint" id="faq">
    <div class="wrap">
      <h2>Questions fréquentes sur la quittance de loyer</h2>
{faq_html(QA2)}
    </div>
  </section>
''' + PROMO.replace('<section class="block">', '<section class="block noprint">', 1) + '''
<script>
const $ = id => document.getElementById(id);
const M = ''' + str(mois).replace("'", '"') + ''';
const eur = n => (isFinite(n)?n:0).toLocaleString("fr-FR",{minimumFractionDigits:2,maximumFractionDigits:2}) + " €";
const v = (id, def) => { const x=$(id).value.trim(); return x ? x.replace(/[<>&]/g, c=>({"<":"&lt;",">":"&gt;","&":"&amp;"}[c])) : def; };
const fd = s => s ? new Date(s).toLocaleDateString("fr-FR",{day:"numeric",month:"long",year:"numeric"}) : "";
const now = new Date(); $("mo").value = now.getMonth(); $("an").value = now.getFullYear();
try { const s = JSON.parse(localStorage.getItem("aaz_quittance") || "{}"); ["bn","ba","ln","la","lo","ch","mp","vi"].forEach(k => { if (s[k]) $(k).value = s[k]; }); } catch(e) {}
function render(){
  const m=+$("mo").value, y=+$("an").value||now.getFullYear();
  const last=new Date(y,m+1,0).getDate();
  const lo=parseFloat($("lo").value)||0, ch=parseFloat($("ch").value)||0, tot=lo+ch;
  const part=$("pp").checked; $("ppl").hidden=!part;
  const paid = part ? (parseFloat($("pm").value)||0) : tot;
  const per = `du 1er ${M[m]} ${y} au ${last} ${M[m]} ${y}`;
  const dp = fd($("dp").value) || "[date du paiement]";
  const body = part
    ? `<p>Je soussigné(e) ${v("bn","[nom du bailleur]")}, propriétaire du logement désigné ci-dessus, déclare avoir reçu de ${v("ln","[nom du locataire]")} la somme de <b>${eur(paid)}</b>, le ${dp}, par ${$("mp").value}, en paiement partiel du loyer et des charges de la période ${per}, dont le montant total est de ${eur(tot)}.</p><p>Reste dû : <b>${eur(Math.max(tot-paid,0))}</b>. Ce reçu ne vaut pas quittance.</p>`
    : `<p>Je soussigné(e) ${v("bn","[nom du bailleur]")}, propriétaire du logement désigné ci-dessus, déclare avoir reçu de ${v("ln","[nom du locataire]")} la somme de <b>${eur(tot)}</b>, le ${dp}, par ${$("mp").value}, au titre du paiement du loyer et des charges pour la période ${per}, et lui en donne quittance, sous réserve de tous mes droits.</p>`;
  $("doc").innerHTML = `<h2 class="qt">${part ? "Reçu de paiement partiel" : "Quittance de loyer"}</h2>
   <p class="per">Période : ${M[m]} ${y}</p>
   <div class="two"><div><small>Bailleur</small><b>${v("bn","[Nom du bailleur]")}</b><br>${v("ba","[Adresse du bailleur]")}</div>
   <div><small>Locataire</small><b>${v("ln","[Nom du locataire]")}</b><br>${v("la","[Adresse du logement]")}</div></div>
   <p><small>Adresse du logement loué</small><br>${v("la","[Adresse du logement]")}</p>
   <table class="det"><tr><td>Loyer hors charges</td><td>${eur(lo)}</td></tr><tr><td>Provisions pour charges</td><td>${eur(ch)}</td></tr><tr class="t"><td>Total ${part ? "dû" : "payé"}</td><td>${eur(tot)}</td></tr>${part ? `<tr class="t"><td>Montant payé</td><td>${eur(paid)}</td></tr>` : ""}</table>
   ${body}
   <p class="date">Fait à ${v("vi","[ville]")}, le ${fd(new Date().toISOString().slice(0,10))}</p>
   <p class="sign">${v("bn","[Nom du bailleur]")}<br><span>Signature</span></p>
   <p class="legal">${part ? "" : "Cette quittance annule tous les reçus qui auraient pu être donnés pour acomptes versés pour la période en question. "}Document établi en application de l'article 21 de la loi n° 89-462 du 6 juillet 1989.</p>`;
  try { if ($("mem").checked) { const s={}; ["bn","ba","ln","la","lo","ch","mp","vi"].forEach(k=>s[k]=$(k).value); localStorage.setItem("aaz_quittance", JSON.stringify(s)); } else localStorage.removeItem("aaz_quittance"); } catch(e) {}
}
document.querySelectorAll(".tform input, .tform select").forEach(e => { e.addEventListener("input", render); e.addEventListener("change", render); });
render();
</script>
''' + FOOTER

# ---------------- Page Outils ----------------
P0 = "/outils/"
T0 = "Outils gratuits pour propriétaires bailleurs | A à Z Solutions"
D0 = "Outils gratuits en ligne pour propriétaires bailleurs : calcul de la révision de loyer avec l'IRL 2026 et générateur de quittance de loyer en PDF. Sans inscription."
import json
ld0 = json.dumps({"@context": "https://schema.org", "@type": "CollectionPage", "name": "Outils gratuits", "url": SITE + P0, "inLanguage": "fr", "description": D0}, ensure_ascii=False, indent=1)
page0 = head(P0, T0, D0, ld0) + f'''  <div class="wrap">
    <nav class="crumb"><a href="/">Accueil</a> › Outils gratuits</nav>
    <div class="phero">
      <span class="tag">Gratuits · Sans inscription · Directement dans le navigateur</span>
      <h1>Outils gratuits pour propriétaires bailleurs</h1>
      <p class="intro">Des outils simples pour gérer vos locations : calculez la révision de votre loyer et créez vos quittances en PDF, en quelques secondes.</p>
    </div>
    <div class="others" style="padding-bottom:60px">
      <a class="card" href="/outils/revision-loyer/"><h3>Révision de loyer (IRL)</h3><div class="sub">Calculateur</div><p>Nouveau loyer calculé avec le dernier indice de l'INSEE ({fr(LV)} au {LAB}), et courrier au locataire prêt à imprimer.</p><span class="more">Calculer →</span></a>
      <a class="card" href="/outils/quittance-loyer/"><h3>Quittance de loyer</h3><div class="sub">Générateur PDF</div><p>Quittance conforme à imprimer ou à envoyer par e-mail, avec reçu automatique en cas de paiement partiel.</p><span class="more">Créer une quittance →</span></a>
    </div>
  </div>
''' + PROMO + FOOTER

for p, h in [(P0, page0), (P1, page1), (P2, page2)]:
    os.makedirs(ROOT + p.strip("/"), exist_ok=True)
    open(ROOT + p.strip("/") + "/index.html", "w").write(h)
print("ok")
