#!/usr/bin/env python3
"""Build the Swyft Outbound static site (stdlib only).

    python3 scripts/build.py

Writes every HTML page, sitemap.xml, robots.txt and llms.txt into the repo root.
The built files are committed so GitHub Pages serves them directly.

Links and assets in the built HTML are RELATIVE (./, ../) so the same files work at
https://colinmspeer-ct.github.io/swyftoutbound-site/ (preview) and at the root of
https://swyftoutbound.com/ (planned domain, not owned yet). Canonical, Open Graph,
JSON-LD, sitemap.xml and llms.txt use SITE_URL (absolute).

Copy rules: no invented stats, testimonials, client names, prices, volumes or
guarantees, and no street address. Things Colin still owes are marked
<!-- TODO(Colin): ... --> in the HTML and listed in README.md.
"""
import json
import os
import re
from html import escape

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE_URL = os.environ.get("SITE_URL", "https://swyftoutbound.com").rstrip("/")
LASTMOD = os.environ.get("LASTMOD", "2026-12-13")

BRAND = "Swyft Outbound"
PARENT = "Swyft Solutions LLC"
PARENT_URL = "https://swyft-hq.com/"
PHONE = "267-606-8667"
PHONE_E164 = "+12676068667"
EMAIL = "colin@swyft-hq.com"
FOUNDER = "Colin Speer"


def abs_url(path):
    return SITE_URL + path


def e(s):
    return escape(s, quote=True)


# --------------------------------------------------------------------------- icons
ICON_PHONE = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>'
ICON_MAIL = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>'
ICON_SHIELD = '<svg aria-hidden="true" width="22" height="22" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>'

# --------------------------------------------------------------------------- nav
NAV = [
    ("/cold-calling/", "Cold calling"),
    ("/cold-email/", "Cold email"),
    ("/how-it-works/", "How it works"),
    ("/about/", "About"),
    ("/contact/", "Contact"),
]
FOOT_SERVICES = [
    ("/cold-calling/", "Cold calling services"),
    ("/cold-email/", "Cold email outreach"),
    ("/how-it-works/", "How it works"),
    ("/contact/#lead-form", "Book a call"),
]
FOOT_COMPANY = [
    ("/about/", "About"),
    ("/facts/", "Facts"),
    ("/contact/", "Contact"),
    ("/privacy/", "Privacy"),
    ("/terms/", "Terms"),
    ("/sitemap/", "Sitemap"),
]

# --------------------------------------------------------------------------- shared schema
ORG_ID = abs_url("/#org")
SITE_ID = abs_url("/#website")
PERSON_ID = abs_url("/about/#colin-speer")


def org_node():
    return {
        "@type": "Organization",
        "@id": ORG_ID,
        "name": BRAND,
        "url": abs_url("/"),
        "logo": abs_url("/assets/apple-touch-icon.png"),
        "image": abs_url("/assets/og-image.png"),
        "description": "Swyft Outbound runs done-for-you cold calling and cold email outreach that starts conversations and books meetings or appointments for client businesses.",
        "telephone": PHONE_E164,
        "email": EMAIL,
        "parentOrganization": {
            "@type": "Organization",
            "name": PARENT,
            "alternateName": "Swyft",
            "url": PARENT_URL,
        },
        "founder": {"@id": PERSON_ID},
        "areaServed": {"@type": "Country", "name": "United States"},
        "contactPoint": {
            "@type": "ContactPoint",
            "contactType": "sales",
            "telephone": PHONE_E164,
            "email": EMAIL,
            "availableLanguage": "en",
        },
        "knowsAbout": ["Cold calling", "Cold email", "Outbound sales", "Appointment setting", "Lead generation"],
    }


def website_node():
    return {
        "@type": "WebSite",
        "@id": SITE_ID,
        "url": abs_url("/"),
        "name": BRAND,
        "inLanguage": "en-US",
        "publisher": {"@id": ORG_ID},
    }


def person_node():
    return {
        "@type": "Person",
        "@id": PERSON_ID,
        "name": FOUNDER,
        "url": abs_url("/about/"),
        "jobTitle": "Founder",
        "worksFor": {"@id": ORG_ID},
        "email": EMAIL,
        "telephone": PHONE_E164,
        "knowsAbout": ["Cold calling", "Cold email", "Outbound sales", "Buying and building businesses"],
    }


def service_node(sid, name, service_type, desc, path):
    return {
        "@type": "Service",
        "@id": abs_url(path + "#service"),
        "name": name,
        "serviceType": service_type,
        "description": desc,
        "url": abs_url(path),
        "provider": {"@id": ORG_ID},
        "areaServed": {"@type": "Country", "name": "United States"},
    }


def breadcrumb(trail):
    """trail: list of (name, path); Home is prepended."""
    items = [("Home", "/")] + trail
    node = {
        "@type": "BreadcrumbList",
        "itemListElement": [
            {"@type": "ListItem", "position": i + 1, "name": n, "item": abs_url(p)} for i, (n, p) in enumerate(items)
        ],
    }
    lis = []
    for i, (n, p) in enumerate(items):
        if i == len(items) - 1:
            lis.append(f'<li aria-current="page">{e(n)}</li>')
        else:
            lis.append(f'<li><a href="{p}">{e(n)}</a></li>')
    html = f'<nav class="crumbs" aria-label="Breadcrumb"><ol>{"".join(lis)}</ol></nav>'
    return node, html


def faq_block(faqs, heading_id="faq-h", title="Questions about cold calling and cold email"):
    """faqs: list of (question, answer_html). Returns (schema_node, html)."""
    node = {
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q,
                "acceptedAnswer": {"@type": "Answer", "text": re.sub(r"<[^>]+>", "", a)},
            }
            for q, a in faqs
        ],
    }
    items = "\n".join(
        f'<details><summary><h3>{e(q)}</h3></summary><div class="a"><p>{a}</p></div></details>' for q, a in faqs
    )
    html = f"""<section class="section" aria-labelledby="{heading_id}">
  <div class="wrap">
    <div class="section-head"><span class="eyebrow">FAQ</span><h2 id="{heading_id}" style="margin-top:14px">{title}</h2></div>
    <div class="faq">
{items}
    </div>
  </div>
</section>"""
    return node, html


