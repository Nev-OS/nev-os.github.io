#!/usr/bin/env python3
"""Build the static NevOS website. Python 3 standard library only."""
import json
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / "data/project.json").read_text())
SITE, GIT, MAIL = P["site"], P["github"], P["contact"]
pages = {}
nav = [("experience","Experience"), ("ecosystem","Ecosystem"), ("development","Development"), ("support","Support")]
# Section owner and a useful next step for every permanent URL.
routes = {
    "experience": ("", "Explore the planned apps", "/ecosystem/"),
    "ecosystem": ("", "See the release plan", "/development/#roadmap"),
    "development": ("", "Find ways to contribute", "/community/#contribute"),
    "support": ("", "Contact the project", "/community/#contact"),
    "docs": ("support", "Browse release information", "/download/"),
    "security": ("support", "Check release verification", "/download/#verify"),
    "infrastructure": ("development", "View mirror availability", "/download/#mirrors"),
    "download": ("", "Follow development on GitHub", GIT),
    "community": ("support", "Learn about NevOS", "/about/"),
    "about": ("experience", "Discuss a partnership", "/community/#partners"),
}

def trail(slug,title):
    parent = routes[slug][0]
    middle = f'<a href="/{parent}/">{dict(nav)[parent]}</a> / ' if parent else ''
    return f'<nav class="wrap trail" aria-label="Breadcrumb"><a href="/">Home</a> / {middle}<span aria-current="page">{e(title)}</span></nav>'

def onward(slug):
    _,label,url=routes[slug]
    return '<nav class="wrap onward" aria-label="Continue exploring">'+link(url,label,arrow="→")+link("#main","Back to top",arrow="↑")+'</nav>'

def logo():
    return '<a class="brand" href="/" aria-label="NevOS home"><img class="brand-dark" src="/assets/logo-horizon.svg" alt="NevOS" width="154" height="53"><img class="brand-light" src="/assets/logo-white.svg" alt="NevOS" width="154" height="53"></a>'

def link(path, text, cls="link", arrow="↗"):
    return f'<a class="{cls}" href="{e(path)}">{e(text)}' + (f' <span aria-hidden="true">{arrow}</span>' if arrow else '') + '</a>'

def btn(path, text, secondary=False, arrow="↗"):
    return link(path, text, "btn secondary" if secondary else "btn primary", arrow)

def state(text, kind="planned"):
    return f'<span class="state {kind}">{e(text)}</span>'

def header(active):
    items = "".join(f'<a href="/{slug}/"'+(' aria-current="page"' if slug==active else ' aria-current="location"' if slug==routes.get(active,('',))[0] else '')+f'>{name}</a>' for slug,name in nav)
    return f'''<a href="#main" class="skip">Skip to content</a>
<header class="site-header{' home-header' if active == '' else ''}"><div class="wrap header-row">
{logo()}<nav class="nav" id="primary-nav" aria-label="Main navigation">{items}</nav>
<div class="header-actions"><button class="theme-btn" type="button" data-theme-toggle aria-label="Switch to dark theme" title="Switch to dark theme">☾</button>
<a class="btn primary small-btn" href="/download/"{' aria-current="page"' if active=='download' else ''}>{'Download ↓' if P['releases'] else 'Releases'}</a>
<button class="menu-btn" type="button" data-menu-toggle aria-controls="primary-nav" aria-expanded="false" aria-label="Open menu">☰</button></div></div></header>'''

