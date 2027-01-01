#!/usr/bin/env python3
"""Build NevOS's static website using only Python's standard library."""
import json
from pathlib import Path
from html import escape as e

ROOT = Path(__file__).resolve().parents[1]
P = json.loads((ROOT / "data/project.json").read_text())
SITE, GIT, MAIL = P["site"], P["github"], P["contact"]
pages = {}
nav = [("discover","Discover"), ("support","Support"), ("about","About")]
parents = {"docs":"support","security":"support","infrastructure":"support","development":"about","community":"about","experience":"discover","ecosystem":"discover"}
labels = {"discover":"Discover","support":"Support","about":"About"}
def link(path, text, cls="link", arrow="→"):
    return f'<a class="{cls}" href="{e(path)}">{e(text)}'+(f' <span aria-hidden="true">{arrow}</span>' if arrow else '')+'</a>'
def btn(path, text, secondary=False, arrow="→"):
    return link(path,text,"btn secondary" if secondary else "btn primary",arrow)
def state(text, kind="planned"):
    return f'<span class="state {kind}">{e(text)}</span>'
def logo():
    return '<a class="brand" href="/" aria-label="NevOS home"><img class="brand-dark" src="/assets/logo-horizon.svg" alt="NevOS" width="154" height="53"><img class="brand-light" src="/assets/logo-white.svg" alt="NevOS" width="154" height="53"></a>'
def header(active):
    items="".join(f'<a href="/{slug}/"'+(' aria-current="page"' if slug==active else ' aria-current="location"' if slug==parents.get(active) else '')+f'>{name}</a>' for slug,name in nav)
    return f'''<a href="#main" class="skip">Skip to content</a>
<header class="site-header"><div class="wrap header-row">{logo()}
<nav class="nav" id="primary-nav" aria-label="Main navigation">{items}</nav>
<div class="header-actions"><button class="theme-btn" type="button" data-theme-toggle aria-label="Switch appearance" title="Switch appearance"><span aria-hidden="true">☾</span></button>
<a class="btn primary small-btn" href="/download/"{' aria-current="page"' if active=='download' else ''}>Download <span aria-hidden="true">↓</span></a>
<button class="menu-btn" type="button" data-menu-toggle aria-controls="primary-nav" aria-expanded="false" aria-label="Open menu">☰</button></div></div></header>'''
def footer():
    groups=[
        ("Product",[("/discover/#experience","Experience"),("/discover/#trust","Security & privacy"),("/discover/#compatibility","Compatibility"),("/discover/#ecosystem","Nev ecosystem"),("/download/","Download")]),
        ("Resources",[("/support/","Support"),("/docs/","Documentation"),("/docs/#requirements","Requirements"),("/security/#report","Report a vulnerability"),("/download/#verify","Verify downloads")]),
        ("Project",[("/about/","About"),("/development/#roadmap","Roadmap"),("/development/","Development"),("/community/#contribute","Contribute"),("/community/#partners","Partners"),("/community/#donate","Support the project")]),
        ("Information",[("/security/#privacy","Privacy"),("/security/#licenses","Licenses & attribution"),("/infrastructure/","Infrastructure"),("/download/#mirrors","Mirrors"),("/infrastructure/#status","Service status"),("mailto:"+MAIL,"Contact")])
    ]
    cols="".join('<div class="footcol"><h2>'+name+'</h2>'+''.join(f'<a href="{e(url)}">{e(label)}</a>' for url,label in entries)+'</div>' for name,entries in groups)
    return f'''<footer class="footer"><div class="wrap"><div class="footer-grid"><div class="footer-brand">{logo()}<p>Freedom you can trust.</p>{link(GIT,"GitHub",arrow="↗")}</div>{cols}</div><div class="footer-bottom"><span>© 2027 NevOS · Founded by <a href="https://www.soroush-saki.com/">Soroush Saki</a></span><span><a href="/security/#privacy">Privacy</a> <span aria-hidden="true">·</span> <a href="/security/#licenses">Licenses</a></span></div></div></footer>'''