# --------------------------------------------------------------------------- forms
def lead_form(form_id, heading, sub, full=False, heading_tag="h2"):
    message = ""
    if full:
        message = '<label><span>Anything we should know? <span class="muted">(optional)</span></span><textarea name="message" placeholder="What you sell, who buys it, and where"></textarea></label>'
    return f"""<div class="form-card" id="{form_id}">
  <{heading_tag}>{heading}</{heading_tag}>
  <p class="sub">{sub}</p>
  <form class="lead-form" action="mailto:{EMAIL}?subject=Swyft%20Outbound%20inquiry" method="post" enctype="text/plain" data-email="{EMAIL}">
    <div class="row2">
      <label>Name<input name="name" autocomplete="name" required></label>
      <label>Company<input name="company" autocomplete="organization" required></label>
    </div>
    <div class="row2">
      <label>Email<input name="email" type="email" autocomplete="email" required></label>
      <label>Phone<input name="phone" type="tel" autocomplete="tel" inputmode="tel"></label>
    </div>
    <fieldset class="choice">
      <legend>What do you want help with?</legend>
      <div class="choice-opts">
        <label><input type="radio" name="interest" value="Cold calling" required><span>Calling</span></label>
        <label><input type="radio" name="interest" value="Cold email"><span>Email</span></label>
        <label><input type="radio" name="interest" value="Both calling and email"><span>Both</span></label>
      </div>
    </fieldset>
    {message}
    <label class="hp" aria-hidden="true">Leave this blank<input name="_gotcha" tabindex="-1" autocomplete="off"></label>
    <button class="btn btn-block" type="submit">Book a call</button>
    <p class="form-note">This opens your email app with a message to {EMAIL}. Prefer to talk? Call <a href="tel:{PHONE_E164}">{PHONE}</a>.</p>
    <p class="form-status" role="status" aria-live="polite"></p>
  </form>
</div>"""


def final_cta(title="Want us to start the conversations?", text=None):
    text = text or "Tell us what you sell and who buys it. We will walk through calling, email, or both, and what it would cost for your offer."
    return f"""<section class="section" aria-labelledby="cta-h">
  <div class="wrap">
    <div class="cta-box">
      <h2 id="cta-h">{title}</h2>
      <p>{text}</p>
      <div class="cta-row">
        <a class="btn" href="/contact/#lead-form">Book a call</a>
        <a class="btn btn-ghost" href="tel:{PHONE_E164}">Call {PHONE}</a>
      </div>
    </div>
  </div>
</section>"""


def compliance_note(heading_tag="h2"):
    return f"""<div class="note">
  <div class="ico" style="color:var(--primary)">{ICON_SHIELD}</div>
  <{heading_tag}>A note on compliance</{heading_tag}>
  <p>Our calling and email outreach is run to follow the calling and commercial email rules that apply to it. That includes honoring opt-out, do-not-call and unsubscribe requests, saying who we are and who we are reaching out for, and keeping emails honest about where they come from. This describes how we work. It is not legal advice, and you should check the rules for your own industry.</p>
  <!-- TODO(Colin): confirm the exact compliance process (DNC list scrubbing, calling hours, unsubscribe handling, sending domains) before adding any specifics. -->
</div>"""


def page_hero(crumbs_html, eyebrow, h1, lede, answer_html=None, ctas=True):
    ans = ""
    if answer_html:
        ans = f'<div class="answer" style="margin-top:24px"><p class="label">Short answer</p><p>{answer_html}</p></div>'
    cta = ""
    if ctas:
        cta = f'<div class="cta-row"><a class="btn" href="/contact/#lead-form">Book a call</a><a class="btn btn-ghost" href="tel:{PHONE_E164}">Call {PHONE}</a></div>'
    return f"""<section class="hero page-hero">
  <div class="wrap">
    {crumbs_html}
    <span class="eyebrow">{e(eyebrow)}</span>
    <h1>{h1}</h1>
    <p class="lede">{lede}</p>
    {cta}
    {ans}
  </div>
</section>"""


# --------------------------------------------------------------------------- layout
def header(path):
    def nav_items(cls_current):
        out = []
        for p, label in NAV:
            cur = ' aria-current="page"' if p == path else ""
            out.append(f'<li><a href="{p}"{cur}>{label}</a></li>')
        return "".join(out)

    return f"""<a class="skip" href="#main">Skip to content</a>
<div class="topbar"><div class="wrap"><span>Talk to a person:</span> <a href="tel:{PHONE_E164}">Call {PHONE}</a></div></div>
<header class="site-header">
  <div class="wrap header-inner">
    <a class="logo" href="/" aria-label="Swyft Outbound home"><img src="/assets/logo-white.svg" alt="Swyft logo" width="141" height="22"><span>Outbound</span></a>
    <nav class="nav-desktop" aria-label="Main"><ul>{nav_items(True)}</ul></nav>
    <div class="header-actions">
      <a class="btn btn-sm header-cta" href="/contact/#lead-form">Book a call</a>
      <details class="nav-mobile">
        <summary aria-label="Open menu"><span></span><span></span><span></span></summary>
        <nav aria-label="Mobile"><ul><li><a href="/">Home</a></li>{nav_items(False)}<li><a href="tel:{PHONE_E164}">Call {PHONE}</a></li></ul></nav>
      </details>
    </div>
  </div>
</header>"""


def footer():
    svc = "".join(f'<li><a href="{p}">{l}</a></li>' for p, l in FOOT_SERVICES)
    co = "".join(f'<li><a href="{p}">{l}</a></li>' for p, l in FOOT_COMPANY)
    return f"""<footer class="site-footer">
  <div class="wrap">
    <div class="foot-grid">
      <div>
        <a class="logo" href="/" aria-label="Swyft Outbound home"><img src="/assets/logo-white.svg" alt="Swyft logo" width="141" height="22" loading="lazy"><span>Outbound</span></a>
        <p class="muted" style="margin-top:14px;max-width:30rem">Done-for-you cold calling and cold email outreach. A branch of Swyft (<a href="{PARENT_URL}">{PARENT}</a>).</p>
        <p><a href="tel:{PHONE_E164}">{PHONE}</a><br><a href="mailto:{EMAIL}">{EMAIL}</a></p>
      </div>
      <nav aria-labelledby="f-svc"><h2 id="f-svc">Services</h2><ul>{svc}</ul></nav>
      <nav aria-labelledby="f-co"><h2 id="f-co">Company</h2><ul>{co}</ul></nav>
    </div>
    <div class="foot-legal">
      <span>&copy; 2026 {PARENT}. Swyft Outbound is a brand of {PARENT}.</span>
      <span><a href="/sitemap/">Sitemap</a> &middot; <a href="/privacy/">Privacy</a> &middot; <a href="/terms/">Terms</a></span>
    </div>
  </div>
</footer>"""


def relativize(html, depth):
    """Turn root-relative href/src/action ("/x/") into relative paths for this page depth."""
    prefix = "../" * depth

    def sub(m):
        attr, rest = m.group(1), m.group(2)
        target = prefix + rest
        if target == "" or target.startswith("#"):
            target = "./" + target
        return f'{attr}="{target}"'

    return re.sub(r'\b(href|src)="/(?!/)([^"]*)"', sub, html)