def footer():
    groups = [
        ("Explore",[("/experience/","Experience"),("/ecosystem/","Ecosystem"),("/about/","About NevOS"),("/download/","Download"),("/development/#roadmap","Roadmap")]),
        ("Resources",[("/support/","Support"),("/docs/","Documentation"),("/docs/#requirements","System requirements"),("/docs/#installation","Installation"),("/download/#notes","Release notes"),("/download/#verify","Verify downloads")]),
        ("Project",[("/community/","Community"),("/development/#contribute","Contribute"),("/community/#partners","Partners & sponsors"),("/community/#donate","Donate"),("mailto:"+MAIL,"Contact")]),
        ("Trust & infrastructure",[("/security/","Security"),("/security/#privacy","Privacy"),("/security/#licenses","Licenses"),("/infrastructure/","Infrastructure"),("/download/#mirrors","Mirror network"),("/infrastructure/#status","Service status")])
    ]
    cols = "".join('<div class="footcol"><strong>'+name+'</strong>'+''.join(f'<a href="{e(url)}">{e(label)}</a>' for url,label in entries)+'</div>' for name,entries in groups)
    return f'''<footer class="footer"><div class="wrap"><div class="footer-grid"><div class="footer-brand">{logo()}<p>Freedom you can trust.</p>{link(GIT,"NevOS on GitHub")}</div>{cols}</div><div class="footer-bottom"><span>© 2026 NevOS. An independent project founded by <a href="https://www.soroush-saki.com/">Soroush Saki</a>.</span><span>Project in development · <a href="/security/#privacy">Privacy</a></span></div></div></footer>'''

def page(slug, title, description, body):
    if slug:
        body = trail(slug,title) + body + onward(slug)
    canonical = SITE + ("/" + slug + "/" if slug else "/")
    headline = "NevOS — Freedom you can trust." if not slug else title + " — NevOS"
    doc = f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(headline)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#e8f0f5">
<link rel="canonical" href="{canonical}"><meta property="og:type" content="website"><meta property="og:title" content="{e(headline)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{canonical}"><meta property="og:image" content="{SITE}/assets/horizon-wallpaper.webp"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/assets/symbol-horizon.svg"><link rel="preload" as="font" href="/assets/dm-sans-regular.woff" type="font/woff" crossorigin><link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script>
</head><body>{header(slug)}<main id="main">{body}</main>{footer()}</body></html>'''
    location = ROOT / slug / "index.html"
    location.parent.mkdir(parents=True, exist_ok=True)
    location.write_text(doc)
    pages[slug] = canonical

def pagehero(label,title,desc,art=False,actions=""):
    return f'<section class="page-hero{" art" if art else ""}"><div class="wrap"><p class="eyebrow">{e(label)}</p><h1>{e(title)}</h1><p class="lead">{e(desc)}</p>{f"<div class=hero-links>{actions}</div>" if actions else ""}</div></section>'

def section(id,title,body):
    return f'<section id="{id}"><h2>{e(title)}</h2>{body}</section>'

def article(sections):
    return '<div class="content"><div class="wrap content-layout"><nav class="side-nav" aria-label="On this page"><strong>On this page</strong>' + "".join(f'<a href="#{sid}">{e(title)}</a>' for sid,title,_ in sections) + '</nav><div class="prose">' + "".join(section(*s) for s in sections) + '</div></div></div>'

def notice(text):
    return f'<aside class="notice">{text}</aside>'

def faq(items):
    return "".join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in items)

def values():
    return '''<div class="values">
