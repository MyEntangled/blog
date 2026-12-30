// QSP field guide: "Engineering better polynomials for quantum signal processing".
//
// Called from scripts/build.mjs. Reads
//   content/qsp/_index.md       introduction of the landing page
//   content/qsp/_primer.md      the primer ("QSP in five minutes")
//   content/qsp/<group>.md      the technique pages of one group
//   data/qsp/stages.json        the five stages of a design, each with its groups
//   data/qsp/categories.json    the groups
//   data/qsp/aliases.json       names of sections that used to be pages of their own
//   data/qsp/references.json    the bibliography
// renders the math with KaTeX at build time and writes
//   /                       the landing page (introduction, map, stages with their groups)
//   /qsp/primer/            the primer with the conventions
//   /qsp/quick-reference/   one table row for each page
//   /qsp/<slug>/            one page per technique
//   /qsp/references/        the full bibliography of the guide
// Figures live in public/qsp/figures/ and are copied with the other public assets.
// Posts with "format: guide" in their front matter are rendered by renderPost() below, so that they
// can use the same markup as the guide pages (KaTeX, "::fig", "[[links]]", "[@refs]", numerical results).
import fs from "node:fs";
import path from "node:path";
import katex from "katex";
import { marked } from "marked";

const GUIDE_TITLE = "Better polynomials for QSP";
const GUIDE_HEADLINE = "Engineering better polynomials for quantum signal processing";
const GUIDE_DESCRIPTION = "Techniques for better polynomials in quantum signal processing (QSP) and QSVT, ordered by the stages of a design.";
// The page after the primer; the paragraph "Where to start" in content/qsp/_index.md recommends it too.
const START_SLUG = "endpoint-principle";
// Pages of the guide that are not technique pages. [[primer]] and so on link to them.
const SPECIAL = {
  primer: { url: "/qsp/primer/", title: "QSP in five minutes" },
  "quick-reference": { url: "/qsp/quick-reference/", title: "Quick reference" },
  references: { url: "/qsp/references/", title: "References" }
};

marked.setOptions({ gfm: true, breaks: false });

const esc = (s) => String(s ?? "").replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/>/g, "&gt;").replace(/"/g, "&quot;");
// Page titles: names such as QET-U are not divided at the hyphen.
const escTitle = (s) => esc(s).replace(/\b\w+-\w\b/g, '<span class="nobr">$&</span>');
const slugify = (s) => String(s || "").normalize("NFKD").replace(/[̀-ͯ]/g, "").toLowerCase().replace(/&/g, " and ").replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "");