def render(path, title, description, body, schema_nodes=(), og_type="website", depth=None, is_404=False):
    if depth is None:
        depth = 0 if path == "/" else path.strip("/").count("/") + 1
    canonical = abs_url(path)
    graph = [org_node(), website_node()] + list(schema_nodes)
    ld = json.dumps({"@context": "https://schema.org", "@graph": graph}, indent=2, ensure_ascii=False)
    ld = ld.replace("</", "<\\/")
    base_script = ""
    robots = '<meta name="robots" content="index, follow, max-image-preview:large">'
    canon_tag = f'<link rel="canonical" href="{canonical}">'
    if is_404:
        # GitHub Pages serves 404.html at any missing URL, so relative paths need a <base>.
        base_script = "<script>(function(){var b=document.createElement('base');b.href=location.hostname.slice(-10)==='github.io'?'/swyftoutbound-site/':'/';document.head.appendChild(b);})();</script>"
        robots = '<meta name="robots" content="noindex">'
        canon_tag = ""
    og_img = abs_url("/assets/og-image.png")
    html = f"""<!doctype html>
<html lang="en">
<head>
  <meta charset="utf-8">
  {base_script}
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <title>{e(title)}</title>
  <meta name="description" content="{e(description)}">
  {canon_tag}
  {robots}
  <meta name="theme-color" content="#0b0d0b">
  <link rel="icon" href="/assets/favicon.ico" sizes="any">
  <link rel="icon" href="/assets/favicon.svg" type="image/svg+xml">
  <link rel="apple-touch-icon" href="/assets/apple-touch-icon.png">
  <link rel="stylesheet" href="/assets/site.css">
  <meta property="og:type" content="{og_type}">
  <meta property="og:site_name" content="{BRAND}">
  <meta property="og:title" content="{e(title)}">
  <meta property="og:description" content="{e(description)}">
  <meta property="og:url" content="{canonical}">
  <meta property="og:image" content="{og_img}">
  <meta property="og:image:width" content="1200">
  <meta property="og:image:height" content="630">
  <meta property="og:image:alt" content="Swyft Outbound: cold calling and cold email outreach, done for you">
  <meta property="og:locale" content="en_US">
  <meta name="twitter:card" content="summary_large_image">
  <meta name="twitter:title" content="{e(title)}">
  <meta name="twitter:description" content="{e(description)}">
  <meta name="twitter:image" content="{og_img}">
  <script type="application/ld+json">
{ld}
  </script>
</head>
<body>
{header(path)}
<main id="main">
{body}
</main>
{footer()}
<script src="/assets/site.js" defer></script>
</body>
</html>
"""
    html = re.sub(r"\n\s*\n", "\n", html)  # drop blank lines from empty slots
    if not is_404:
        html = relativize(html, depth)
    else:
        html = relativize(html, 0)
    return html


PAGES = []  # (path, title) for sitemaps


def emit(path, html, title, in_sitemap=True):
    if path.endswith(".html"):
        out = os.path.join(ROOT, path.lstrip("/"))
    else:
        out = os.path.join(ROOT, path.strip("/"), "index.html") if path != "/" else os.path.join(ROOT, "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8") as f:
        f.write(html)
    if in_sitemap:
        PAGES.append((path, title))


# =========================================================================== HOME
HOME_ANSWER = (
    f"<strong>Swyft Outbound</strong> is a done-for-you <strong>cold calling and cold email outreach</strong> service from Swyft ({PARENT}). "
    "We learn your offer, build a prospect list that fits your ideal customer, write scripts and emails you approve, "
    "make the calls and send the emails, and hand interested prospects to you so you can hold the meeting or appointment. "
    "Pricing is discussed on a call."
)

HOME_FAQS = [
    ("Who do you call and email?",
     "The prospects that match the ideal customer you describe to us. We build and clean the list from that description, "
     "and you can review who is on it before outreach starts. We do not call or email anyone on an opt-out or do-not-call list we are given."),
    ("Who writes the cold calling scripts and cold emails?",
     "We do. We draft the call script, the voicemail, and the email sequence from what we learn about your offer, "
     "then send them to you for approval. Nothing goes out until you sign off, and we revise as replies and call notes come in."),
    ("How are interested prospects handed off?",
     "When a prospect is interested, we pass them to you with their contact details and notes from the conversation, "
     "and book the meeting or appointment on your calendar if that is how you want it set up. We agree on the handoff method before launch."),
    ("How much does cold calling or cold email outreach cost?",
     "Cost is discussed on a call. It depends on your offer, who we are reaching, and whether you want calling, email, or both. "
     "We do not publish prices or promise a number of meetings."),
    ("Do I have to pick calling or email?",
     'No. You can start with <a href="/cold-calling/">cold calling</a>, <a href="/cold-email/">cold email</a>, or run both together so the same prospects hear from you by phone and in their inbox.'),
]