<article class="value"><div class="value-kicker"><span class="small">Freedom</span></div><h3>Make it yours.</h3><p>Computing should belong to everyone. Our aim is a free operating system with no paid feature tiers, built to let you choose how you work.</p></article>
<article class="value"><div class="value-kicker"><span class="small">Trust</span></div><h3>Confidence, by design.</h3><p>Reliability, security and privacy are development priorities. We intend to earn trust with clear documentation, testing and verifiable releases.</p></article>
<article class="value"><div class="value-kicker"><span class="small">Simplicity</span></div><h3>Less between you and what matters.</h3><p>A clean, considered desktop direction, focused on useful defaults and a responsive experience without unnecessary complexity.</p></article></div>'''

def product(p):
    return f'<article class="card product-card"><p class="product-symbol">{e(p["area"])}</p><h3>{e(p["name"])}</h3><p>{e(p["description"])}</p>{state(p["state"])}</article>'

def roadmap(items):
    return '<ol class="timeline">' + ''.join(f'<li class="{"current" if r["state"]=="Current focus" else ""}"><span class="version">{e(r["version"])}</span><div><strong>{e(r["title"])}</strong><p>{e(r["description"])}</p>{state(r["state"],"pending" if r["state"]=="Current focus" else "planned")}</div></li>' for r in items) + '</ol>'

def cta(title,copy,actions):
    return f'<section class="cta"><div class="wrap"><h2>{e(title)}</h2><p>{e(copy)}</p><div class="cta-actions">{actions}</div></div></section>'

home=f'''<section class="home-hero hero" aria-labelledby="headline">
<div class="hero-image" aria-hidden="true"></div>
<div class="hero-copy"><h1 id="headline">Freedom you<br> can trust.</h1>
<p class="hero-sub">NevOS is an independent Linux desktop in development. Free to use, with the freedom to make it yours.</p>
<div class="hero-actions">{btn("#experience","Explore NevOS",arrow="↓")}</div></div></section>
<section class="section" id="experience"><div class="wrap">
<p class="eyebrow">The desktop experience</p>
<div class="intro-grid"><h2>Start simple.<br>Make it yours.</h2>
<div><p class="copy">Picture opening your laptop to a quiet workspace. The apps you use most are easy to reach. You can change the layout, choose your tools and keep the rest out of sight.</p>
<p>{link("/experience/","Explore our design goals",arrow="→")}</p></div></div>
{values()}</div></section>
<section class="band section"><div class="wrap intro-grid"><div><p class="eyebrow">Planned applications</p><h2>From phone<br>to desktop.</h2></div>
<div><p class="copy">Take a photo on your phone and bring it to your desktop. That’s one of the everyday tasks we want to simplify with Nev Connect, part of a family of apps planned for NevOS.</p>
<p>{link("/ecosystem/","Meet the planned apps",arrow="→")}</p></div></div></section>
<section class="section"><div class="wrap intro-grid"><div><p class="eyebrow">Development</p><h2>When can I try it?</h2></div>
<div><p class="copy">Our first milestone is an internal build that boots. Once a preview passes testing, we’ll publish the image, verification steps and known issues together. There’s no public download yet.</p>
<p>{btn("/development/#roadmap","View the roadmap",arrow="→")}</p></div></div></section>'''
page("", "Home", "NevOS is an independent Linux operating system project in development, built around freedom, trust and a considered experience.", home)

experience=f'''{pagehero("Experience","Your space. Your freedom.","A desktop direction inspired by the quiet confidence of nature — clean, approachable and yours to shape.",True,btn("/development/#roadmap","Follow the roadmap"))}
<section class="section"><div class="wrap"><div class="intro-grid"><div><p class="eyebrow">Experience goals</p><h2>Less noise.<br>More possibility.</h2></div><p class="copy">NevOS is designed around the person using it. We want an environment that feels considered and accessible without taking control away from you. These are design goals, not features of an available release.</p></div></div></section>
<section class="section compact band"><div class="wrap"><div class="section-head"><div><h2>What we are working toward.</h2><p class="copy">Each capability will be evaluated and documented as development progresses.</p></div></div><div class="grid">
{''.join(f'<article class="card"><h3>{e(title)}</h3><p>{e(desc)}</p>{state("Design goal")}</article>' for title,desc in [
("A considered desktop","A cohesive visual identity, straightforward navigation and useful defaults."),
("Responsive everyday use","Resource-conscious configuration and performance testing on realistic hardware."),
("Security and privacy","Reviewable configurations, trusted updates and clear controls."),
("Personal expression","A consistent light and dark visual language with room for customization."),
("Accessible computing","Keyboard access, readable interfaces and inclusive design as ongoing priorities."),
("A dependable foundation","A documented build process, deliberate release checks and clear known issues.")])}
</div></div></section>
<section class="section"><div class="wrap intro-grid"><div><p class="eyebrow" id="requirements">Compatibility</p><h2>Designed with real hardware in mind.</h2></div><div><p class="copy">Hardware requirements and performance figures will be published after testing. No minimum specification or performance guarantee has been established yet.</p><p style="margin-top:20px">{link("/docs/#requirements","Read system requirements")}</p></div></div></section>'''
page("experience","Experience","Explore the design goals, visual identity, accessibility and desktop experience of NevOS.",experience)

ecosystem=f'''{pagehero("Ecosystem","One home. More possibilities.","A family of planned applications built around the same philosophy: practical tools, thoughtful design and user freedom.",True)}
<section class="section compact"><div class="wrap"><div class="section-head"><div><h2>NevOS comes first.</h2><p class="copy">The operating system foundation is our priority. The applications below represent possible directions, not a feature list for the first release. Their scope and availability depend on development and testing.</p></div></div><div class="grid">{''.join(product(p) for p in P["ecosystem"])}</div></div></section>
'''
page("ecosystem","Ecosystem","Discover the planned NevOS family of applications and integrations.",ecosystem)

def release_contents():
    if not P["releases"]:
        return f'''<div class="release-card"><div class="release-info"><img class="release-icon" src="/assets/symbol-horizon.svg" alt=""><div>{state("Not yet available","pending")}<h3>First public preview</h3><p>No public installation image has been released. The first public download will appear here after build validation, release preparation and testing.</p></div></div>{btn("/development/#roadmap","Follow progress",True,arrow="→")}</div><p>We will publish the image architecture, size, checksums, digital signature, release notes, known issues and support information alongside each release.</p>'''
    return ''.join(f'<div class="release-card"><div><h3>{e(r["version"])}</h3><p>{e(r["architecture"])} · {e(r["size"])} · {e(r["channel"])}</p><p><strong>SHA256</strong> <code>{e(r["sha256"])}</code></p>{link(r["signature_url"],"Signature")} · {link(r["notes_url"],"Release notes")}</div>{btn(r["url"],"Download",arrow="↓")}</div>' for r in P["releases"])

def mirror_contents():
    if not P["mirrors"]:
        return notice(f'<p><strong>No NevOS ISO mirrors are active yet.</strong> The future download network will list verified mirrors only after they are configured and tested.</p><p>{link("/infrastructure/#distribution","Read our distribution approach")}</p>')
    rows=''.join(f'<tr><th scope="row">{e(m["name"])}</th><td>{e(m["region"])}</td><td>{e(m["status"])}</td><td>{link(m["url"],"Open mirror")}</td></tr>' for m in P["mirrors"])
    return '<div class="table-wrap"><table><thead><tr><th>Mirror</th><th>Region</th><th>Last reported status</th><th>Link</th></tr></thead><tbody>'+rows+'</tbody></table></div>'

download_sections=[
("latest","Latest release",release_contents()),
("requirements","Before downloading",'''<p>Supported processor architectures, minimum memory, disk space and firmware compatibility will be confirmed alongside the first public preview. We do not recommend installing experimental images on a primary system before their limitations are documented.</p>'''+link("/docs/#requirements","System requirements")),
("notes","Release notes",'''<p>There are no public release notes yet. Each release entry will include a dated change summary, supported hardware, known issues, test information and upgrade guidance where applicable.</p>'''+link("/development/#roadmap","Planned release milestones")),
("verify","Verify your download",'''<p>Official images will be accompanied by SHA256 checksums and a digital signature. Compare the checksum of your downloaded image with the official checksum, and verify signatures using the project's published key and fingerprint.</p>'''+notice("<p>The release signing key and verification instructions have not yet been published. Do not rely on an unofficial key or image claimed to be NevOS.</p>")),
("mirrors","Mirror network",mirror_contents()+'''<p>We intend to keep the website separate from large installation images and expand the mirror network when real demand and hosting agreements justify it. Mirror synchronization, health checks and possible torrent downloads are planned for later stages.</p>'''),
("archive","Version archive",'''<p>Previous public versions will be listed here as they become available. There are currently no archived public images.</p>'''+link("/development/#roadmap","Explore development")),
]
page("download","Download","Official NevOS release, download, verification, mirror and archive information. No public ISO is available yet.",pagehero("Download","Freedom is on the horizon.","The first public release is being prepared. Here you will find official installation images, release notes and verification information when they become available.",True)+article(download_sections))

