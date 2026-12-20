from pathlib import Path
from html import escape
from urllib.parse import urlparse, quote
import json, re, shutil, argparse
from datetime import date
ROOT=Path(__file__).resolve().parents[1]
config=json.loads((ROOT/'site-config.json').read_text())
parser=argparse.ArgumentParser()
parser.add_argument('--production',action='store_true',help='require complete approved legal and contact configuration')
args=parser.parse_args()
out=ROOT/'dist'
def text(v): return escape(str(v),quote=True)
def url(v):
    p=urlparse(v); return p.scheme=='https' and bool(p.netloc) and not p.username and not p.password
def email(v): return bool(re.fullmatch(r'[^\s@<>]+@[^\s@<>]+\.[^\s@<>]+',v))
for key in ('appStoreUrl','googlePlayUrl'):
    if config[key] and not url(config[key]): raise SystemExit(f'{key}: HTTPS required')
fields={'[LEGAL OPERATOR NAME]':'legalOperator','[PUBLIC BUSINESS ADDRESS]':'publicBusinessAddress','[PRIVACY CONTACT NAME OR ROLE]':'privacyContactRole','[MONITORED PRIVACY EMAIL]':'privacyEmail','[MONITORED SUPPORT EMAIL]':'supportEmail','[OPERATOR JURISDICTION]':'jurisdiction','[CONFIRMED MANAGED BACKUP AND LOG RETENTION PERIODS]':'managedBackupRetention','[CONFIRMED SUPPORT AND SECURITY LOG RETENTION SCHEDULE]':'supportRetention','[CONFIRM NONE OR LIST SPECIFIC AFFILIATES]':'affiliateDisclosure','[CONFIRMED DATABASE HOSTING REGION]':'databaseRegion'}
missing=[v for v in fields.values() if not config.get(v)]
if config.get('addressOmissionApproved') and not config.get('publicBusinessAddress'):
    missing.remove('publicBusinessAddress')
if not config.get('releaseDataFlowsVerified'): missing.append('releaseDataFlowsVerified')
if not config.get('effectiveDate'): missing.append('effectiveDate')
else:
    try: date.fromisoformat(config['effectiveDate'])
    except ValueError: raise SystemExit('effectiveDate: use YYYY-MM-DD')
for k in ['supportEmail','privacyEmail']:
    if config[k] and not email(config[k]): raise SystemExit(f'{k}: invalid email')
if args.production and (missing or not config['legalApproved']):
    raise SystemExit('Publication blocked: '+', '.join(missing+([] if config['legalApproved'] else ['legalApproved'])))
if args.production and config['domain']!='https://pepfit.app': raise SystemExit('Verify production domain')
if out.exists(): shutil.rmtree(out)
shutil.copytree(ROOT/'public',out)
live=bool(config['appStoreUrl'] or config['googlePlayUrl'])
approved=args.production and config['legalApproved']
brand='<a class="brand" href="/" aria-label="PepFit home"><img src="/images/icon-small.png" width="38" height="38" alt="">PepFit</a>'
nav=f'<a href="/#features">Features</a><a href="/#privacy-first">Privacy</a><a href="/support/">Support</a><a class="nav-cta" href="/#download">{ "Get the app" if live else "Explore PepFit"}</a>'
header=f'<a class="skip" href="#main">Skip to content</a><header class="header"><div class="wrap">{brand}<button class="menu-toggle" aria-controls="site-nav" aria-expanded="false">Menu</button><nav id="site-nav" aria-label="Primary navigation" data-open="false">{nav}</nav></div></header>'
footer=f'''<footer class="footer"><div class="wrap"><div class="footer-grid"><div>{brand}<p>Peptide, medication and wellness tracking by FrameMint.</p></div><div><h3>Product</h3><div class="footer-links"><a href="/#features">Features</a><a href="/#download">Availability</a><a href="/support/">Support</a></div></div><div><h3>Privacy &amp; legal</h3><div class="footer-links"><a href="/privacy/">Privacy Policy</a><a href="/terms/">Terms of Service</a><a href="/methodology/">Sources &amp; Methodology</a><a href="/ai-usage/">AI usage</a><a href="/medical-disclaimer/">Medical Disclaimer</a><a href="/consumer-health-privacy/">Consumer Health Data Privacy Policy</a><a href="/delete-account/">Delete account</a></div></div></div><div class="footer-bottom"><span>© 2026 {text(config["businessName"])} · PepFit</span><span>PepFit helps organize your records. It does not provide medical advice, diagnosis or treatment. Consult a qualified healthcare professional for treatment decisions.</span></div></div></footer>'''
def make(title,description,route,main):
    robots='' if approved and route!='/404/' else '<meta name="robots" content="noindex,nofollow">'
    canonical=config['domain'].rstrip('/')+(route)
    html=f'''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>{text(title)}</title><meta name="description" content="{text(description)}">{robots}<link rel="canonical" href="{text(canonical)}"><meta name="theme-color" content="#f7f7f7"><meta property="og:title" content="{text(title)}"><meta property="og:description" content="{text(description)}"><meta property="og:type" content="website"><meta property="og:url" content="{text(canonical)}"><meta name="twitter:card" content="summary"><meta property="og:image" content="{text(config['domain'])}/images/icon.png"><link rel="icon" href="/images/favicon.png"><link rel="apple-touch-icon" href="/images/icon-small.png"><link rel="stylesheet" href="/styles.css"><script src="/site.js" defer></script></head><body>{header}{main}{footer}</body></html>'''
    target=out/('index.html' if route=='/' else route.strip('/')+'/index.html')
    target.parent.mkdir(parents=True,exist_ok=True);target.write_text(html)