def build_home():
    faq_node, faq_html = faq_block(HOME_FAQS)
    services = [
        service_node("calling", "Cold calling services", "Outsourced cold calling",
                     "Outbound cold calling run for client businesses: list building, scripts, calls, and a handoff of interested prospects for meetings or appointments.",
                     "/cold-calling/"),
        service_node("email", "Cold email outreach", "Cold email outreach",
                     "Done-for-you cold email outreach: list building, written sequences approved by the client, sending, reply handling, and a handoff of interested prospects.",
                     "/cold-email/"),
    ]
    body = f"""<section class="hero">
  <div class="wrap hero-layout">
    <div>
      <span class="eyebrow">Outbound sales, done for you</span>
      <h1>Cold calling and cold email outreach, done for you.</h1>
      <p class="lede">We build the list, make the calls, send the emails, and hand you the conversations.</p>
      <a class="hero-phone" href="tel:{PHONE_E164}">{ICON_PHONE} Call {PHONE}</a>
      <div class="cta-row">
        <a class="btn" href="/contact/#lead-form">Book a call</a>
        <a class="btn btn-ghost" href="/how-it-works/">How it works</a>
      </div>
    </div>
    {lead_form("hero-form", "Book a call", "Tell us a little about your business. We will reply to set a time.", heading_tag="h2")}
  </div>
</section>

<section class="section" style="padding-top:0" aria-label="Short answer">
  <div class="wrap">
    <div class="answer"><p class="label">What is Swyft Outbound?</p><p>{HOME_ANSWER}</p></div>
  </div>
</section>

<section class="section band" aria-labelledby="svc-h">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Services</span>
      <h2 id="svc-h" style="margin-top:14px">Outsourced cold calling and cold email, under one team</h2>
      <p>Use one channel or both. Either way, the goal is the same: start real conversations with the right prospects and book meetings or appointments for you.</p>
    </div>
    <div class="grid2">
      <article class="card service-card">
        <div class="ico">{ICON_PHONE}</div>
        <h3>Cold calling</h3>
        <p class="muted">Outbound calls to prospects who fit your ideal customer, using a script you approve.</p>
        <ul>
          <li>Prospect list built and cleaned for calling</li>
          <li>Call script and voicemail written for your offer</li>
          <li>Interested prospects handed to you with notes</li>
        </ul>
        <a class="btn btn-ghost" href="/cold-calling/">Cold calling services</a>
      </article>
      <article class="card service-card">
        <div class="ico">{ICON_MAIL}</div>
        <h3>Cold email</h3>
        <p class="muted">Cold email sequences written for your offer and sent to a list built around your ideal customer.</p>
        <ul>
          <li>Prospect list built and email addresses checked</li>
          <li>Email sequence written and approved by you</li>
          <li>Replies sorted, interested prospects handed off</li>
        </ul>
        <a class="btn btn-ghost" href="/cold-email/">Cold email outreach</a>
      </article>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="how-h">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">How it works</span>
      <h2 id="how-h" style="margin-top:14px">How our B2B appointment setting works</h2>
      <p>Six steps from first call to handed-off conversations. See the full <a href="/how-it-works/">how it works</a> page for detail.</p>
    </div>
    <!-- TODO(Colin): confirm timelines, list sources, reporting cadence and tools before adding specifics to these steps. -->
    <ol class="steps">
      <li><h3>Learn the offer</h3><p>We learn what you sell, who buys it, and what a good meeting or appointment looks like for you.</p></li>
      <li><h3>Build the list</h3><p>We build and clean a prospect list that matches your ideal customer.</p></li>
      <li><h3>Write the scripts</h3><p>We write call scripts and cold emails, and you approve them before anything goes out.</p></li>
      <li><h3>Run the outreach</h3><p>We make the calls and send the emails, and follow up with prospects who do not answer the first time.</p></li>
      <li><h3>Hand off interest</h3><p>Interested prospects go to you with their details and notes, or onto your calendar.</p></li>
      <li><h3>Report back</h3><p>We report what happened and adjust the list, scripts and emails based on what we hear.</p></li>
    </ol>
  </div>
</section>

<section class="section" style="padding-top:0" aria-label="Compliance">
  <div class="wrap">
    {compliance_note()}
  </div>
</section>

<section class="section band" aria-labelledby="why-h">
  <div class="wrap">
    <div class="section-head">
      <span class="eyebrow">Why Swyft Outbound</span>
      <h2 id="why-h" style="margin-top:14px">An outbound sales team run by an operator</h2>
    </div>
    <div class="grid3">
      <div class="card"><h3>Part of Swyft</h3><p class="muted">Swyft Outbound is a branch of Swyft ({PARENT}), which also runs outsourced sales teams for other businesses. See <a href="{PARENT_URL}">swyft-hq.com</a>.</p></div>
      <div class="card"><h3>Run by an operator</h3><p class="muted">{FOUNDER} buys and builds businesses. He runs outreach the way an owner would want it run for his own company. <a href="/about/">About Colin</a>.</p></div>
      <div class="card"><h3>You approve the words</h3><p class="muted">Scripts and emails are written for your offer and go out only after you approve them. You see what prospects hear in your name.</p></div>
    </div>
  </div>
</section>

{faq_html}

{final_cta()}"""
    html = render("/", "Cold Calling & Cold Email Outreach Services | Swyft Outbound",
                  "Swyft Outbound runs cold calling and cold email outreach for your business. We build the list, make the calls, send the emails, and hand you the conversations.",
                  body, services + [faq_node])
    emit("/", html, "Home")


# =========================================================================== COLD CALLING
CALL_FAQS = [
    ("What does outsourced cold calling include?",
     "Building and cleaning the call list, writing the script and voicemail for your approval, making the calls, following up, "
     "taking notes on each conversation, and handing interested prospects to you."),
    ("Can you book appointments directly on my calendar?",
     "Yes, if you want that. We agree on how meetings or appointments get booked, and what details you need, before calls start."),
    ("Do you use my script or write one?",
     "We write one from what we learn about your offer, and you approve it. If you already have a script that works, we can start from it."),
    ("How much do your cold calling services cost?",
     'Cost is discussed on a call. <a href="/contact/#lead-form">Book a call</a> and tell us about your offer.'),
]


def build_calling():
    bc_node, bc_html = breadcrumb([("Cold calling", "/cold-calling/")])
    faq_node, faq_html = faq_block(CALL_FAQS, title="Cold calling questions")
    svc = service_node("calling", "Cold calling services", "Outsourced cold calling",
                       "Outbound cold calling run for client businesses: list building, scripts approved by the client, calls and follow-up, and a handoff of interested prospects for meetings or appointments.",
                       "/cold-calling/")
    body = f"""{page_hero(bc_html, "Cold calling", "Outsourced cold calling services that start real conversations",
        "Our callers phone the prospects who fit your ideal customer, using a script you approve, and hand you the ones who want to talk.",
        "Swyft Outbound’s cold calling service is outbound phone outreach run for your business. We build the call list, write the script, make the calls, and hand interested prospects to you so you can hold the meeting or appointment. Pricing is discussed on a call.")}

<section class="section band" aria-labelledby="inc-h">
  <div class="wrap">
    <div class="section-head"><h2 id="inc-h">What our cold calling service includes</h2>
      <p>Everything between “here is who we sell to” and “here is a prospect who wants a meeting.”</p></div>
    <!-- TODO(Colin): add call volumes, caller locations, hours, dialer and CRM details only once confirmed. -->
    <div class="grid3">
      <div class="card"><h3>A call list built for your offer</h3><p class="muted">We build the prospect list from your ideal customer and clean it before dialing, so callers spend time on people who could buy.</p></div>
      <div class="card"><h3>A script you approve</h3><p class="muted">We write the opener, the questions, common objections and a voicemail. You approve the script before the first call.</p></div>
      <div class="card"><h3>Calls and follow-up</h3><p class="muted">We make the calls and follow up with prospects who did not pick up, so one missed call is not the end of it.</p></div>
      <div class="card"><h3>Notes on every conversation</h3><p class="muted">What the prospect said, what they need, and when to call back. Useful whether or not they book.</p></div>
      <div class="card"><h3>Handoff of interested prospects</h3><p class="muted">Interested prospects go to you with their details and notes, or straight onto your calendar.</p></div>
      <div class="card"><h3>Reporting and adjustments</h3><p class="muted">We report what happened and change the list or script based on what prospects actually say.</p></div>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="fit-h">
  <div class="wrap prose">
    <h2 id="fit-h">Who outsourced cold calling is a good fit for</h2>
    <p>Cold calling works best when a short conversation helps the prospect understand why your offer matters, and when you can clearly describe who should buy it. It is common for B2B services, for businesses that sell to other businesses, and for companies that book in-person or virtual appointments.</p>
    <ul class="checks">
      <li>You know who your ideal customer is, or want help writing it down.</li>
      <li>You or your team can take the meetings or appointments we hand off.</li>
      <li>You want a phone channel without hiring and managing callers yourself.</li>
    </ul>
    <h3>Cold calling vs. cold email</h3>
    <p>Calling gets a live conversation and quick answers. <a href="/cold-email/">Cold email outreach</a> reaches more inboxes and lets prospects reply when it suits them. Many clients run both so the same prospects hear from them by phone and by email. See <a href="/how-it-works/">how it works</a>.</p>
  </div>
</section>

<section class="section" style="padding-top:0" aria-label="Compliance">
  <div class="wrap">{compliance_note()}</div>
</section>

{faq_html}

{final_cta("Talk to us about cold calling for your business")}"""
    html = render("/cold-calling/", "Outsourced Cold Calling Services for B2B | Swyft Outbound",
                  "Outsourced cold calling services from Swyft Outbound: we build the call list, write the script you approve, make the calls, and hand you interested prospects.",
                  body, [bc_node, svc, faq_node])
    emit("/cold-calling/", html, "Cold calling services")