docs_sections=[
("getting-started","Getting started",'''<p>NevOS is an independent distribution project in its early development stage. Follow the project, explore its design goals and wait for an official build before attempting installation. This documentation describes the current project direction and will expand with tested releases.</p>'''+notice("<p><strong>No public ISO is available.</strong> The following sections describe release preparation, not instructions for an existing NevOS image.</p>")),
("architecture","Technical architecture",'''<p>The selected technical direction starts with Debian 13 (Trixie), the Linux kernel, KDE Plasma 6 and Wayland. Qt 6 / QML, DEB packages and APT provide the foundation for project-specific desktop configuration and integration.</p><div class="flow" aria-label="System layers"><span>NevOS experience</span><b>→</b><span>KDE Plasma / Qt</span><b>→</b><span>Debian / Linux</span></div><p>Debian Live Build is the selected ISO build system. QEMU/KVM supports development and testing. Calamares is a proposed installer, not yet a confirmed implementation. The intention is a documented, repeatable build process; bit-for-bit reproducibility has not been demonstrated.</p><p>Learn about the upstream projects: <a href="https://www.debian.org/">Debian</a> · <a href="https://kde.org/plasma-desktop/">KDE Plasma</a> · <a href="https://www.kernel.org/">Linux kernel</a>.</p>'''),
("requirements","System requirements",'''<p>Minimum and recommended hardware will be published with measured compatibility results. </p><div class="table-wrap"><table><thead><tr><th scope="col">Component</th><th scope="col">Public requirement</th></tr></thead><tbody><tr><th scope="row">Processor and architecture</th><td>Pending validation</td></tr><tr><th scope="row">Memory</th><td>Pending validation</td></tr><tr><th scope="row">Storage</th><td>Pending validation</td></tr><tr><th scope="row">Graphics / firmware</th><td>Pending validation</td></tr><tr><th scope="row">Networking</th><td>Pending validation</td></tr></tbody></table></div>'''),
("installation","Installation guide",'''<p>A complete guide will cover obtaining an official image, verifying its integrity, creating installation media, booting on supported hardware and installing if the release includes a tested installer. Installation steps and partitioning guidance are not yet published.</p>'''+link("/download/","Official download information")),
("user-guide","User guide",'''<p>Planned documentation includes desktop navigation, personalization, software management, networking, accessibility, backup, updates and troubleshooting. Instructions will accompany tested features rather than anticipated interfaces.</p>'''),
("updates","Updates and upgrade guide",'''<p>NevOS will use the upstream package ecosystem as its base and introduce its own signed package repository when there is a real need to distribute project-specific packages. The upgrade workflow, supported channels, key-management policy and recovery instructions will be defined before public updates are offered.</p>'''+link("/development/#packages","Package repository information")),
("testing","Testing and compatibility",'''<p>Development testing will cover boot, installation if supported, network connectivity, desktop behavior, resource use, upgrades and recovery. Public test reports should distinguish tested results from configurations not yet verified.</p>'''+link("/development/#release-process","Release process")),
("developer-guide","Developer guide",'''<p>The engineering approach is to keep build definitions, configuration, integration code and actual changes in version control. As the build recipe and project code are prepared for publication, developer instructions will describe how to reproduce builds and contribute safely.</p>'''+link("/development/","Development overview")),
("faq","Frequently asked questions",faq([
("Is NevOS available to download?","Not yet. The first public ISO will appear on the official Download page after validation."),
("Will NevOS be free?","Yes. The aim is free access to the operating system and no paid feature tiers."),
("Is NevOS open source?","Open-source development is the goal. The project is preparing source publication and its component-specific licensing policy."),
("Can I install NevOS on my computer?","No supported hardware list or public installation instructions have been released yet."),
("Are the applications in the ecosystem included now?","They are planned directions. Their availability will be announced as real components are developed.")
])),
]
page("docs","Documentation","Technical architecture, getting started, setup, compatibility, updates and documentation for NevOS.",pagehero("Documentation","Find your way.","Technical foundations, system guidance and future documentation in one place.")+article(docs_sections))