faq=[
("What is PepFit?","PepFit is a personal peptide and medication tracker for recording your schedules, dose history, vial inventory, nutrition, symptoms, lab values and progress. It also supports tracking prescribed GLP-1 medication."),
("Do I need an account?","No. Choose Continue as guest on the sign-in screen to use local tracking. Online services may require a verified account."),
("Does PepFit work offline?","Core tracking is designed to work locally. Account verification, online food lookups and other connected services may require internet access."),
("Does PepFit sell peptides?", "No. PepFit is a record-keeping app. It does not sell, supply or recommend peptides, GLP-1 medications or other compounds."),
("Does PepFit provide medical advice?","No. PepFit helps organize your own information. It is not intended to diagnose, prescribe or recommend treatment, or replace professional advice."),
("Can I import data from Apple Health or Health Connect?","PepFit does not currently integrate Apple Health or Health Connect. You can enter records manually."),
("Can I back up my records?", "Optional cloud backup and sync, where available, require a verified Pro account and your explicit consent. Original photos, lab reports, PDFs, thumbnails and AI chat archives are excluded. Selected meal or report images may be sent separately for AI analysis with consent; reviewed values may sync only if you enable backup. See the Privacy Policy for details."),
("What do the estimation graphs show?", "For supported routes, the app displays a model-derived estimate, not a measured blood concentration. Dashed rising guides in the nominal estimate are visual only. The Sources & Methodology page explains the assumptions and limitations."),
("What is PepFit Pro?", "Where offered through the app store, Pro adds AI chat about peptide and lab terms, AI meal photo estimates, AI lab report reading and optional cloud backup and sync. See the AI usage page for monthly allowances. Prices and availability are provided by the store."),
("How do I delete my account?",'Use Settings or our <a href="/delete-account/">external account-deletion page</a>. Deleting an online account does not automatically erase records stored locally on your device.')]
faq_html=''.join(f'<details><summary>{q}</summary><p>{a}</p></details>' for q,a in faq)
stores=''.join(f'<a class="btn btn-accent" href="{text(config[k])}">{label}</a>' for k,label in [('appStoreUrl','App Store'),('googlePlayUrl','Google Play')] if config[k])
availability='App available on the linked store(s).' if live else 'Contact us for iOS and Android availability.'
cloudnote='<p style="margin-top:18px">Optional structured cloud backup is off by default. Photos, documents, AI conversations and imported platform-health samples are excluded from synchronization.</p>' if config['cloudSyncAvailable'] else '<p style="margin-top:18px">Optional cloud synchronization, where available, requires a separate opt-in. Original photos and documents are not synchronized.</p>'
main=f'''<main id="main">
<section class="hero"><div class="wrap hero-inner"><div class="hero-copy"><h1>Peptides.<br><span>Tracked.</span></h1><p>A personal peptide and GLP-1 tracker. Organize your protocols, recorded doses, vial inventory, lab results and wellness in one place.</p><div class="actions"><a class="btn btn-primary" href="/#{"download" if live else "features"}">{"Get PepFit" if live else "Explore PepFit"}</a><a class="btn btn-outline" href="/#privacy-first">Privacy</a></div><p class="status">{availability}</p></div><div class="hero-mark"><img src="/images/vial.webp" width="520" height="910" alt="PepFit black glass vial with silver molecular emblem" fetchpriority="high"></div></div></section>
<section class="section features" id="features"><div class="wrap"><div class="intro"><h2>Your peptide journal.<br>Beyond the dose.</h2><p>Keep your medication records, daily wellness and personal progress together without juggling multiple apps.</p></div><div class="feature-grid">
<article class="feature"><h3>Peptides &amp; medication</h3><p>Organize your own peptide and medication records, including prescribed GLP-1 schedules.</p><ul><li>Protocol history and reminders</li><li>Recorded doses and vial inventory</li><li>Informational estimates for eligible protocols</li></ul></article>
<article class="feature"><h3>Daily wellness</h3><p>Build a journal around the parts of your day that matter to you.</p><ul><li>Nutrition and hydration</li><li>Activity and symptoms</li><li>Daily check-ins</li></ul></article>
<article class="feature"><h3>Progress</h3><p>Review your own records and see how they change over time.</p><ul><li>Weight and measurements</li><li>Lab and biomarker history</li><li>Personal progress journal</li></ul></article></div></div></section>
<section class="privacy" id="privacy-first"><div class="wrap"><div><h2>Personal health.<br>Personal data.</h2><p>Your ordinary tracking records stay on your device by default. Use core tracking as a guest, without creating an online account.</p>{cloudnote}<a class="text-link" href="/privacy/">Privacy Policy</a><br><a class="text-link" href="/consumer-health-privacy/">Consumer Health Data Privacy Policy</a></div><div class="privacy-details"><article class="privacy-item"><h3>Local-first tracking</h3><p>Record and review your routine on your device.</p></article><article class="privacy-item"><h3>Your choice to connect</h3><p>Optional online services have separate controls and permissions.</p></article><article class="privacy-item"><h3>Your records, your controls</h3><p>Manage local records, export options and account deletion in Settings.</p></article></div></div></section>
<section class="section" id="faq"><div class="wrap faq-wrap"><div><h2>Good to know.</h2><p>Answers about PepFit, your account and records.</p><a class="text-link" href="/support/">Visit support</a></div><div class="faq">{faq_html}</div></div></section>
<section class="download" id="download"><div class="wrap"><div><h2>Get PepFit.</h2><p>{availability}</p></div><div class="actions">{stores or '<a class="btn btn-primary" href="/support/">Contact support</a>'}</div></div></section></main>'''
make('PepFit — Peptide & Medication Tracker','PepFit is a personal peptide and GLP-1 medication tracker for iOS and Android. Organize protocols, dose records, vial inventory, wellness and lab records.','/',main)
contact=f'<a class="btn btn-accent" href="mailto:{text(config["supportEmail"])}?subject=PepFit%20support">Email support</a><p>{text(config["supportEmail"])}</p>' if config['supportEmail'] else '<p class="notice" role="status">Support contact is pending owner confirmation. This is an unpublished preview.</p>'
support=f'''<main id="main" class="support"><div class="wrap"><div class="support-heading"><h1>How can we help?</h1><p>Find answers about your PepFit account, records, privacy and app access.</p></div><div class="support-grid"><div class="support-panel"><h2>Contact support</h2><p>For help with your account or app, email our support team. Include your device and app version if possible. Do not send passwords, verification codes, medical records or photographs.</p>{contact}<h2 style="margin-top:32px">Privacy and account deletion</h2><p><a href="/privacy/">Privacy Policy</a><br><a href="/delete-account/">Delete your account externally</a><br><a href="/consumer-health-privacy/">Consumer health data rights</a><br><a href="/methodology/">Sources &amp; Methodology</a><br><a href="/medical-disclaimer/">Medical Disclaimer</a><br><a href="/terms/">Terms of Service</a></p><p>Support cannot provide medical advice or emergency assistance. For urgent medical needs, contact local emergency services or a qualified healthcare professional.</p></div><div class="support-panel"><h2>Frequently asked questions</h2><div class="faq">{faq_html}</div></div></div></div></main>'''
make('Support | PepFit','Help with PepFit accounts, records and privacy.','/support/',support)
legal_pages={'PepFit-Privacy-Policy.html':('/privacy/','Privacy Policy'),'PepFit-Terms-and-Conditions.html':('/terms/','Terms of Service'),'PepFit-Delete-Account.html':('/delete-account/','Delete Your PepFit Account'),'PepFit-Consumer-Health-Privacy.html':('/consumer-health-privacy/','Consumer Health Data Privacy Policy'),'PepFit-Sources-and-Methodology.html':('/methodology/','Sources & Methodology'),'PepFit-Medical-Disclaimer.html':('/medical-disclaimer/','Medical Disclaimer'),'PepFit-AI-Usage.html':('/ai-usage/','AI Usage')}
for filename,(route,title) in legal_pages.items():
    body=(ROOT/'src/legal'/filename).read_text().replace('<main>','<main id="main" class="legal">',1)
    body=re.sub(r'href="https://pepfit\.app(/(?:privacy|terms|delete-account|consumer-health-privacy|support))?/?"', lambda m: 'href="'+(m.group(1) or '/')+'"',body)
    for placeholder,key in fields.items():
        if config.get(key):
            val=text(config[key])
            if key in ('privacyEmail','supportEmail'): val=f'<a href="mailto:{val}{"?subject=PepFit%20account%20deletion" if route=="/delete-account/" else ""}">{val}</a>'
            body=body.replace(placeholder,val)
    if config.get('addressOmissionApproved') and not config.get('publicBusinessAddress'):
        # An omission must be expressly approved following the jurisdiction review.
        body=re.sub(r', (?:of )?<span class="placeholder">\[PUBLIC BUSINESS ADDRESS\]</span>', '', body)
    if route in ('/privacy/','/terms/','/consumer-health-privacy/'):
        if approved:
            notice=f'<p class="meta">Effective date: {text(config["effectiveDate"])}</p>'
        else:
            notice='<p class="meta">Review draft — not effective yet.</p>'
        body=re.sub(r'(</h1>)', lambda m: m.group(1)+notice, body, count=1)
    if approved:
        body=body.replace('The initial release is planned without', 'PepFit does not include')
        body=body.replace('The initial release does not', 'PepFit does not currently')
        body=body.replace('Preferences and any separate earlier development database are not affected by this reset.', 'Preferences and data outside the current database are not affected by this reset.')
        body=body.replace('Preferences and earlier development databases are retained;', 'Preferences and data outside the current database are retained;')
        if re.search(r'\[[A-Z][A-Z0-9 /,.&-]{3,100}\]',body): raise SystemExit(f'Unfilled legal placeholder in {filename}')
    make(f'{title} | PepFit',f'{title} for PepFit peptide, medication and wellness tracking.',route,body)
make('Page not found | PepFit','The requested page could not be found.','/404/','<main id="main" class="error-page"><div class="wrap"><h1>Page not found.</h1><p>The page may have moved or the address may be incorrect.</p><a class="btn btn-accent" href="/">Return home</a></div></main>')
shutil.copyfile(out/'404/index.html',out/'404.html')
(out/'robots.txt').write_text('User-agent: *\nAllow: /\nSitemap: https://pepfit.app/sitemap.xml\n' if approved else 'User-agent: *\nDisallow: /\n')
if approved: (out/'sitemap.xml').write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">'+''.join(f'<url><loc>{text(config["domain"]+r)}</loc></url>' for r in ['/','/support/',*[p[0] for p in legal_pages.values()]])+'</urlset>')
print(f'Built {out}: {"approved production" if approved else "private preview (noindex)"}')