def trail(slug,title):
    if slug not in parents: return ""
    parent=parents[slug]
    return f'<nav class="wrap trail" aria-label="Breadcrumb"><a href="/">Home</a><span aria-hidden="true">/</span><a href="/{parent}/">{labels[parent]}</a><span aria-hidden="true">/</span><span aria-current="page">{e(title)}</span></nav>'
def document(slug,title,description,body,canonical=None,index=True):
    canonical=canonical or SITE+("/"+slug+"/" if slug else "/")
    headline="NevOS — Freedom you can trust." if not slug else f"{title} — NevOS"
    return f'''<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{e(headline)}</title><meta name="description" content="{e(description)}"><meta name="theme-color" content="#edf3f7">
{'<meta name="robots" content="noindex,follow">' if not index else ''}
<link rel="canonical" href="{e(canonical)}"><meta property="og:type" content="website"><meta property="og:title" content="{e(headline)}"><meta property="og:description" content="{e(description)}"><meta property="og:url" content="{e(canonical)}"><meta property="og:image" content="{SITE}/assets/horizon-wallpaper.webp"><meta name="twitter:card" content="summary_large_image">
<link rel="icon" type="image/svg+xml" href="/assets/symbol-horizon.svg"><link rel="preload" as="font" href="/assets/dm-sans-regular.woff" type="font/woff" crossorigin><link rel="stylesheet" href="/assets/site.css"><script defer src="/assets/site.js"></script>
</head><body>{header(slug)}<main id="main">{trail(slug,title)}{body}</main>{footer()}</body></html>'''
def page(slug,title,description,body,canonical=None,index=True):
    location=ROOT/slug/"index.html"
    location.parent.mkdir(parents=True, exist_ok=True)
    location.write_text(document(slug,title,description,body,canonical,index))
    if index: pages[slug]=SITE+("/"+slug+"/" if slug else "/")
def pagehero(label,title,desc,art=False,actions=""):
    return f'<section class="page-hero{" art" if art else ""}"><div class="wrap"><p class="kicker">{e(label)}</p><h1>{e(title)}</h1><p class="lead">{e(desc)}</p>{f"<div class=hero-links>{actions}</div>" if actions else ""}</div></section>'
def section(id,title,body):
    return f'<section id="{id}"><h2>{e(title)}</h2>{body}</section>'
def article(sections):
    return '<div class="content"><div class="wrap content-layout"><nav class="side-nav" aria-label="On this page"><strong>On this page</strong>'+''.join(f'<a href="#{sid}">{e(title)}</a>' for sid,title,_ in sections)+'</nav><div class="prose">'+''.join(section(*s) for s in sections)+'</div></div></div>'
def notice(text):
    return f'<aside class="notice">{text}</aside>'
def faq(items):
    return ''.join(f'<details><summary>{e(q)}</summary><p>{e(a)}</p></details>' for q,a in items)
def roadmap(items):
    return '<ol class="timeline">'+''.join(f'<li class="{"current" if r["state"]=="Current focus" else ""}"><span class="version">{e(r["version"])}</span><div><strong>{e(r["title"])}</strong><p>{e(r["description"])}</p>{state(r["state"],"pending" if r["state"]=="Current focus" else "planned")}</div></li>' for r in items)+'</ol>'
def photo(name,alt,cls="",priority=False):
    return f'<img class="photo {cls}" src="/assets/{name}.webp" alt="{e(alt)}" {"fetchpriority=high" if priority else "loading=lazy"} decoding="async" width="1600" height="900">'
def tile(href,title,copy):
    return f'<a class="topic" href="{e(href)}"><div><h3>{e(title)}</h3><p>{e(copy)}</p></div><span class="arrow" aria-hidden="true">→</span></a>'
def cta(title,copy,actions):
    return f'<section class="final-cta"><div class="wrap"><h2>{e(title)}</h2><p>{e(copy)}</p><div class="hero-links">{actions}</div></div></section>'