dev_sections=[
("current","Current development",'''<p>The current focus is establishing the build foundation, the project identity and its public infrastructure. The development environment is prepared, but a first validated public ISO has not been released.</p>'''+link(GIT,"NevOS GitHub organization")),
("roadmap","Release roadmap",'''<p>These are proposed milestones, not commitments to specific dates. Each public release depends on its readiness, tests and documented limitations.</p>'''+roadmap(P["roadmap"])),
("architecture","Architecture and upstream",'''<p>Our engineering direction is to integrate a reliable Linux foundation with an independent NevOS experience. Upstream components retain their own licenses and identities. The architecture guide explains which components NevOS integrates.</p>'''+link("/docs/#architecture","View technical architecture")+'<p>'+link("/infrastructure/","Distribution infrastructure")+'</p>' ),
("source","Source code",'''<p>Project repositories are established on GitHub. Source publishing and contribution rules are being prepared. Public repositories will be linked through the organization as they are ready.</p>'''+link(GIT,"Explore GitHub")),
("release-process","Build and release process",'''<p>Our intended workflow connects versioned build definitions to tested release artifacts. Publication is a separate, reviewed step; a source change does not automatically imply a public release.</p><div class="flow" aria-label="Release workflow"><span>Code</span><b>→</b><span>Build</span><b>→</b><span>Test</span><b>→</b><span>Sign</span><b>→</b><span>Release</span></div><p>Each public version should have identified source, a manifest, checksums and signature, release notes, known issues and installation or usage guidance appropriate to that version.</p>'''),
("packages","Package repository",'''<p>No independent NevOS APT repository is public yet. When project-specific packages need to be distributed, a signed repository, trust instructions and validated update process will be provided here. Upstream package updates and NevOS packages will be managed as separate concerns.</p>'''+link("/infrastructure/#packages","Repository infrastructure")),
("contribute","Contribute",'''<p>As source becomes available, contributions will include documentation, testing, issue reports, upstream collaboration and patches. Until public contribution workflows are established, contact the project with ideas or relevant expertise.</p><p>Please use the official contact or report website-specific issues in the public website repository. Do not post passwords, private information or vulnerability details in public issues.</p>'''+link(GIT+"/nev-os.github.io/issues","Website issue tracker")+'<p>'+link("mailto:"+MAIL,"Contact the project")+'</p>'),
]
page("development","Development","NevOS development roadmap, source, release process, package repository and contribution information.",pagehero("Development","Built for the long run.","From a first bootable build to a dependable release: an open direction, deliberate milestones and transparent progress.",True,btn(GIT,"GitHub"))+article(dev_sections))