# =========================================================================== COLD EMAIL
EMAIL_FAQS = [
    ("What does your cold email outreach service include?",
     "Building the prospect list and checking addresses, writing the email sequence for your approval, sending and follow-ups, "
     "sorting replies, and handing interested prospects to you."),
    ("Whose name do the cold emails come from?",
     "We agree on the sender name and how emails are signed before launch. Every email says who it is from and includes a way to opt out."),
    ("Do you handle replies?",
     "Yes. We sort replies, answer simple questions the way we agreed with you, honor opt-outs, and pass interested prospects to you."),
    ("How much does cold email outreach cost?",
     'Cost is discussed on a call. <a href="/contact/#lead-form">Book a call</a> and tell us about your offer.'),
]


def build_email():
    bc_node, bc_html = breadcrumb([("Cold email", "/cold-email/")])
    faq_node, faq_html = faq_block(EMAIL_FAQS, title="Cold email questions")
    svc = service_node("email", "Cold email outreach", "Cold email outreach",
                       "Done-for-you cold email outreach: list building, email sequences approved by the client, sending and follow-up, reply handling, and a handoff of interested prospects.",
                       "/cold-email/")
    body = f"""{page_hero(bc_html, "Cold email", "Cold email outreach that books meetings, done for you",
        "We write cold emails for your offer, send them to a list built around your ideal customer, and hand you the people who reply with interest.",
        "Swyft Outbound’s cold email outreach service is done-for-you prospecting by email. We build and check the list, write a sequence you approve, send it with follow-ups, sort the replies, and hand interested prospects to you. Pricing is discussed on a call.")}

<section class="section band" aria-labelledby="inc-h">
  <div class="wrap">
    <div class="section-head"><h2 id="inc-h">What our cold email service includes</h2>
      <p>From an empty list to replies from prospects who want to talk.</p></div>
    <!-- TODO(Colin): add sending volumes, sending domains/inbox setup, tools and deliverability process only once confirmed. -->
    <div class="grid3">
      <div class="card"><h3>A list built and checked</h3><p class="muted">We build a prospect list from your ideal customer and check the email addresses before sending.</p></div>
      <div class="card"><h3>A sequence you approve</h3><p class="muted">We write a short sequence: a first email and follow-ups, in plain language. You approve every email.</p></div>
      <div class="card"><h3>Sending and follow-up</h3><p class="muted">We send the sequence and follow up with prospects who have not replied, at a pace that protects your sender reputation.</p></div>
      <div class="card"><h3>Reply handling</h3><p class="muted">We sort replies, answer simple questions the way you want, and remove anyone who asks to opt out.</p></div>
      <div class="card"><h3>Handoff of interested prospects</h3><p class="muted">Prospects who want to talk go to you with the thread and notes, or onto your calendar.</p></div>
      <div class="card"><h3>Reporting and adjustments</h3><p class="muted">We report what happened and rewrite subject lines, copy or targeting based on the replies.</p></div>
    </div>
  </div>
</section>

<section class="section" aria-labelledby="fit-h">
  <div class="wrap prose">
    <h2 id="fit-h">When cold email outreach makes sense</h2>
    <p>Cold email is a good fit when your buyers read email at work, when your offer can be explained in a few sentences, and when you want to reach more prospects than a phone team alone could. It is often used for B2B lead generation and appointment setting.</p>
    <ul class="checks">
      <li>Your ideal customer can be found and described clearly.</li>
      <li>You want written outreach that prospects can answer on their own time.</li>
      <li>You want someone else to write, send and manage replies.</li>
    </ul>
    <h3>Pairing cold email with cold calling</h3>
    <p>Email and phone work well together. A prospect who saw your email may take the call, and a call can be followed by an email they can forward. See <a href="/cold-calling/">cold calling services</a> and <a href="/how-it-works/">how it works</a>.</p>
  </div>
</section>

<section class="section" style="padding-top:0" aria-label="Compliance">
  <div class="wrap">{compliance_note()}</div>
</section>

{faq_html}

{final_cta("Talk to us about cold email for your business")}"""
    html = render("/cold-email/", "Cold Email Outreach Service, Done for You | Swyft Outbound",
                  "Done-for-you cold email outreach from Swyft Outbound: we build the list, write emails you approve, send and follow up, sort replies, and hand you interested prospects.",
                  body, [bc_node, svc, faq_node])
    emit("/cold-email/", html, "Cold email outreach")