def chapters(items):
    return '<nav class="chapter-nav" aria-label="Explore this page"><div class="wrap">'+''.join(f'<a href="#{i}">{e(t)}</a>' for i,t in items)+'</div></nav>'

# Public entry points: product narrative, then four clear paths.
home=f'''<section class="home-hero" aria-labelledby="headline">
{photo("horizon-wallpaper","A swallow flying above a quiet mountain lake at dawn","hero-photo",True)}
<div class="wrap hero-inner"><div class="hero-copy"><h1 id="headline">Freedom you<br>can trust.</h1><p>An independent Linux desktop in development, with a commitment to free and open-source computing.</p><div class="hero-links">{btn("/discover/","Discover NevOS")}{link("/download/","Release information")}</div></div></div>
<div class="hero-bottom wrap"><a href="#experience" aria-label="Explore the desktop experience">Scroll to explore <span aria-hidden="true">↓</span></a></div></section>
<section id="experience" class="section">
<div class="wrap"><div class="intro-split"><h2>Beautifully simple.</h2><p>A thoughtful desktop, with a distinct visual identity and only what you need. Choose your own apps, keep your workspace familiar, and make room for the things that matter.</p></div>
<figure class="editorial-image">{photo("workspace","A quiet laptop workspace looking out onto a mountain lake")}</figure>
<div class="after-image"><p>Consistent by design. Flexible where it matters.</p>{link("/discover/#experience","Explore the experience")}</div></div></section>
<section class="section calm"><div class="wrap split-feature"><div class="split-copy"><h2>Power without waste.</h2><p>Our goal is a responsive, capable desktop that makes deliberate use of your hardware. Performance modes will let you choose the balance that works for you.</p>{link("/discover/#performance","Performance & efficiency")}</div>{photo("flow","A winding blue-green river flowing through a mountain valley","square-photo")}</div></section>
<section class="shadow-panel" aria-labelledby="trust-heading">
{photo("shadow","A dark swallow in flight over a lake at night","shadow-photo")}
<div class="wrap shadow-inner"><div><h2 id="trust-heading">Your data.<br>Your freedom.</h2><p>Privacy is a right. We are designing NevOS around user control, a dependable foundation and optional advanced privacy tools.</p>{link("/discover/#trust","Explore trust & privacy","light-link")}</div></div></section>
<section class="section"><div class="wrap"><div class="intro-split"><h2>One OS.<br>More possibilities.</h2><p>Bring your favorite tools and devices into one familiar experience. Our plans include compatible Windows and Android apps, a local assistant, and seamless device connectivity.</p></div><div class="feature-links">
{tile("/discover/#compatibility","Work across platforms","Explore our planned Windows and Android compatibility.")}
{tile("/discover/#nevai","Meet NevAI","A small, offline assistant for everyday system tasks.")}
{tile("/discover/#connect","Nev Connect","Keep your phone and desktop connected.")}</div></div></section>
<section class="journey-panel"><div class="wrap journey-copy"><div><h2>Every journey has<br>a beginning.</h2><p>NevOS is still taking shape. We are preparing the foundation for a tested public preview; no installation image is available yet.</p><div class="hero-links">{btn("/download/","Release information")}{link("/about/#progress","Follow our progress")}</div></div></div>{photo("flight","Swallows soaring over an open coastal horizon at dawn","journey-photo")}</section>'''
page("","Home","NevOS is an independent Linux desktop project in development, built around freedom, trust and a considered experience.",home)