community_sections=[
("community","A community in the making",'''<p>NevOS is a young independent project. We welcome constructive feedback, future contributors and conversations with people who believe in freely accessible computing.</p>'''+link(GIT,"Follow the organization on GitHub")),
("contribute","Ways to participate",'''<p>Potential contributions include testing, documentation, accessibility feedback, translations and software development. Clear contribution guidelines will be made available as the relevant repositories and workflows are prepared.</p>'''+link("/development/#contribute","Contribution information")),
("partners","Partners and sponsors",'''<p>We are interested in working with upstream communities, universities, open-source infrastructure providers and organizations with aligned goals. No official partnerships or sponsorships are being claimed at this stage.</p><p>We welcome proposals for collaboration, hosting and infrastructure support.</p>'''+link("mailto:"+MAIL+"?subject=NevOS%20partnership","Discuss a partnership")),
("donate","Support NevOS",'''<p>Our philosophy is free access for everyone, without exclusive paid feature tiers. Voluntary support may help sustain the project in the future. No official donation channel is active yet; do not send funds to third parties claiming to represent NevOS.</p>'''),
("contact","Contact",f'''<p>For project inquiries, collaboration and general feedback, use the official email address.</p><div class="card"><h3>Project email</h3>{link("mailto:"+MAIL,MAIL)}<p>Security-sensitive reports should follow the guidance on the Security page.</p>{link("/security/#report","Report a vulnerability")}</div>'''),
]
page("community","Community","Ways to contribute to NevOS, discuss partnerships and contact the project.",pagehero("Community","Open to possibility.","A project shaped by curiosity, care and the freedom to participate.",True,btn("mailto:"+MAIL,"Get in touch"))+article(community_sections))