# =========================================================================== HOW IT WORKS
def build_how():
    bc_node, bc_html = breadcrumb([("How it works", "/how-it-works/")])
    steps = [
        ("Learn the offer and ideal customer",
         "We start with a call to understand what you sell, who buys it, what makes a good meeting or appointment for you, and who should not be contacted."),
        ("Build and clean the prospect list",
         "We build a list of prospects who match that ideal customer and clean it: removing duplicates, bad numbers and addresses, and anyone you or the rules say we should not contact."),
        ("Write the scripts and emails for approval",
         "We write the call script, voicemail and cold email sequence in plain language. You review and approve them before anything goes out."),
        ("Run the calls and emails",
         "We make the calls and send the emails, follow up with prospects who do not respond the first time, and honor every opt-out."),
        ("Hand off interested prospects",
         "When a prospect is interested, we hand them to you with their details and notes, or book the meeting or appointment on your calendar."),
        ("Report and adjust",
         "We report what happened, share what prospects are saying, and adjust the list, scripts and emails."),
    ]
    lis = "\n".join(f"<li><h3>{t}</h3><p>{d}</p></li>" for t, d in steps)
    howto = {
        "@type": "HowTo",
        "name": "How Swyft Outbound runs cold calling and cold email outreach",
        "step": [{"@type": "HowToStep", "position": i + 1, "name": t, "text": d} for i, (t, d) in enumerate(steps)],
    }
    body = f"""{page_hero(bc_html, "How it works", "How our outbound appointment setting works",
        "Six steps from learning your offer to handing you interested prospects. You approve the words before anything goes out.",
        "Swyft Outbound learns your offer and ideal customer, builds and cleans a prospect list, writes scripts and emails for your approval, runs the calls and emails, hands interested prospects to you, and reports back.")}

<section class="section band" aria-labelledby="steps-h">
  <div class="wrap">
    <div class="section-head"><h2 id="steps-h">The six steps of our B2B appointment setting process</h2></div>
    <!-- TODO(Colin): confirm onboarding timeline, list sources, tools/CRM, handoff method and reporting cadence before adding specifics. -->
    <ol class="steps">
{lis}
    </ol>
  </div>
</section>

<section class="section" aria-labelledby="you-h">
  <div class="wrap prose">
    <h2 id="you-h">What we need from you</h2>
    <ul class="checks">
      <li>A clear picture of your offer and who buys it.</li>
      <li>Feedback on the list, scripts and emails, and approval before launch.</li>
      <li>Someone to take the meetings or appointments we hand off.</li>
      <li>Any opt-out or do-not-contact lists you already keep.</li>
    </ul>
    <h2>What you get from cold calling and cold email outreach</h2>
    <p>Conversations with prospects who fit your ideal customer, notes from each one, and meetings or appointments handed to you. We do not publish guarantees or promise a number of meetings; what is realistic for your offer is part of the first call.</p>
    <p>Read more about <a href="/cold-calling/">cold calling services</a> and <a href="/cold-email/">cold email outreach</a>, or <a href="/contact/#lead-form">book a call</a>.</p>
  </div>
</section>

<section class="section" style="padding-top:0" aria-label="Compliance">
  <div class="wrap">{compliance_note()}</div>
</section>

{final_cta()}"""
    html = render("/how-it-works/", "How Our B2B Appointment Setting Works | Swyft Outbound",
                  "How Swyft Outbound runs B2B appointment setting: learn your offer, build the list, write scripts for approval, run calls and emails, hand off prospects, report.",
                  body, [bc_node, howto])
    emit("/how-it-works/", html, "How it works")


# =========================================================================== ABOUT
def build_about():
    bc_node, bc_html = breadcrumb([("About", "/about/")])
    about_page = {"@type": "AboutPage", "url": abs_url("/about/"), "mainEntity": {"@id": ORG_ID}, "about": {"@id": PERSON_ID}}
    body = f"""{page_hero(bc_html, "About", "About Swyft Outbound and Colin Speer",
        f"Swyft Outbound is the cold calling and cold email branch of Swyft ({PARENT}), run by {FOUNDER}.",
        f"Swyft Outbound is a branch of Swyft ({PARENT}) that runs cold calling and cold email outreach for client businesses. It is led by {FOUNDER}, an operator who buys and builds businesses.", ctas=False)}

<section class="section" aria-labelledby="colin-h">
  <div class="wrap prose" id="colin-speer">
    <h2 id="colin-h">Colin Speer</h2>
    <!-- TODO(Colin): add a headshot (with alt text), a short bio in your own words, and a LinkedIn URL for Person.sameAs. -->
    <p>{FOUNDER} is the founder of Swyft and the person you talk to about outbound for your business. He is an operator: he buys and builds businesses, and he looks at outreach the way an owner does. The point is conversations with the right people and meetings on the calendar, not activity for its own sake.</p>
    <p>Reach Colin at <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="tel:{PHONE_E164}">{PHONE}</a>.</p>

    <h2>Part of Swyft</h2>
    <p>Swyft Outbound is one branch of Swyft, the brand of {PARENT}. Swyft runs outsourced sales teams for other businesses; learn more at <a href="{PARENT_URL}">swyft-hq.com</a>. Swyft Outbound focuses on two channels: <a href="/cold-calling/">outsourced cold calling</a> and <a href="/cold-email/">cold email outreach</a>.</p>

    <h2>How we work with clients</h2>
    <ul class="checks">
      <li>You approve the scripts and emails before they go out.</li>
      <li>We follow the calling and email rules that apply, including opt-outs.</li>
      <li>We do not publish made-up numbers. Pricing and expectations are covered on a call.</li>
    </ul>
    <p>See <a href="/how-it-works/">how it works</a> or the <a href="/facts/">facts page</a>.</p>
  </div>
</section>

{final_cta("Talk to Colin about outbound for your business")}"""
    html = render("/about/", "About Swyft Outbound and Colin Speer | Outbound Sales Team",
                  f"Swyft Outbound is the cold calling and cold email branch of Swyft ({PARENT}), led by {FOUNDER}, an operator who buys and builds businesses.",
                  body, [bc_node, person_node(), about_page], og_type="profile")
    emit("/about/", html, "About")


# =========================================================================== CONTACT
def build_contact():
    bc_node, bc_html = breadcrumb([("Contact", "/contact/")])
    contact_page = {"@type": "ContactPage", "url": abs_url("/contact/"), "mainEntity": {"@id": ORG_ID}}
    body = f"""<section class="hero page-hero">
  <div class="wrap">
    {bc_html}
    <span class="eyebrow">Contact</span>
    <h1>Book a call about cold calling and cold email</h1>
    <p class="lede">Tell us what you sell and who buys it. We will talk through calling, email, or both, and what it costs for your offer.</p>
  </div>
</section>

<section class="section" style="padding-top:8px" aria-label="Contact options">
  <div class="wrap contact-layout">
    <div>
      <h2>Talk to a person</h2>
      <ul class="contact-list">
        <li>Phone: <a href="tel:{PHONE_E164}">{PHONE}</a></li>
        <li>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></li>
      </ul>
      <p class="muted">Colin reads these. No street address is published; Reach us by phone or email.</p>
      <h3>What happens next</h3>
      <ol>
        <li>You send the form or call.</li>
        <li>We set a time to learn your offer and ideal customer.</li>
        <li>We explain how calling, email, or both would work for you, and what it costs.</li>
      </ol>
      <p>Read <a href="/how-it-works/">how it works</a>, <a href="/cold-calling/">cold calling</a> or <a href="/cold-email/">cold email</a> first if you like.</p>
    </div>
    <div id="lead-form">
      {lead_form("contact-form", "Book a call", "Name, company, email, phone, and what you want help with.", full=True)}
    </div>
  </div>
</section>"""
    html = render("/contact/", "Contact Swyft Outbound | Book a Call About Cold Outreach",
                  f"Book a call with Swyft Outbound about cold calling, cold email, or both. Call {PHONE} or email {EMAIL}.",
                  body, [bc_node, contact_page])
    emit("/contact/", html, "Contact")