discover=f'''<section class="discover-hero"><div class="wrap intro-split"><h1>A different kind<br>of desktop.</h1><div><p class="lead">A considered experience, built around people rather than technical complexity.</p><p class="status-text">NevOS is in development. The capabilities below describe our product goals, not a released system.</p></div></div><div class="wrap discover-hero-image">{photo("workspace","A light-filled, uncluttered workspace overlooking nature","",True)}</div></section>
{chapters([("experience","Experience"),("trust","Trust & freedom"),("compatibility","Compatibility"),("ecosystem","Nev ecosystem")])}
<section id="experience" class="section"><div class="wrap"><div class="intro-split"><h2>Thoughtful by design.</h2><p>A recognizably NevOS desktop. Carefully chosen defaults keep the experience clean and consistent, while essential settings and advanced controls remain available.</p></div>
<div class="text-columns"><article><h3>A familiar place to work.</h3><p>Light and dark appearance, a coherent visual language, useful settings and a workspace that does not need constant rearranging.</p></article><article><h3>Choose what belongs.</h3><p>Essential system tools first. Install the apps you want, whether they are part of the Nev family or third-party software.</p></article><article><h3>Designed for everyone.</h3><p>Readable text, keyboard navigation, contrast and reduced motion are accessibility goals. We aim to support local languages and right-to-left text.</p></article></div></div></section>
<section id="performance" class="section calm"><div class="wrap split-feature"><div class="split-copy"><h2>Power without waste.</h2><p>Efficiency is not a substitute for capability. We aim to reduce unnecessary background activity and make good use of available hardware without compromising quality.</p><div class="mode-list"><div><strong>Performance</strong><span>Prioritize responsiveness and throughput.</span></div><div><strong>Balanced</strong><span>Everyday work and resource efficiency.</span></div><div><strong>Efficiency</strong><span>Reduce avoidable power and resource use.</span></div></div><p class="small">Proposed modes. Hardware support, defaults and measured results will be validated before release.</p></div>{photo("flow","River flowing between green mountains","square-photo")}</div></section>
<section id="trust" class="section"><div class="wrap"><div class="intro-split"><h2>Trust is earned.</h2><p>Control over your device and your data should never be a paid feature. Security, privacy and reliability guide the way we are building NevOS.</p></div><div class="text-columns"><article><h3>Protect what matters.</h3><p>Reviewable configurations, trusted updates and encryption options. We aim to limit unnecessary services without compromising essential protections.</p></article><article><h3>Your information is yours.</h3><p>No mandatory cloud account or behavioral tracking by NevOS. Diagnostics and optional network features should be transparent and under your control.</p></article><article><h3>Recover with confidence.</h3><p>Planned system restore points and separate encrypted personal backups, with clear guidance and tested recovery paths.</p></article></div><div class="text-links">{link("/security/","Security & transparency")}{link("/docs/#recovery","Recovery & backup")}</div></div></section>
<section id="shadow" class="shadow-panel">{photo("shadow","A dark swallow flying through a still night sky","shadow-photo")}<div class="wrap shadow-inner"><div><p class="feature-label">Nev Shadow · concept</p><h2>More privacy.<br>Less exposure.</h2><p>An optional privacy mode, planned around the free Tor network and a private browsing experience. One clear control, no paid subscription.</p><p class="small">System-wide protection requires independent testing. No privacy tool can guarantee complete anonymity.</p>{link("/security/#privacy","Learn about our privacy principles","light-link")}</div></div></section>
<section id="compatibility" class="section"><div class="wrap"><div class="intro-split"><h2>Keep the tools<br>you know.</h2><p>We want switching to NevOS to feel less limiting. Native Linux apps remain at the center, with planned compatibility for selected Windows and Android applications.</p></div><div class="platforms"><article><div class="platform-mark">Linux</div><h3>Native applications</h3><p>Use compatible Linux software, package tools and your preferred alternatives.</p></article><article><div class="platform-mark">Windows</div><h3>Windows applications</h3><p>Wine is the current compatibility candidate for selected .exe and .msi programs.</p></article><article><div class="platform-mark">Android</div><h3>Android applications</h3><p>Waydroid is a candidate for running compatible Android apps on the desktop, with setup only when needed.</p></article></div><p class="subtle-note">Compatibility will vary by application and hardware. Not every Windows or Android app will work; unsupported services and permissions will be documented.</p></div></section>
<section id="ecosystem" class="section calm"><div class="wrap"><div class="intro-split"><h2>Made to work<br>together.</h2><p>Our planned family of tools shares a common experience. Use the ones you need; the rest are always your choice.</p></div>
<div class="ai-feature" id="nevai"><div class="split-copy"><h3>NevAI</h3><p>A lightweight, offline system assistant. Open a small conversation panel, ask it to change a setting or check your system, and stay in control. Sensitive actions require confirmation.</p><p class="small">Planned. No remote AI service required for basic commands.</p></div><div class="ai-concept" aria-label="NevAI interaction concept"><div class="ai-head"><img src="/assets/symbol-horizon.svg" alt="" width="29" height="29"><strong>NevAI</strong><span>—</span></div><div class="ai-body"><div class="bubble user">Enable dark mode.</div><div class="bubble reply">Dark mode enabled.</div><div class="ai-input">Ask NevAI… <span aria-hidden="true">↗</span></div></div><div class="ai-caption">Interaction concept, not a live interface</div></div></div>
<div class="app-rows"><article id="connect"><h3>Nev Connect</h3><div><p>Share files, synchronize notifications and work across your phone and desktop. Planned as a NevOS-integrated version of KDE Connect, with upstream compatibility preserved.</p><span class="small">Based on KDE Connect · planned</span></div></article><article id="documents"><h3>Documents & productivity</h3><div><p>We plan a Nev-branded document experience based on LibreOffice. Product naming and scope are still being defined.</p><span class="small">NevDoc / Nev Office · naming under consideration</span></div></article><article id="update"><h3>Nev Update</h3><div><p>A clear place to understand security updates and system changes, choose when to install, and know when a restart is needed.</p><span class="small">Planned · update policy under development</span></div></article><article><h3>Nev Vault</h3><div><p>A possible future tool for local protection of personal files. Its scope and implementation have not been defined.</p><span class="small">Early concept</span></div></article></div></div></section>
{cta("Ready to explore further?","Find out where development stands and how to get an official release when it is ready.",btn("/download/","Release information")+link("/about/","About NevOS","light-link"))}'''
page("discover","Discover","Explore the planned desktop experience, performance, trust, compatibility and Nev ecosystem.",discover)