security_sections=[
("security","Security by design",'''<p>Security and reliability guide our development decisions. Project goals include trusted upstream updates, a reviewable system configuration, verifiable release images and documented security limitations. No security certification or independent audit is claimed.</p>'''),
("report","Report a vulnerability",f'''<p>If you identify a potential security problem in NevOS or its public infrastructure, contact <a href="mailto:{MAIL}?subject=NevOS%20security%20report">{MAIL}</a> with a brief description, affected component and reproduction information. Avoid public issue trackers for sensitive details. Do not send passwords, personal information or other secrets.</p>{notice("<p>This is the general project contact. A dedicated coordinated vulnerability disclosure process and encrypted reporting channel are planned; no response-time SLA is in place yet.</p>")}'''),
("advisories","Security advisories",'''<p>There are no public NevOS product security advisories published at this stage. This does not imply the absence of vulnerabilities. As supported releases become available, relevant advisories and remediation guidance will be published here.</p>'''),
("verification","Release integrity",'''<p>Public images should be distributed with SHA256 checksums, digital signatures and documented verification steps. Release fingerprints will be available from the official website once the signing process is established.</p>'''+link("/download/#verify","Verification guidance")),
("privacy","Privacy",'''<p>This website is designed as a static information site. It does not include website-controlled analytics, advertising trackers, accounts or tracking cookies. The light/dark appearance preference is stored locally in your browser. External links lead to third-party services with their own policies, and hosting or network providers may process connection-related information.</p><p>If you contact the project by email, your email provider and the project's email service process the message. Do not share unnecessary personal data. Product privacy details will be documented before public release; this statement does not describe the behavior of an unreleased operating system.</p>'''),
("licenses","Licenses and attribution",'''<p>NevOS is intended to be free and open source. The upstream system, desktop and bundled components retain their respective licenses and attribution requirements. Project-specific code and branding licensing decisions are being prepared; this page does not grant rights to all project assets.</p><p>This website uses the DM Sans typeface under its SIL Open Font License. <a href="/assets/OFL-DM-Sans.txt">Read the font license.</a></p>'''),
]
page("security","Trust & security","NevOS security goals, vulnerability reporting, release integrity, privacy and component licensing.",pagehero("Trust & security","Trust is earned.","Clear information about security goals, release integrity, privacy and responsible disclosure.")+article(security_sections))

infra_sections=[
("distribution","Distribution infrastructure",'''<p>The website presents release information and download links. Installation image storage and project package distribution are intended to be separate from the website. Upstream software will continue to rely on appropriate upstream infrastructure.</p><div class="flow" aria-label="Distribution model"><span>Validated release</span><b>→</b><span>ISO hosting</span><b>→</b><span>Users</span></div><p>Hosting providers will be evaluated after the first real ISO is built. No hosting sponsorship or university mirror agreement has been established.</p>'''),
("mirrors","Mirror network",'''<p>An initial trusted origin and backup are the starting point for public release. Additional mirrors, synchronization, integrity checks and regional availability will be evaluated when required.</p>'''+mirror_contents()),
("packages","Package repository",'''<p>A future NevOS package repository will distribute project-specific packages when needed. It will require signed metadata, an explicit trust configuration and a tested maintenance process. No public endpoint is currently available.</p>'''+link("/development/#packages","Package plans")),
("status","Service status",'''<p>This is a manual overview of project service availability, not a real-time uptime monitor. New services will be listed once they have been configured and tested.</p><div class="table-wrap"><table><thead><tr><th scope="col">Service</th><th scope="col">State</th></tr></thead><tbody><tr><th scope="row">Website</th><td>Published · manual status</td></tr><tr><th scope="row">GitHub organization</th><td>Established</td></tr><tr><th scope="row">ISO downloads</th><td>Not yet available</td></tr><tr><th scope="row">NevOS package repository</th><td>Planned</td></tr><tr><th scope="row">ISO mirrors</th><td>Planned</td></tr><tr><th scope="row">Live service monitoring</th><td>Not configured</td></tr></tbody></table></div>'''),
]
page("infrastructure","Infrastructure","NevOS distribution architecture, ISO hosting, mirror plans, package repository and manual service status.",pagehero("Infrastructure","A dependable path to you.","A straightforward approach to downloads, packages and infrastructure that can grow with the project.")+article(infra_sections))