export async function buildQsp({ root, distDir, site, layout, withBase, errors, posts = [] }) {
  const contentDir = path.join(root, "content", "qsp");
  const figureDir = path.join(root, "public", "qsp", "figures");
  const REFS = readJson(path.join(root, "data", "qsp", "references.json"));
  const CATEGORIES = readJson(path.join(root, "data", "qsp", "categories.json"));
  const STAGES = readJson(path.join(root, "data", "qsp", "stages.json"));
  const ALIASES = readJson(path.join(root, "data", "qsp", "aliases.json"));
  const postBySlug = Object.fromEntries(posts.map((p) => [p.slug, p]));
  const href = (url) => withBase(url, site);
  const pageUrl = (slug) => `/qsp/${slug}/`;
  const problems = [];

  // -------------------------------------------------------------- content
  const catById = Object.fromEntries(CATEGORIES.map((c) => [c.id, c]));
  const pages = [];
  let groupNumber = 0;
  STAGES.forEach((stage, i) => {
    stage.num = stage.appendix ? 0 : i + 1;
    stage.hue = stage.hue || (i % 6) + 1;
    stage.cats = stage.groups.map((id) => {
      const cat = catById[id];
      if (!cat) { problems.push(`stage ${stage.id} names the unknown group ${id}`); return null; }
      cat.stage = stage;
      cat.num = ++groupNumber;
      cat.hue = stage.hue;
      cat.pages = parseCategoryFile(path.join(contentDir, `${cat.id}.md`), cat.id);
      pages.push(...cat.pages);
      return cat;
    }).filter(Boolean);
  });
  for (const cat of CATEGORIES) if (!cat.stage) problems.push(`group ${cat.id} belongs to no stage`);
  const GROUPS = STAGES.flatMap((s) => s.cats);
  const bySlug = Object.fromEntries(pages.map((p) => [p.slug, p]));
  pages.forEach((p, i) => { p.index = i; p.url = pageUrl(p.slug); p.anchors = new Set(); });
  for (const [alias, target] of Object.entries(ALIASES)) {
    if (bySlug[alias]) problems.push(`alias ${alias} is also the slug of a page`);
    if (!bySlug[target.page]) problems.push(`alias ${alias} points to the unknown page ${target.page}`);
  }
  // Links with an anchor are checked once every page has been rendered.
  const anchorChecks = [];

  // -------------------------------------------------------------- rendering
  function mathHtml(tex, display) {
    try {
      return katex.renderToString(tex, { displayMode: display, throwOnError: true, strict: "ignore" });
    } catch (e) {
      problems.push(`KaTeX: ${e.message} in "${tex}"`);
      return `<code>${esc(tex)}</code>`;
    }
  }

  // Where a [[...]] link leads: a technique page, a section that used to be a page (alias),
  // a special page of the guide, or a post ("post:slug").
  function resolveLink(target, anchor, ctx) {
    if (target.startsWith("post:")) {
      const post = postBySlug[target.slice(5)];
      if (!post) { problems.push(`unknown post link ${target} in ${ctx?.slug}`); return null; }
      return { url: post.url + (anchor ? `#${anchor}` : ""), label: post.title };
    }
    if (SPECIAL[target]) return { url: SPECIAL[target].url + (anchor ? `#${anchor}` : ""), label: SPECIAL[target].title };
    if (bySlug[target]) {
      if (anchor) anchorChecks.push({ page: target, anchor, from: ctx?.slug });
      return { url: pageUrl(target) + (anchor ? `#${anchor}` : ""), label: bySlug[target].navtitle || bySlug[target].title };
    }
    const alias = ALIASES[target];
    if (alias && bySlug[alias.page]) {
      const a = anchor || alias.anchor || "";
      if (a) anchorChecks.push({ page: alias.page, anchor: a, from: ctx?.slug });
      return { url: pageUrl(alias.page) + (a ? `#${a}` : ""), label: alias.label || bySlug[alias.page].navtitle || bySlug[alias.page].title };
    }
    problems.push(`unknown page link ${target} in ${ctx?.slug}`);
    return null;
  }

  // Markdown with $math$, $$display$$, [@refs], [[links]], "::fig name | caption" and
  // "::widget name key=value | caption" lines. Headings may end with {#id}.
  function render(md, ctx, { inline = false } = {}) {
    const store = [];
    const plain = [];
    const keep = (html, text = "") => { store.push(html); plain.push(text); return `@@K${store.length - 1}@@`; };
    let s = md;
    s = s.replace(/\$\$([\s\S]+?)\$\$/g, (_, t) => (inline ? keep(mathHtml(t.trim(), false)) : `\n\n${keep(mathHtml(t.trim(), true))}\n\n`));
    s = s.replace(/\$([^$\n]+?)\$/g, (_, t) => keep(mathHtml(t, false), plainMath(`$${t}$`)));
    s = s.replace(/(@@K\d+@@)([.,;:!?)\]]+)/g, '<span class="nobr">$1$2</span>');
    s = s.replace(/\[@([^\]]+)\]/g, (_, list) => {
      // Author-year citations in parentheses. "[@key | Theorem 3]" adds a locator after the year.
      const keys = list.split(/;\s*@?/).map((k) => k.trim().replace(/^@/, ""));
      const links = keys.map((item) => {
        const [k, loc] = item.split("|").map((t) => t.trim());
        if (!REFS[k]) { problems.push(`unknown reference ${k} in ${ctx?.slug}`); return "?"; }
        if (!ctx) return "";
        if (ctx.cites && !ctx.cites.includes(k)) ctx.cites.push(k);
        const target = ctx.authorYear ? href(`/qsp/references/#${k}`) : `#ref-${k}`;
        return `<a href="${target}" title="${esc(REFS[k].t)}">${esc(shortLabel(k))}</a>${loc ? `, ${esc(loc)}` : ""}`;
      });
      return keep(`<span class="cite ay">(${links.join("; ")})</span>`);
    });
    s = s.replace(/\[\[([a-z0-9:-]+)(?:#([a-z0-9-]+))?(?:\|([^\]]+))?\]\]/g, (_, target, anchor, text) => {
      const link = resolveLink(target, anchor, ctx);
      if (!link) return text || target;
      return keep(`<a class="xref" href="${href(link.url)}">${text ? render(text, ctx, { inline: true }) : esc(link.label)}</a>`);
    });
    s = s.replace(/^::fig +([\w.-]+) *\| *(.+)$/gm, (_, name, cap) => {
      const file = name.endsWith(".svg") ? name : `${name}.svg`;
      if (!fs.existsSync(path.join(figureDir, file))) problems.push(`missing figure ${file}`);
      const alt = esc(cap.replace(/@@K\d+@@/g, "").slice(0, 160));
      return `\n\n${keep(`<figure class="fig"><img src="${href(`/qsp/figures/${file}`)}" alt="${alt}" loading="lazy" decoding="async"><figcaption>${marked.parseInline(cap)}</figcaption></figure>`)}\n\n`;
    });
    s = s.replace(/^::widget +([\w-]+)((?: +[\w-]+=[^\s|]+)*) *\| *(.+)$/gm, (_, name, opts, cap) => {
      if (ctx) ctx.hasWidget = true;
      const data = opts.trim().split(/\s+/).filter(Boolean).map((kv) => { const [k, v] = kv.split("="); return ` data-${esc(k)}="${esc(v)}"`; }).join("");
      return `\n\n${keep(`<figure class="fig widget" data-widget="${esc(name)}"${data}><div class="widget-stage"><noscript>This figure is interactive and needs JavaScript.</noscript></div><figcaption>${marked.parseInline(cap)}</figcaption></figure>`)}\n\n`;
    });
    // Headings: ids for links and tables of contents.
    if (!inline) {
      s = s.replace(/^(#{2,4}) +(.+?)\s*$/gm, (_, hashes, raw) => {
        let text = raw;
        let id = "";
        text = text.replace(/\s*\{#([a-z0-9-]+)\}/, (m, v) => { id = v; return ""; });
        const level = hashes.length;
        const bare = text.replace(/@@K\d+@@/g, " ").replace(/<[^>]+>/g, " ").replace(/[*_`]/g, "");
        const label = text.replace(/@@K(\d+)@@/g, (m, i) => plain[+i] || " ").replace(/<[^>]+>/g, " ").replace(/[*_`]/g, "").replace(/\s+/g, " ").trim();
        if (!id) id = slugify(bare) || "section";
        if (ctx) {
          ctx.headingIds ||= new Map();
          const n = ctx.headingIds.get(id) || 0;
          ctx.headingIds.set(id, n + 1);
          if (n) id = `${id}-${n + 1}`;
          (ctx.headings ||= []).push({ level, id, text: label });
        }
        return `\n<h${level} id="${id}">${marked.parseInline(text)}</h${level}>\n`;
      });
    }
    let html = inline ? marked.parseInline(s) : marked.parse(s);
    html = html.replace(/<p>\s*(@@K\d+@@)\s*<\/p>/g, "$1");
    for (let guard = 0; guard < 6 && /@@K\d+@@/.test(html); guard++) {
      html = html.replace(/@@K(\d+)@@/g, (_, i) => store[+i]);
    }
    return html;
  }

  function shortLabel(k) {
    const r = REFS[k];
    const years = r.v.match(/\b(19|20)\d\d\b/g) || [""];
    const year = years[years.length - 1];
    if (!r.a) return `${r.t.split(" ").slice(0, 3).join(" ")}… ${year}`;
    const names = r.a.split(",").map((s) => s.trim()).filter((s) => s && s !== "et al.");
    const sur = (n) => n.split(" ").pop();
    const who = names.length === 1 ? sur(names[0]) : names.length === 2 && !/et al/.test(r.a) ? `${sur(names[0])} and ${sur(names[1])}` : `${sur(names[0])} et al.`;
    return `${who} ${year}`;
  }

  // In "Numerical results", every result follows its setup. A setup paragraph (with the list that may
  // follow it) is a method description: it sits behind a toggle, closed at first. "Setup"/"Result"
  // become small labels, also inside literature entries.
  function numericsMarkup(html) {
    const cap = (t) => t.charAt(0).toUpperCase() + t.slice(1);
    return html
      .replace(/<p><strong>Setup(?::\s*([^<]*?))?\.?<\/strong>([\s\S]*?<\/p>)(\s*<ul>[\s\S]*?<\/ul>)?/g, (_, what, rest, list) =>
        `<details class="num-setup"><summary><span class="lbl">Setup</span> <strong>${what ? `${cap(what)}.` : "How this was computed."}</strong><span class="more" aria-hidden="true"></span></summary><p>${rest.replace(/^\s+/, "")}${list || ""}</details>`)
      .replace(/<p><strong>Result\.<\/strong>\s*/g, '<p class="num-result"><span class="lbl lbl-result">Result</span> ')
      .replace(/<p><strong>((?:(?!<\/p>)[\s\S])*?)<\/strong>\s*<em>Setup:<\/em>\s*([a-z]?)/g, (_, src, ch) =>
        `<p class="num-lit"><strong class="num-source">${src.replace(/\((<a [^>]*>[^<]*<\/a>)\)/g, "$1")}</strong> <span class="lbl">Setup</span> ${ch.toUpperCase()}`)
      .replace(/\s*<em>Result:<\/em>\s*([a-z]?)/g, (_, ch) => `<br><span class="lbl lbl-result">Result</span> ${ch.toUpperCase()}`);
  }

  // The introduction of a page is the text above the first line "***". It becomes a paper note, and the box
  // with the key facts follows it. After that, every h2 starts a section, and "Numerical results" becomes a
  // notebook page. In the raccoon version of the site, Nina peeks over the note, and she stands on the
  // notebook page with her clipboard.
  function sectionize(html, facts = "") {
    const rule = html.match(/<hr\s*\/?>/);
    const intro = rule
      ? `<div class="sec intro"><img class="intro-nina raccoon-only" src="${href("/ornaments/nina-peek.webp")}" alt="" width="112" height="74" loading="lazy">${html.slice(0, rule.index)}</div>`
      : "";
    const sections = (rule ? html.slice(rule.index + rule[0].length) : html)
      .split(/(?=<h2)/)
      .filter((c) => c.trim())
      .map((c) => {
        if (/^<h2[^>]*>Numerical results/.test(c)) {
          return `<section class="sec numerics"><img class="numerics-nina raccoon-only" src="${href("/ornaments/nina-measure.webp")}" alt="" width="104" height="129" loading="lazy">${numericsMarkup(c)}</section>`;
        }
        return c.startsWith("<h2") ? `<section class="sec">${c}</section>` : `<div class="sec">${c}</div>`;
      });
    return [intro, facts, ...sections].filter(Boolean).join("\n");
  }

  const wrapTables = (html) => html.replace(/<table>/g, '<div class="tablewrap inline"><table>').replace(/<\/table>/g, "</table></div>");

  const sortedRefs = (keys) => [...keys].sort((a, b) => shortLabel(a).localeCompare(shortLabel(b)));

  function refItem(k) {
    const r = REFS[k];
    const who = r.a ? `${esc(r.a)}, ` : "";
    return `<li id="ref-${k}">${who}<em>${esc(r.t)}</em>, ${esc(r.v)}.${r.u ? ` <a href="${esc(r.u)}">${esc(r.id)}</a>` : ""}</li>`;
  }

  const num = (cat) => `<span class="num" aria-hidden="true">${cat.num}</span>`;
  const stageLabel = (stage) => (stage.appendix ? "Beyond the stages" : `Stage ${stage.num}`);
  // "Stage" in small type before the numeral; the appendix has a label and no numeral.
  const stageMark = (stage) => (stage.appendix
    ? `<span class="stage-word">${esc(stageLabel(stage))}</span>`
    : `<span class="stage-word">Stage</span> <span class="stage-numeral">${stage.num}</span>`);

  // The three facts of the cost line, from the front matter of a page.
  function costline(p, ctx) {
    const items = [["Access model", p.access], ["What changes", p.changes], ["Kind of gain", p.kind]].filter(([, v]) => v);
    if (!items.length) return "";
    return `<ul class="costline" aria-label="Cost at a glance">${items.map(([k, v]) => `<li><span class="cl-key">${k}</span><span class="cl-val">${render(v, ctx, { inline: true })}</span></li>`).join("")}</ul>`;
  }

  // -------------------------------------------------------------- shared pieces
  function sidebar(current) {
    const cur = (key) => (current === key ? ' aria-current="page"' : "");
    let h = `<aside class="guide-sidebar" aria-label="All techniques"><details class="navbox" open data-navbox>
<summary><span>All techniques</span></summary>
<p class="guide-links"><a href="${href("/")}">Overview</a><a href="${href(SPECIAL.primer.url)}"${cur("primer")}>Primer</a><a href="${href(SPECIAL["quick-reference"].url)}"${cur("quick-reference")}>Quick reference</a><a href="${href(SPECIAL.references.url)}"${cur("references")}>References</a></p>`;
    for (const stage of STAGES) {
      h += `<div class="navstage hue-${stage.hue}"><a class="navstage-title" href="${href(`/#stage-${stage.id}`)}"><span class="navstage-label">${stageMark(stage)}</span><span class="navstage-name">${esc(stage.title)}</span></a>`;
      for (const cat of stage.cats) {
        const here = current && current.cat === cat.id;
        h += `<div class="navcat hue-${cat.hue}${here ? " here" : ""}"><a class="navcat-title" href="${href(`/#cat-${cat.id}`)}">${num(cat)}<span>${esc(cat.short)}</span></a><ul>`;
        for (const p of cat.pages) {
          const c = current && current.slug === p.slug ? ' aria-current="page"' : "";
          h += `<li><a href="${href(pageUrl(p.slug))}"${c}>${esc(p.navtitle || p.title)}</a></li>`;
        }
        h += "</ul></div>";
      }
      h += "</div>";
    }
    // Collapsed by default on narrow screens (runs while parsing, so nothing flashes open).
    return `${h}</details></aside><script>if (matchMedia("(max-width: 980px)").matches) document.querySelector("[data-navbox]").open = false;</script>`;
  }


  const katexHead = `<link rel="stylesheet" href="${href("/assets/katex/katex.min.css")}">`;
  const widgetHead = `<script defer src="${href("/scripts/widgets.js")}"></script>`;
  const headFor = (ctx) => katexHead + (ctx && ctx.hasWidget ? widgetHead : "");

  function write(url, html) {
    const file = url === "/" ? path.join(distDir, "index.html") : path.join(distDir, url.replace(/^\/|\/$/g, ""), "index.html");
    fs.mkdirSync(path.dirname(file), { recursive: true });
    fs.writeFileSync(file, html);
  }

  const shell = (current, main) => `<div class="guide-shell">${sidebar(current)}<main id="main" class="guide-main">${main}</main></div>`;

  // -------------------------------------------------------------- technique pages
  for (const p of pages) {
    const ctx = { slug: p.slug, cites: [] };
    const cat = catById[p.cat];
    const gain = p.gain ? render(p.gain, ctx, { inline: true }) : "";
    const cond = p.condition ? render(p.condition, ctx, { inline: true }) : "";
    const cost = costline(p, ctx);
    const bodyHtml = render(p.body, ctx);
    if (!/<hr\s*\/?>/.test(bodyHtml)) problems.push(`${p.slug} has no line *** that ends the introduction`);
    for (const h of ctx.headings || []) p.anchors.add(h.id);
    const related = [];
    for (const r of (p.related || "").split(",").map((s) => s.trim()).filter(Boolean)) {
      const target = bySlug[r] ? r : ALIASES[r] && bySlug[ALIASES[r].page] ? ALIASES[r].page : null;
      if (!target) { problems.push(`unknown related page ${r} in ${p.slug}`); continue; }
      if (target !== p.slug && !related.includes(target)) related.push(target);
    }
    const prev = pages[p.index - 1];
    const next = pages[p.index + 1];

    const facts = gain || cond ? `<dl class="keyfacts">${gain ? `<div class="kf-gain"><dt>What we gain</dt><dd>${gain}</dd></div>` : ""}${cond ? `<div class="kf-cond"><dt>When it applies</dt><dd>${cond}</dd></div>` : ""}</dl>` : "";
    let main = `<article class="technique hue-${cat.hue}">
<p class="crumb"><a class="crumb-stage" href="${href(`/#stage-${cat.stage.id}`)}">${stageMark(cat.stage)}<span class="crumb-stage-title">${esc(cat.stage.title)}</span></a><a class="crumb-cat" href="${href(`/#cat-${cat.id}`)}">${num(cat)}<span>${esc(cat.title)}</span></a></p>
<h1 class="technique-title">${escTitle(p.title)}</h1>
<div class="technique-body">
${wrapTables(sectionize(bodyHtml, facts || cost ? `<div class="fieldmarks">${facts}${cost}</div>` : ""))}`;
    if (related.length) {
      main += `<section class="sec related"><h2>Related techniques</h2><ul>${related
        .map((r) => {
          const rp = bySlug[r];
          const rc = catById[rp.cat];
          return `<li class="hue-${rc.hue}"><a href="${href(pageUrl(r))}"><span class="related-title">${esc(rp.navtitle || rp.title)}</span><span class="related-cat">${esc(rc.short)}</span></a></li>`;
        })
        .join("")}</ul></section>`;
    }
    if (ctx.cites.length) {
      main += `<section class="sec refs"><h2>References</h2><ul class="reflist">${sortedRefs(ctx.cites).map((k) => refItem(k)).join("")}</ul></section>`;
    }
    main += `</div>
<nav class="pager" aria-label="Previous and next technique">${prev ? `<a class="prev" href="${href(pageUrl(prev.slug))}"><span>Previous</span>${esc(prev.navtitle || prev.title)}</a>` : "<span></span>"}${next ? `<a class="next" href="${href(pageUrl(next.slug))}"><span>Next</span>${esc(next.navtitle || next.title)}</a>` : "<span></span>"}</nav>
</article>`;

    p.cites = ctx.cites;
    if (!p.summary) problems.push(`${p.slug} has no summary`);
    p.summaryHtml = render(p.summary || firstSentence(p.gain), null, { inline: true });
    p.condHead = render(firstSentence(p.condition), null, { inline: true });
    p.kindHtml = p.kind ? render(p.kind, null, { inline: true }) : "";
    p.accessHtml = p.access ? render(p.access, null, { inline: true }) : "";
    p.changesHtml = p.changes ? render(p.changes, null, { inline: true }) : "";

    write(p.url, layout({
      site,
      title: `${p.title} | ${GUIDE_TITLE}`,
      description: plainMath(`${p.title}: ${p.summary || firstSentence(p.gain)}`),
      url: p.url,
      active: "/",
      content: shell(p, main),
      head: headFor(ctx),
      bodyClass: "page-guide"
    }));
  }

  // -------------------------------------------------------------- primer
  let primerCites = [];
  {
    const file = path.join(contentDir, "_primer.md");
    if (!fs.existsSync(file)) problems.push("content/qsp/_primer.md is missing");
    else {
      const ctx = { slug: "primer", cites: [] };
      const src = fs.readFileSync(file, "utf8");
      const lead = (src.match(/^lead:\s*(.+)$/m) || ["", ""])[1];
      const body = wrapTables(sectionize(render(src.replace(/^lead:.*\n/m, ""), ctx)));
      primerCites = ctx.cites;
      let main = `<article class="technique primer hue-1">
<p class="crumb"><a href="${href("/")}"><span>${esc(GUIDE_TITLE)}</span></a></p>
<h1 class="technique-title">${esc(SPECIAL.primer.title)}</h1>
${lead ? `<p class="primer-lead">${render(lead, ctx, { inline: true })}</p>` : ""}
<div class="technique-body">
${body}`;
      if (ctx.cites.length) main += `<section class="sec refs"><h2>References</h2><ul class="reflist">${sortedRefs(ctx.cites).map((k) => refItem(k)).join("")}</ul></section>`;
      const start = bySlug[START_SLUG];
      main += `</div>
<nav class="pager" aria-label="Where to go next"><a class="prev" href="${href("/")}"><span>Back</span>Overview</a>${start ? `<a class="next" href="${href(start.url)}"><span>Next</span>${esc(start.title)}</a>` : "<span></span>"}</nav>
</article>`;
      write(SPECIAL.primer.url, layout({
        site,
        title: `${SPECIAL.primer.title} | ${GUIDE_TITLE}`,
        description: plainMath(lead || "What QSP does, the conditions on the polynomial, the cost of a run, and the terms of the guide."),
        url: SPECIAL.primer.url,
        active: "/",
        content: shell("primer", main),
        head: headFor(ctx),
        bodyClass: "page-guide"
      }));
    }
  }

  // -------------------------------------------------------------- landing page
  {
    const ctx = { slug: "index", cites: [], authorYear: true };
    const introHtml = render(fs.readFileSync(path.join(contentDir, "_index.md"), "utf8"), ctx);
    primerCites = primerCites.concat(ctx.cites);
    const cut = introHtml.indexOf("</p>");
    const lede = cut > 0 ? introHtml.slice(0, cut + 4) : "";
    const rest = cut > 0 ? introHtml.slice(cut + 4) : introHtml;
    const start = bySlug[START_SLUG];
    // The hand-drawn plot is inlined so that it can use the page fonts and animate.
    const sketchFile = path.join(root, "public", "ornaments", "sketch-chebyshev.svg");
    const sketch = fs.existsSync(sketchFile) ? fs.readFileSync(sketchFile, "utf8").trim() : "";
    const stages = STAGES.filter((s) => !s.appendix);

    let main = `<section class="landing-hero">
  <div class="hero-copy">
    <h1 class="hero-title">Engineering better polynomials for quantum signal processing</h1>
    <div class="lede">${lede}</div>
    <div class="hero-actions">
      <a class="button primary" href="${href(SPECIAL.primer.url)}">QSP in five minutes</a>
      <a class="button secondary" href="#techniques">All techniques</a>
    </div>
  </div>
  <figure class="hero-art">
    <div class="hero-card">${sketch}</div>
    <img class="hero-nina raccoon-only" src="${href("/media/nina-hero.webp")}" alt="Nina, the MyEntangled raccoon, holding the Greek letter Psi" width="560" height="686" loading="lazy">
  </figure>
</section>
<div class="trail" aria-hidden="true"></div>
<section class="landing-intro">${rest.replace("<p><strong>Where to start.</strong>", '<p class="start-here"><strong>Where to start.</strong>')}</section>`;

    // The map: the cost of a run, and the variables that each stage changes.
    main += `<section id="map" class="map" aria-labelledby="map-title">
  <h2 id="map-title" class="section-title">The five stages of a design</h2>
  <div class="map-formula">
    <p class="map-eq">${mathHtml(String.raw`\text{cost}\;\approx\;\frac{d}{\sqrt{p}}\,,\qquad d\;\approx\;C\,\Big(\frac{\lambda}{\delta}\Big)^{a}\log\frac{1}{\varepsilon}`, true)}</p>
    <ul class="map-legend">
      <li>${mathHtml("d", false)} degree: calls to the block encoding in one run</li>
      <li>${mathHtml("p", false)} probability that a run succeeds</li>
      <li>${mathHtml(String.raw`\lambda`, false)} normalization factor of the block encoding</li>
      <li>${mathHtml(String.raw`\delta`, false)} width of the feature that the polynomial must resolve</li>
      <li>${mathHtml("a", false)} exponent: 1 in the middle of ${mathHtml("[-1,1]", false)}, ${mathHtml(String.raw`\tfrac12`, false)} near an endpoint</li>
      <li>${mathHtml("C", false)} constant factor of the construction, ${mathHtml(String.raw`\varepsilon`, false)} error</li>
    </ul>
  </div>
  <ol class="map-stages">${stages.map((s) => `<li class="hue-${s.hue}"><a href="#stage-${s.id}"><span class="map-stage-label">${stageMark(s)}</span><span class="map-stage-title">${esc(s.title)}</span><span class="map-stage-acts">${render(s.acts || "", ctx, { inline: true })}</span><span class="map-stage-count">${s.cats.reduce((n, c) => n + c.pages.length, 0)} pages</span></a></li>`).join("")}</ol>
  <p class="map-note">${render(readText(path.join(contentDir, "_map.md")), ctx, { inline: true })}</p>
</section>`;

    main += `<section id="techniques" class="cats" aria-labelledby="techniques-title">
  <div class="cats-head">
    <h2 id="techniques-title" class="section-title">Techniques by stage</h2>
    <label class="filter" for="q"><span class="filter-icon" aria-hidden="true"></span><img class="filter-nina raccoon-only" src="${href("/ornaments/nina-search.webp")}" alt="" width="56" height="56" loading="lazy"><span class="filter-label">Filter</span><input id="q" type="search" placeholder="e.g. inverse, Chebyshev, Gibbs" autocomplete="off" data-filter-input></label>
  </div>
  <p class="filter-empty" hidden data-filter-empty>No technique matches this filter.</p>`;
    for (const stage of STAGES) {
      main += `<section class="stage hue-${stage.hue}" id="stage-${stage.id}" data-filter-stage>
  <header class="stage-head"><p class="stage-label">${stageMark(stage)}</p><h3 class="stage-title">${esc(stage.title)}</h3><div class="stage-idea">${render(stage.idea, ctx)}</div></header>`;
      for (const cat of stage.cats) {
        main += `<section class="cat hue-${cat.hue}" id="cat-${cat.id}" data-filter-group>
  <header class="cat-head">${num(cat)}<h4>${esc(cat.title)}</h4><div class="idea">${render(cat.idea, ctx)}</div><button class="cat-toggle" type="button" data-cat-toggle aria-expanded="true">${cat.pages.length} pages</button></header>
  <ul class="cards">`;
        for (const p of cat.pages) {
          const text = `${p.title} ${p.summary || ""} ${p.gain || ""} ${p.condition || ""} ${p.access || ""} ${p.changes || ""} ${p.kind || ""} ${p.keywords || ""}`.toLowerCase();
          main += `<li class="card" data-filter-item data-text="${esc(plainMath(text))}"><a href="${href(p.url)}"><span class="card-title">${escTitle(p.title)}</span><span class="card-gain">${p.summaryHtml}</span>${p.kindHtml ? `<span class="card-kind">${p.kindHtml}</span>` : ""}</a></li>`;
        }
        main += "</ul></section>";
      }
      main += "</section>";
    }
    main += `<p class="cats-foot">The same pages in one table: <a href="${href(SPECIAL["quick-reference"].url)}">quick reference</a>. All sources: <a href="${href(SPECIAL.references.url)}">references</a>.</p></section>`;

    write("/", layout({
      site,
      title: `${GUIDE_TITLE} | ${site.title}`,
      description: GUIDE_DESCRIPTION,
      url: "/",
      active: "/",
      content: `<main id="main" class="landing">${main}</main>`,
      head: katexHead,
      bodyClass: "page-landing"
    }));

    // /qsp/ itself has no page of its own; send visitors to the overview.
    const home = href("/");
    write("/qsp/", `<!doctype html><html lang="${esc(site.language)}"><head><meta charset="utf-8"><title>${esc(GUIDE_TITLE)}</title><link rel="canonical" href="${esc(site.url + home)}"><meta http-equiv="refresh" content="0; url=${esc(home)}"></head><body><p><a href="${esc(home)}">${esc(GUIDE_HEADLINE)}</a></p></body></html>`);
  }

  // -------------------------------------------------------------- quick reference
  {
    let main = `<article class="technique quickref-page"><p class="crumb"><a href="${href("/")}"><span>${esc(GUIDE_TITLE)}</span></a></p><h1 class="technique-title">Quick reference</h1><p class="muted">One row for each page, with a summary, the main condition and the kind of gain. The pages contain the full conditions, the arguments and the sources.</p><div class="tablewrap"><table><thead><tr><th scope="col">Technique</th><th scope="col">What it does</th><th scope="col">When it applies</th><th scope="col">Kind of gain</th></tr></thead><tbody>`;
    for (const stage of STAGES) {
      main += `<tr class="trstage hue-${stage.hue}"><th colspan="4" scope="colgroup">${stageMark(stage)} <span class="trstage-title">${esc(stage.title)}</span></th></tr>`;
      for (const cat of stage.cats) {
        main += `<tr class="trcat hue-${cat.hue}"><th colspan="4" scope="colgroup">${num(cat)}${esc(cat.title)}</th></tr>`;
        for (const p of cat.pages) {
          main += `<tr><td><a href="${href(p.url)}">${esc(p.title)}</a>${p.accessHtml ? `<span class="qr-access">${p.accessHtml}</span>` : ""}</td>${p.condHead || p.kindHtml ? `<td>${p.summaryHtml}</td><td>${p.condHead}</td><td>${p.kindHtml}${p.changesHtml ? `<span class="qr-access">changes: ${p.changesHtml}</span>` : ""}</td>` : `<td colspan="3">${p.summaryHtml}</td>`}</tr>`;
        }
      }
    }
    main += "</tbody></table></div></article>";
    write(SPECIAL["quick-reference"].url, layout({
      site,
      title: `Quick reference | ${GUIDE_TITLE}`,
      description: `All ${pages.length} pages of the guide in one table: what each technique does, when it applies, and the kind of gain.`,
      url: SPECIAL["quick-reference"].url,
      active: "/",
      content: shell("quick-reference", main),
      head: katexHead,
      bodyClass: "page-guide page-quickref"
    }));
  }

  // -------------------------------------------------------------- posts in the guide's markup
  // Used by scripts/build.mjs for posts with "format: guide".
  const postCites = {};
  function renderPost(item) {
    const ctx = { slug: `post:${item.slug}`, cites: [] };
    let html = wrapTables(sectionize(render(item.body, ctx)));
    if (ctx.cites.length) html += `<section class="sec refs references"><h2 id="references-heading">References</h2><ul class="reflist">${sortedRefs(ctx.cites).map((k) => refItem(k)).join("")}</ul></section>`;
    postCites[item.slug] = ctx.cites;
    const headings = ctx.headings || [];
    return {
      html: `<div class="technique-body guide-post">${html}</div>`,
      toc: headings.filter((h) => h.level >= 2 && h.level <= 3).map((h) => ({ level: h.level, id: h.id, text: h.text })),
      headingIds: new Set(headings.map((h) => h.id)),
      head: headFor(ctx),
      text: plainSections(item.body, true)
    };
  }

  // Everything below runs after the posts have been rendered (see finish()).
  function finish() {
    for (const check of anchorChecks) {
      if (!bySlug[check.page].anchors.has(check.anchor)) problems.push(`link from ${check.from} to ${check.page}#${check.anchor}: no such heading`);
    }

    // ------------------------------------------------------------ references page
    const usedBy = {};
    for (const p of pages) for (const k of p.cites) (usedBy[k] ||= []).push({ url: p.url, title: p.navtitle || p.title });
    for (const k of new Set(primerCites)) (usedBy[k] ||= []).unshift({ url: "/", title: "Overview and primer" });
    for (const post of posts) for (const k of postCites[post.slug] || []) (usedBy[k] ||= []).push({ url: post.url, title: `Post: ${post.title}` });
    const keys = Object.keys(REFS).sort((a, b) => (REFS[a].a || REFS[a].t).localeCompare(REFS[b].a || REFS[b].t));
    let main = `<article class="technique references-page"><p class="crumb"><a href="${href("/")}"><span>${esc(GUIDE_TITLE)}</span></a></p><h1 class="technique-title">References</h1><p class="muted">All sources cited in this guide and in the posts that belong to it, with the pages that cite them.</p><ol class="allrefs">`;
    for (const k of keys) {
      const r = REFS[k];
      const users = (usedBy[k] || []).map((p) => `<a href="${href(p.url)}">${esc(p.title)}</a>`).join("; ");
      main += `<li id="${esc(k)}">${r.a ? `${esc(r.a)}, ` : ""}<em>${esc(r.t)}</em>, ${esc(r.v)}. <a href="${esc(r.u)}">${esc(r.id)}</a>${users ? `<div class="usedby">Cited on: ${users}</div>` : '<div class="usedby muted">Not cited on a page.</div>'}</li>`;
    }
    main += "</ol></article>";
    write(SPECIAL.references.url, layout({
      site,
      title: `References | ${GUIDE_TITLE}`,
      description: `Bibliography of the guide "${GUIDE_HEADLINE}".`,
      url: SPECIAL.references.url,
      active: "/",
      content: shell("references", main),
      head: katexHead,
      bodyClass: "page-guide"
    }));

    const unused = Object.keys(REFS).filter((k) => !usedBy[k]);
    if (unused.length) console.log(`QSP guide: references not cited anywhere: ${unused.join(", ")}`);
    for (const problem of problems) errors.push(`QSP guide: ${problem}`);
    console.log(`QSP guide: ${pages.length} technique pages in ${GROUPS.length} groups and ${STAGES.filter((s) => !s.appendix).length} stages.`);
  }

  // -------------------------------------------------------------- KaTeX assets
  const kd = path.join(root, "node_modules", "katex", "dist");
  const kdir = path.join(distDir, "assets", "katex");
  fs.mkdirSync(path.join(kdir, "fonts"), { recursive: true });
  fs.copyFileSync(path.join(kd, "katex.min.css"), path.join(kdir, "katex.min.css"));
  for (const f of fs.readdirSync(path.join(kd, "fonts"))) {
    if (f.endsWith(".woff2")) fs.copyFileSync(path.join(kd, "fonts", f), path.join(kdir, "fonts", f));
  }

  const searchEntries = pages.map((p) => {
    const cat = catById[p.cat];
    const plain = plainSections(p.body);
    return {
      title: p.title,
      summary: plainMath(p.summary || firstSentence(p.gain)),
      url: p.url,
      date: "",
      dateLabel: `QSP guide: ${cat.short}`,
      readingTime: Math.max(1, Math.ceil(p.body.split(/\s+/).length / 220)),
      tags: [],
      search: `${p.title} ${p.summary || ""} ${p.gain || ""} ${p.condition || ""} ${p.keywords || ""} ${cat.title} ${cat.stage.title} ${plain}`.toLowerCase().replace(/\s+/g, " ")
    };
  });

  return {
    searchEntries,
    urls: [SPECIAL.primer.url, SPECIAL["quick-reference"].url, SPECIAL.references.url, ...pages.map((p) => p.url)],
    renderPost,
    finish
  };
}

// Splits content/qsp/<group>.md into technique pages. Each page starts with "=== slug", then
// "key: value" lines (title, navtitle, summary, gain, condition, access, changes, kind, keywords, related), then "---".
// In the text, the first line "***" ends the introduction (see sectionize).
function parseCategoryFile(file, catId) {
  if (!fs.existsSync(file)) return [];
  const src = fs.readFileSync(file, "utf8");
  return src.split(/^=== +/m).slice(1).map((part) => {
    const cut = part.search(/^---\s*$/m);
    const head = part.slice(0, cut).trim().split("\n");
    const meta = { slug: head[0].trim(), cat: catId };
    for (const line of head.slice(1)) {
      const m = line.match(/^(\w+):\s*(.*)$/);
      if (m) meta[m[1]] = m[2].trim();
    }
    meta.body = part.slice(cut).replace(/^---\s*\n/, "");
    return meta;
  });
}

// The first sentence of a key fact, for the quick reference.
// Sentence ends are looked for outside $...$ only, and must be followed by a capital letter.
function firstSentence(md) {
  const s = String(md || "");
  let math = false;
  for (let i = 0; i < s.length; i++) {
    const c = s[i];
    if (c === "\\") { i++; continue; }
    if (c === "$") { math = !math; continue; }
    if (math || !".!?".includes(c)) continue;
    if (!/^\s+[A-Z]/.test(s.slice(i + 1))) continue;
    if (/\b(e\.g|i\.e|et al|cf|vs|Fig|Eq|Sec)$/.test(s.slice(0, i))) continue;
    return s.slice(0, i + 1);
  }
  return s;
}

function readJson(file) {
  return JSON.parse(fs.readFileSync(file, "utf8"));
}

function readText(file) {
  return fs.existsSync(file) ? fs.readFileSync(file, "utf8").trim() : "";
}

// The introduction of a page and its headings, for the search index
// (the whole text when all is set, for posts).
function plainSections(md, all = false) {
  const text = all ? md : md.split(/^\*\*\*\s*$/m)[0];
  const headings = all ? "" : (md.match(/^#{2,3} .+$/gm) || []).join(" ");
  return plainMath(`${headings} ${text}`)
    .replace(/\[\[([a-z0-9:-]+)(?:#[a-z0-9-]+)?(?:\|([^\]]+))?\]\]/g, (_, slug, text) => text || slug.replace(/^post:/, "").replace(/-/g, " "))
    .replace(/\[@[^\]]+\]/g, " ")
    .replace(/^::(fig|widget).*$/gm, " ")
    .replace(/\{#[a-z0-9-]+\}/g, " ")
    .replace(/[#*_>`|]/g, " ");
}

// Readable plain text for TeX in short summaries (search results, meta descriptions).
const TEX_SYMBOLS = {
  alpha: "α", beta: "β", gamma: "γ", delta: "δ", Delta: "Δ", epsilon: "ε", varepsilon: "ε", eta: "η", theta: "θ",
  kappa: "κ", lambda: "λ", mu: "μ", pi: "π", rho: "ρ", sigma: "σ", tau: "τ", phi: "φ", varphi: "φ", omega: "ω",
  Omega: "Ω", Gamma: "Γ", Lambda: "Λ", Theta: "Θ", Phi: "Φ", Psi: "Ψ", psi: "ψ", chi: "χ", xi: "ξ", zeta: "ζ", nu: "ν",
  pm: "±", mp: "∓", le: "≤", leq: "≤", ge: "≥", geq: "≥", ll: "≪", gg: "≫", approx: "≈", sim: "∼", neq: "≠", ne: "≠",
  times: "×", cdot: "·", infty: "∞", to: "→", rightarrow: "→", in: "∈", dagger: "†", partial: "∂", ell: "ℓ",
  log: "log", ln: "ln", exp: "exp", sin: "sin", cos: "cos", arccos: "arccos", arcsin: "arcsin", max: "max", min: "min",
  tilde: "", widetilde: "", mathrm: "", text: "", operatorname: "", mathcal: "", left: "", right: "", big: "", Big: "",
  quad: " ", qquad: " "
};

function plainMath(text) {
  return String(text)
    .replace(/\$([^$]+)\$/g, (_, tex) => tex
      .replace(/\\sqrt\{([^{}]*)\}/g, "√($1)")
      .replace(/\\frac\{([^{}]*)\}\{([^{}]*)\}/g, "($1)/($2)")
      .replace(/\\([A-Za-z]+)/g, (m, name) => (name in TEX_SYMBOLS ? TEX_SYMBOLS[name] : name))
      .replace(/\\[,;:! ]/g, " ")
      .replace(/\^\{?2\}?/g, "²")
      .replace(/\^\{?3\}?/g, "³")
      .replace(/[{}]/g, "")
      .replace(/\s+/g, " ")
      .trim())
    .replace(/\s+/g, " ")
    .trim();
}