# Keep previous public URLs useful, without duplicating the main product narrative.
page("experience","Experience","The NevOS desktop experience is now part of Discover.",pagehero("Discover","The NevOS experience.","Explore the new home for design, simplicity, performance and accessibility.",actions=btn("/discover/#experience","Explore experience")),SITE+"/discover/",False)
page("ecosystem","Ecosystem","The planned Nev applications are now in Discover.",pagehero("Discover","The Nev ecosystem.","Discover our plans for NevAI, Nev Connect, productivity and updates.",actions=btn("/discover/#ecosystem","Explore the ecosystem")),SITE+"/discover/",False)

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
page("download","Download","Official NevOS release, download, verification, mirror and archive information. No public ISO is available yet.",pagehero("Download","Your journey starts here.","Official installation images, supported hardware and verification details will appear here once a public release is validated.",True)+article(download_sections))

docs_sections=[
("getting-started","Getting started",'''<p>NevOS is an independent distribution project in its early development stage. Follow the project, explore its design goals and wait for an official build before attempting installation. This documentation describes the current project direction and will expand with tested releases.</p>'''+notice("<p><strong>No public ISO is available.</strong> The following sections describe release preparation, not instructions for an existing NevOS image.</p>")),
("architecture","Technical architecture",'''<p>The selected technical direction starts with Debian 13 (Trixie), the Linux kernel, KDE Plasma 6 and Wayland. Qt 6 / QML, DEB packages and APT provide the foundation for project-specific desktop configuration and integration.</p><div class="flow" aria-label="System layers"><span>NevOS experience</span><b>→</b><span>KDE Plasma / Qt</span><b>→</b><span>Debian / Linux</span></div><p>Debian Live Build is the selected ISO build system. QEMU/KVM supports development and testing. Calamares is a proposed installer, not yet a confirmed implementation. The intention is a documented, repeatable build process; bit-for-bit reproducibility has not been demonstrated.</p><p>Learn about the upstream projects: <a href="https://www.debian.org/">Debian</a> · <a href="https://kde.org/plasma-desktop/">KDE Plasma</a> · <a href="https://www.kernel.org/">Linux kernel</a>.</p>'''),
("requirements","System requirements",'''<p>Minimum and recommended hardware will be published with measured compatibility results. </p><div class="table-wrap"><table><thead><tr><th scope="col">Component</th><th scope="col">Public requirement</th></tr></thead><tbody><tr><th scope="row">Processor and architecture</th><td>Pending validation</td></tr><tr><th scope="row">Memory</th><td>Pending validation</td></tr><tr><th scope="row">Storage</th><td>Pending validation</td></tr><tr><th scope="row">Graphics / firmware</th><td>Pending validation</td></tr><tr><th scope="row">Networking</th><td>Pending validation</td></tr></tbody></table></div>'''),
("installation","Installation guide",'''<p>A complete guide will cover obtaining an official image, verification, a live session, supported hardware, disk encryption options and installation. We intend to offer a graphical installer based on Calamares if validated, with explicit confirmation before disk changes. Back up important files before any operating-system installation. Dual-boot and migration instructions will be published after testing.</p>'''+link("/download/","Official download information")),
("user-guide","User guide",'''<p>Planned documentation covers keyboard and display settings, the desktop, app installation, connectivity, accessibility, updates and optional Nev tools. Instructions will accompany tested features rather than anticipated interfaces.</p>'''),
("recovery","Recovery and backup",'''<p>Our recovery design separates system restore points from backups of personal files. A system restore point can help recover after a problematic change; a separate backup on independent storage is needed to protect against drive failure. Timeshift and Restic are candidates, not confirmed integrations. Supported workflows will be published after real restore tests.</p>'''),
("troubleshooting","Troubleshooting",'''<p>NevOS has no public installation image yet. If you encounter an issue with this website, use the website issue tracker. Product troubleshooting instructions will accompany supported versions.</p>'''+link(GIT+"/nev-os.github.io/issues","Website issues")),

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
("security","Security by design",'''<p>Security and reliability guide development decisions. Goals include reduced unnecessary services, encryption options, trusted upstream updates, clear permissions and verifiable release images. Nev Shadow is a proposed free Tor-based privacy feature; it cannot guarantee anonymity. No security certification or independent audit is claimed.</p>'''),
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



about=f'''<section class="page-hero about-hero"><div class="wrap intro-split"><h1>A new horizon.</h1><p class="lead">Freedom and reliability belong together. NevOS is an independent Linux operating system project driven by that idea.</p></div><div class="wrap about-image">{photo("flight","Swallows flying together across a coastal horizon","",True)}</div></section>
<section class="section"><div class="wrap intro-split"><h2>Build trust.<br>Protect freedom.</h2><div><p class="copy">Technology should adapt to people, not the other way around. NevOS aims to be a coherent, secure and dependable desktop that gives everyone the freedom to choose.</p><p class="copy">Free to use. Open in direction. No paid feature tiers. A project shaped by its users and the communities that make open computing possible.</p></div></div></section>
<section class="section calm"><div class="wrap split-feature"><div class="split-copy"><h2>The swallow.</h2><p>Our symbol represents movement, independence and the freedom to find a new horizon. The colors of Nev Horizon take their cues from sky, water and distant mountains.</p><p>Founded by <a class="inline-link" href="https://www.soroush-saki.com/">Soroush Saki</a>, NevOS is an independent project with a long-term goal of welcoming contributors around the world.</p></div><div class="brand-art"><img src="/assets/symbol-horizon.svg" alt="NevOS swallow emblem" width="210" height="210"></div></div></section>
<section id="progress" class="section"><div class="wrap"><div class="intro-split"><h2>Built for the<br>long run.</h2><div><p>We are establishing the build foundation. Our first milestone is a validated internal bootable image, followed by a public preview when it is ready.</p>{link("/development/#roadmap","Full development roadmap")}</div></div><div class="roadmap-preview">{roadmap(P["roadmap"][:3])}</div></div></section>
<section class="section compact calm"><div class="wrap"><h2 class="medium-title">Open in direction.</h2><div class="feature-links">
{tile("/docs/#architecture","How NevOS is built","Our selected technical foundation, upstream technologies and build approach.")}
{tile("/development/","Development","Source code, planned versions, release process and contribution guide.")}
{tile("/community/","Community & collaboration","Ways to contribute, potential partnerships and project contact.")}
{tile("/community/#donate","Support the project","Voluntary support; no official donation channel is active yet.")}
</div></div></section>'''
page("about","About","Meet the independent NevOS project, its mission, identity and development roadmap.",about)

support_topics=[
("Getting started","Learn what NevOS is and follow the first release.","/docs/#getting-started","beginner download preview welcome"),
("System requirements","See hardware and compatibility information.","/docs/#requirements","computer hardware cpu ram storage graphics"),
("Install & migrate","Preparation, installation and migration from another system.","/docs/#installation","dual boot windows usb install migrate"),
("Apps & everyday use","Planned guidance for settings, apps, connectivity and accessibility.","/docs/#user-guide","desktop settings application connect wine android"),
("Updates & recovery","Understand planned updates, recovery points and personal backups.","/docs/#recovery","backup restore rollback update"),
("Verify a download","Check official verification information before using an image.","/download/#verify","signature sha256 checksum iso verify"),
("Troubleshooting","Find help with setup and report problems.","/docs/#troubleshooting","error issue problem bug help"),
("Security & privacy","Read our principles and report vulnerabilities privately.","/security/","vulnerability report security privacy"),
("Technical documentation","Explore architecture, build and testing plans.","/docs/","developer source Debian KDE Linux"),
("Infrastructure & service status","Check mirror, package and service availability.","/infrastructure/#status","mirror download status repository network")
]
support=f'''<section class="support-hero"><div class="wrap"><h1>How can we help?</h1><p class="lead">Find guidance for NevOS, from getting started to technical development.</p><div class="support-search" role="search"><label for="topic-search">Find a topic</label><div class="search-row"><span aria-hidden="true">⌕</span><input id="topic-search" type="search" placeholder="Search help topics" autocomplete="off" aria-describedby="search-status"><button class="clear-search" type="button" hidden>Clear</button></div><p class="small" id="search-status" aria-live="polite">Browse the topics below or type a keyword.</p></div></div></section>
<section class="section compact"><div class="wrap"><h2 class="medium-title">Browse support</h2><div class="support-topics" id="support-topics">'''
for title,copy,url,keywords in support_topics:
    support+=f'<div class="search-item" data-keywords="{e(keywords)}">{tile(url,title,copy)}</div>'
support+=f'''</div><p id="no-results" hidden>No matching topics. Try a different term or browse <a class="inline-link" href="/docs/">documentation</a>.</p></div></section>
<section class="section calm"><div class="wrap intro-split"><h2>Still need help?</h2><div><p>For project questions and feedback, contact us directly. Please send security concerns through our private reporting guidance rather than a public issue.</p><div class="hero-links">{btn("mailto:"+MAIL,"Contact NevOS")}{link("/security/#report","Report a security issue")}</div></div></div></section>'''
page("support","Support","Search NevOS help topics, installation, documentation, security and contact options.",support)

notfound=pagehero("Page not found","Beyond the horizon.","We couldn't find this page. Return to the homepage or explore the support center.",actions=btn("/","Back to home")+btn("/support/","Support",True))
(ROOT/"404.html").write_text(document("404","Page not found","This page could not be found.",notfound,index=False))
(ROOT/"sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'+''.join(f'  <url><loc>{url}</loc></url>\n' for url in pages.values())+'</urlset>\n')
(ROOT/"robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
print(f"Built {len(pages)} indexed pages, 2 legacy routes and 404.")