about=f'''{pagehero("About NevOS","A new horizon.","Freedom and reliability belong together. NevOS is an independent Linux distribution project shaped around that idea.",True)}
<section class="section"><div class="wrap"><div class="intro-grid"><div><p class="eyebrow">Our mission</p><h2>Build trust.<br>Protect freedom.</h2></div><p class="copy">We believe technology should help people do what matters without taking away control or access. NevOS aims to create an approachable, consistent operating system with security, reliability, accessibility and free access at its heart. We aim to contribute back to the open-source communities that make it possible.</p></div></div></section>
<section class="section compact band"><div class="wrap intro-grid"><div><p class="eyebrow">Our identity</p><h2>Inspired by<br> the natural world.</h2></div><div><p class="copy">The swallow represents freedom and movement. Nev Horizon, our visual palette, reflects the quiet confidence of sky, water and distant mountains. The identity expresses the human experience we hope to build.</p><img src="/assets/symbol-horizon.svg" alt="The NevOS swallow symbol" width="110" height="110" style="margin-top:30px"></div></div></section>
<section class="section"><div class="wrap intro-grid"><div><h2>Independent.<br>Open in direction.</h2></div><div><p class="copy">NevOS was founded by Soroush Saki as an independent project. It is currently in development, with an aim to grow a sustainable open-source community around a genuine operating system and its future ecosystem.</p><p style="margin-top:23px">{link("https://www.soroush-saki.com/","Meet the founder")} · {link("/community/","Contact the project")}</p></div></div></section>'''
page("about","About","The mission, independent identity, swallow symbol and philosophy behind NevOS.",about)

support_topics = [
    ("Can I try NevOS?", "Check download availability and what to expect from the first preview.", "/download/#latest"),
    ("Will it run on my computer?", "Check the status of hardware testing and minimum requirements.", "/docs/#requirements"),
    ("How do I install or update?", "See which installation and upgrade instructions are available.", "/docs/#installation"),
    ("How do I verify a download?", "Find checksum and signature information for official images.", "/download/#verify"),
    ("Found a security issue?", "Report sensitive concerns privately to the project.", "/security/#report"),
    ("Want to help?", "Find ways to contribute, report website issues or discuss partnerships.", "/community/"),
]
support = pagehero("Support","How can we help?","Start with a question or browse the documentation.", actions=btn("/docs/","Browse documentation",arrow="→"))
support += '<section class="section compact"><div class="wrap grid two">' + ''.join(
    f'<a class="card card-link" href="{url}"><h3>{e(label)} <span aria-hidden="true">→</span></h3><p>{e(summary)}</p></a>'
    for label,summary,url in support_topics) + '</div></section>'
page("support","Support","Find NevOS documentation, hardware guidance, release information and contact options.",support)

notfound=f'''<section class="page-hero"><div class="wrap"><p class="eyebrow">Page not found</p><h1>Beyond the horizon.</h1><p class="lead">We couldn't find this page. Return home or explore the documentation.</p><div class="hero-links">{btn("/","Back to home")}{btn("/docs/","Documentation",True)}</div></div></section>'''
(ROOT/"404.html").write_text(f'<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="robots" content="noindex"><title>Page not found — NevOS</title><link rel="stylesheet" href="/assets/site.css"><link rel="icon" href="/assets/symbol-horizon.svg"><script defer src="/assets/site.js"></script></head><body>{header("404")}<main id="main">{notfound}</main>{footer()}</body></html>')
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{url}</loc></url>\n' for url in pages.values())+'</urlset>\n')
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"Built {len(pages)} pages and 404.")