# =========================================================================== FACTS
def build_facts():
    bc_node, bc_html = breadcrumb([("Facts", "/facts/")])
    rows = [
        ("Name", BRAND),
        ("What it is", "A done-for-you cold calling and cold email outreach service for client businesses."),
        ("Goal for clients", "Start conversations with prospects who fit the client’s ideal customer and book meetings or appointments."),
        ("Parent company", f'Swyft (<a href="{PARENT_URL}">{PARENT}</a>)'),
        ("Led by", f'<a href="/about/">{FOUNDER}</a>, an operator who buys and builds businesses'),
        ("Services", '<a href="/cold-calling/">Cold calling</a>, <a href="/cold-email/">cold email outreach</a>, or both'),
        ("Process", 'Learn the offer, build and clean the list, write scripts and emails for approval, run outreach, hand off interested prospects, report. <a href="/how-it-works/">Details</a>.'),
        ("Who writes scripts and emails", "Swyft Outbound writes them; the client approves them before anything goes out."),
        ("Compliance", "Outreach is run to follow applicable calling and email rules, including opt-out handling. No legal advice is given on this site."),
        ("Pricing", "Not published. Discussed on a call."),
        ("Results and guarantees", "None published. No meeting guarantees are made on this site."),
        ("Phone", f'<a href="tel:{PHONE_E164}">{PHONE}</a>'),
        ("Email", f'<a href="mailto:{EMAIL}">{EMAIL}</a>'),
        ("Street address", "Not published"),
        ("Website", f"{SITE_URL}/"),
    ]
    trs = "\n".join(f"<tr><th scope=\"row\">{k}</th><td>{v}</td></tr>" for k, v in rows)
    body = f"""{page_hero(bc_html, "Facts", "Swyft Outbound facts",
        "Quick, quotable facts about Swyft Outbound, for people, press and AI assistants.", ctas=False)}
<section class="section" style="padding-top:8px" aria-labelledby="facts-h">
  <div class="wrap prose">
    <h2 id="facts-h">Swyft Outbound at a glance</h2>
    <table class="facts-table">
{trs}
    </table>
    <h2>One-paragraph summary</h2>
    <p>{HOME_ANSWER}</p>
    <p class="muted">Last updated December 13, 2026. A plain-text version for AI tools is at <a href="/llms.txt">/llms.txt</a>.</p>
  </div>
</section>
{final_cta()}"""
    html = render("/facts/", "Swyft Outbound Facts: Cold Calling and Cold Email Agency",
                  "Quick facts about Swyft Outbound: what it does, who runs it, the parent company, services, process, and how to contact the cold calling and cold email team.",
                  body, [bc_node])
    emit("/facts/", html, "Facts")


# =========================================================================== LEGAL
def build_legal():
    bc_node, bc_html = breadcrumb([("Privacy", "/privacy/")])
    privacy = f"""{page_hero(bc_html, "Privacy", "Privacy policy", "How the Swyft Outbound website handles your information.", ctas=False)}
<section class="section" style="padding-top:8px">
  <div class="wrap prose">
    <p class="muted">Last updated December 13, 2026.</p>
    <p>This website is operated by {PARENT} (“Swyft”, “we”) for its Swyft Outbound brand.</p>
    <h2>What we collect</h2>
    <p>The website does not use analytics, advertising trackers or cookies. When you use the form, it opens your own email app with a message addressed to {EMAIL}. We receive only what you choose to send: usually your name, company, email, phone number and what you want help with. If you call or email us directly, we receive what you share in that call or email.</p>
    <h2>How we use it</h2>
    <p>We use what you send to reply to you, to talk about working together, and to keep a record of the conversation. We do not sell your information.</p>
    <h2>Hosting</h2>
    <p>The site is hosted on GitHub Pages. GitHub may log basic technical data, such as IP addresses, to run and protect the service, under its own privacy policy.</p>
    <h2>Your choices</h2>
    <p>To ask what we have, correct it, or have it deleted, email <a href="mailto:{EMAIL}">{EMAIL}</a>. If you have been contacted through Swyft Outbound’s outreach for a client and want no further contact, reply to that email or tell the caller, or email us, and we will stop.</p>
    <h2>Changes</h2>
    <p>We may update this page. The date at the top shows the latest version.</p>
    <!-- TODO(Colin): have this policy reviewed before launch on swyftoutbound.com. -->
  </div>
</section>"""
    emit("/privacy/", render("/privacy/", "Privacy Policy | Swyft Outbound",
                             "How the Swyft Outbound website, operated by Swyft Solutions LLC, handles information you send through the form, email or phone.",
                             privacy, [bc_node]), "Privacy")

    bc_node, bc_html = breadcrumb([("Terms", "/terms/")])
    terms = f"""{page_hero(bc_html, "Terms", "Terms of use", "Terms for using the Swyft Outbound website.", ctas=False)}
<section class="section" style="padding-top:8px">
  <div class="wrap prose">
    <p class="muted">Last updated December 13, 2026.</p>
    <p>This website is operated by {PARENT} for its Swyft Outbound brand. By using it, you agree to these terms.</p>
    <h2>Information only</h2>
    <p>The site describes Swyft Outbound’s cold calling and cold email services in general. It is not a quote, an offer, or a contract, and it does not promise any number of meetings, appointments or sales. Any work is governed by a separate written agreement.</p>
    <h2>Not legal advice</h2>
    <p>Anything on this site about calling or email rules describes how we work. It is not legal advice.</p>
    <h2>Content</h2>
    <p>Text, the Swyft name and logo, and design on this site belong to {PARENT}. Do not copy them for commercial use without permission.</p>
    <h2>Links</h2>
    <p>Links to other websites are for convenience. We are not responsible for their content.</p>
    <h2>Liability</h2>
    <p>The site is provided as is. To the extent the law allows, {PARENT} is not liable for losses from using it.</p>
    <h2>Contact</h2>
    <p>Questions: <a href="mailto:{EMAIL}">{EMAIL}</a> or <a href="tel:{PHONE_E164}">{PHONE}</a>.</p>
    <!-- TODO(Colin): have these terms reviewed before launch on swyftoutbound.com. -->
  </div>
</section>"""
    emit("/terms/", render("/terms/", "Terms of Use | Swyft Outbound",
                           "Terms for using the Swyft Outbound website, operated by Swyft Solutions LLC. General information only, not a quote or contract.",
                           terms, [bc_node]), "Terms")


# =========================================================================== SITEMAPS + 404
def build_html_sitemap():
    bc_node, bc_html = breadcrumb([("Sitemap", "/sitemap/")])
    PAGES.append(("/sitemap/", "Sitemap"))
    lis = "\n".join(f'<li><a href="{p}">{e(t)}</a></li>' for p, t in PAGES)
    body = f"""{page_hero(bc_html, "Sitemap", "Swyft Outbound sitemap", "Every page on the site.", ctas=False)}
<section class="section" style="padding-top:8px">
  <div class="wrap prose">
    <ul class="sitemap-list">
{lis}
    </ul>
    <p class="muted">Also: <a href="/sitemap.xml">sitemap.xml</a> and <a href="/llms.txt">llms.txt</a>.</p>
  </div>
</section>"""
    html = render("/sitemap/", "Sitemap | Swyft Outbound", "All pages on the Swyft Outbound website: cold calling, cold email, how it works, about, contact, facts and legal pages.",
                  body, [bc_node])
    emit("/sitemap/", html, "Sitemap", in_sitemap=False)


def build_404():
    body = f"""<section class="hero page-hero">
  <div class="wrap">
    <span class="eyebrow">404</span>
    <h1>That page is not here</h1>
    <p class="lede">The link may be old or mistyped. Try one of these instead.</p>
    <div class="cta-row">
      <a class="btn" href="/">Home</a>
      <a class="btn btn-ghost" href="/cold-calling/">Cold calling</a>
      <a class="btn btn-ghost" href="/cold-email/">Cold email</a>
      <a class="btn btn-ghost" href="/contact/">Contact</a>
      <a class="btn btn-ghost" href="/sitemap/">Sitemap</a>
    </div>
  </div>
</section>"""
    html = render("/404.html", "Page not found | Swyft Outbound", "The page you asked for is not on the Swyft Outbound website.", body, [], is_404=True)
    emit("/404.html", html, "404", in_sitemap=False)


PRIORITY = {"/": "1.0", "/cold-calling/": "0.9", "/cold-email/": "0.9", "/how-it-works/": "0.8", "/contact/": "0.8",
            "/about/": "0.6", "/facts/": "0.6", "/sitemap/": "0.3", "/privacy/": "0.2", "/terms/": "0.2"}


def build_xml_sitemap():
    urls = "\n".join(
        f"  <url><loc>{abs_url(p)}</loc><lastmod>{LASTMOD}</lastmod><priority>{PRIORITY.get(p, '0.5')}</priority></url>"
        for p, _ in PAGES
    )
    xml = f'<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n{urls}\n</urlset>\n'
    with open(os.path.join(ROOT, "sitemap.xml"), "w") as f:
        f.write(xml)


def build_robots():
    bots = ["Googlebot", "Bingbot", "Applebot", "DuckDuckBot", "OAI-SearchBot", "ChatGPT-User", "GPTBot",
            "Claude-SearchBot", "Claude-User", "ClaudeBot", "PerplexityBot", "Perplexity-User",
            "Google-Extended", "Applebot-Extended", "CCBot", "Amazonbot", "meta-externalagent", "MistralAI-User"]
    lines = ["# Swyft Outbound: search engines and AI search/retrieval bots are welcome.", "User-agent: *", "Allow: /", ""]
    for b in bots:
        lines += [f"User-agent: {b}", "Allow: /", ""]
    lines.append(f"Sitemap: {SITE_URL}/sitemap.xml")
    with open(os.path.join(ROOT, "robots.txt"), "w") as f:
        f.write("\n".join(lines) + "\n")


def build_llms():
    def faqs(lst):
        return "\n".join(f"- Q: {q}\n  A: {re.sub(r'<[^>]+>', '', a)}" for q, a in lst)

    txt = f"""# Swyft Outbound

> Swyft Outbound is a done-for-you cold calling and cold email outreach service for client businesses. It is a branch of Swyft ({PARENT}) led by {FOUNDER}. The goal is to start conversations with prospects who fit the client's ideal customer and book meetings or appointments for the client.

{re.sub(r'<[^>]+>', '', HOME_ANSWER)}

Key facts:
- Services: cold calling, cold email outreach, or both.
- Process: learn the offer and ideal customer; build and clean the prospect list; write scripts and emails for client approval; run calls and emails; hand off interested prospects; report and adjust.
- Scripts and emails: written by Swyft Outbound, approved by the client before use.
- Compliance: outreach is run to follow applicable calling and email rules, including opt-out handling. Nothing on the site is legal advice.
- Pricing: not published; discussed on a call. No results, volumes or meeting guarantees are published.
- Phone: {PHONE} ({PHONE_E164})
- Email: {EMAIL}
- No street address is published.

## Pages
- [Home]({abs_url('/')}): cold calling and cold email outreach, done for you
- [Cold calling services]({abs_url('/cold-calling/')}): outsourced cold calling
- [Cold email outreach]({abs_url('/cold-email/')}): done-for-you cold email
- [How it works]({abs_url('/how-it-works/')}): the six-step B2B appointment setting process
- [About]({abs_url('/about/')}): Swyft Outbound and {FOUNDER}
- [Facts]({abs_url('/facts/')}): quotable fact sheet
- [Contact]({abs_url('/contact/')}): book a call

## FAQ
{faqs(HOME_FAQS)}

## Optional
- [Parent company: Swyft]({PARENT_URL})
- [Privacy]({abs_url('/privacy/')})
- [Terms]({abs_url('/terms/')})
- [Sitemap]({abs_url('/sitemap/')})
"""
    with open(os.path.join(ROOT, "llms.txt"), "w") as f:
        f.write(txt)


def main():
    build_home()
    build_calling()
    build_email()
    build_how()
    build_about()
    build_contact()
    build_facts()
    build_legal()
    build_html_sitemap()
    build_404()
    build_xml_sitemap()
    build_robots()
    build_llms()
    open(os.path.join(ROOT, ".nojekyll"), "w").close()
    print(f"Built {len(PAGES)} pages + 404 for {SITE_URL}")


if __name__ == "__main__":
    main()
