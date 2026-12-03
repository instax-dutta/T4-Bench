(function () {
  "use strict";

  const D = window.BENCH_DATA;
  const $ = (s, root = document) => root.querySelector(s);
  const GH = "https://github.com/instax-dutta/T4-Bench/blob/main/";
  const el = (tag, cls, text) => {
    const n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text !== undefined) n.textContent = text;
    return n;
  };
  const reduced = matchMedia("(prefers-reduced-motion: reduce)").matches ||
    new URLSearchParams(location.search).get("reduced") === "1";

  const num = (v, digits = 0) =>
    Number(v).toLocaleString("en-US", { maximumFractionDigits: digits, minimumFractionDigits: 0 });
  const gib = (mib, digits = 1) => num(mib / 1024, digits);
  const clean = s => String(s).replace(/\*\*/g, "").replace(/`/g, "").replace(/\s*—\s*/g, " - ");
  const shortModel = name => clean(name)
    .replace("LiquidAI ", "")
    .replace("XHToken ", "")
    .replace("google ", "")
    .replace("Inkling-2-Mini drofn 8GB-32K (stock GGUF)", "Inkling drofn 8GB")
    .replace("Inkling-2-Mini ", "Inkling ");
  const videoName = m => ({
    "cogvideox-2b": "CogVideoX-2B",
    "ltx2b-distilled": "LTX-Video 2B",
    "ltx2b-warm3": "LTX-Video 2B warm",
    "ltx2b-warm3-s4": "LTX-Video 2B, 4-step"
  }[m.model] || clean(m.model));

  function table(selector, headers, rows) {
    const t = $(selector);
    if (!t) return;
    t.innerHTML = "";
    const head = el("thead");
    const hr = el("tr");
    headers.forEach((h, i) => hr.append(el("th", i ? "num" : "", h)));
    head.append(hr);
    const body = el("tbody");
    rows.forEach(row => {
      const tr = el("tr");
      row.forEach((v, i) => tr.append(el("td", i ? "num" : "", v)));
      body.append(tr);
    });
    t.append(head, body);
  }

  function barChart(selector, items, opts = {}) {
    const root = $(selector);
    if (!root) return;
    const max = opts.max || Math.max(...items.map(i => i.value), 1);
    const min = opts.floor || Math.min(...items.map(i => i.value), 0);
    const log = !!opts.log;
    const pos = v => {
      if (log) {
        const lo = Math.log10(Math.max(min, 1));
        const hi = Math.log10(Math.max(max, 10));
        return Math.max(0, Math.min(100, (Math.log10(Math.max(v, min)) - lo) / (hi - lo) * 100));
      }
      return Math.max(0, Math.min(100, v / max * 100));
    };

    root.innerHTML = "";
    root.setAttribute("role", "img");
    root.setAttribute("aria-label", opts.label ||
      `Bar chart. ${items.map(i => `${i.label}: ${i.display || num(i.value, 1)}`).join(". ")}`);

    const axis = el("div", "chart-axis");
    (opts.axis || ["0", num(max) + (opts.unit ? " " + opts.unit : "")])
      .forEach(t => axis.append(el("span", "", t)));
    root.append(axis);

    const list = el("div", "bar-list");
    items.forEach((it, i) => {
      const row = el("div", "bar-row");
      const name = el("div", "bar-name", it.label);
      if (it.sub) name.append(el("span", "bar-sub", it.sub));
      const track = el("div", "bar-track");
      const fill = el("div", "bar-fill");
      fill.style.setProperty("--bar-color", it.color || "var(--accent)");
      fill.style.transitionDelay = reduced ? "0ms" : (i * 18) + "ms";
      track.append(fill);
      if (opts.threshold !== undefined) {
        const line = el("span", "bar-threshold");
        line.style.left = pos(opts.threshold) + "%";
        track.append(line);
      }
      const value = el("div", "bar-value", it.display || (num(it.value, opts.digits || 1) + (opts.unit ? " " + opts.unit : "")));
      row.append(name, track, value);
      list.append(row);
      const target = pos(it.value) + "%";
      if (reduced) fill.style.width = target;
      else requestAnimationFrame(() => requestAnimationFrame(() => { fill.style.width = target; }));
    });
    root.append(list);
  }

  const NS = "http://www.w3.org/2000/svg";
  function svgNode(tag, attrs = {}) {
    const n = document.createElementNS(NS, tag);
    Object.entries(attrs).forEach(([k, v]) => n.setAttribute(k, v));
    return n;
  }
  function svgText(x, y, text, cls, anchor = "start") {
    const n = svgNode("text", { x, y, class: cls, "text-anchor": anchor });
    n.textContent = text;
    return n;
  }

  function scatterChart(selector, items, opts) {
    const root = $(selector);
    if (!root) return { dots: [] };
    const W = 720, H = 420;
    const pad = { t: 26, r: 24, b: 50, l: 56 };
    const [x0, x1] = opts.xDomain;
    const [y0, y1] = opts.yDomain;
    const xs = v => pad.l + (v - x0) / (x1 - x0) * (W - pad.l - pad.r);
    const ys = v => H - pad.b - (v - y0) / (y1 - y0) * (H - pad.t - pad.b);

    root.innerHTML = "";
    root.setAttribute("role", "img");
    root.setAttribute("aria-label", opts.label || "Scatter chart");
    const svg = svgNode("svg", { viewBox: `0 0 ${W} ${H}`, role: "img" });
    svg.setAttribute("aria-hidden", "true");

    opts.xTicks.forEach(t => {
      const x = xs(t);
      svg.append(svgNode("line", { x1: x, y1: pad.t, x2: x, y2: H - pad.b, class: "grid" }));
      svg.append(svgText(x, H - pad.b + 18, opts.xFormat ? opts.xFormat(t) : String(t), "tick", "middle"));
    });
    opts.yTicks.forEach(t => {
      const y = ys(t);
      svg.append(svgNode("line", { x1: pad.l, y1: y, x2: W - pad.r, y2: y, class: "grid" }));
      svg.append(svgText(pad.l - 10, y + 3, opts.yFormat ? opts.yFormat(t) : String(t), "tick", "end"));
    });
    svg.append(svgNode("line", { x1: pad.l, y1: H - pad.b, x2: W - pad.r, y2: H - pad.b, class: "axis" }));
    svg.append(svgNode("line", { x1: pad.l, y1: pad.t, x2: pad.l, y2: H - pad.b, class: "axis" }));
    svg.append(svgText(W / 2, H - 8, opts.xLabel, "axis-label", "middle"));
    const yl = svgText(12, H / 2, opts.yLabel, "axis-label", "middle");
    yl.setAttribute("transform", `rotate(-90 12 ${H / 2})`);
    svg.append(yl);

    if (opts.threshold !== undefined) {
      const x = xs(opts.threshold);
      svg.append(svgNode("line", { x1: x, y1: pad.t, x2: x, y2: H - pad.b, class: "threshold" }));
      const nearRight = x > W - pad.r - 72;
      svg.append(svgText(nearRight ? x - 6 : x + 6, pad.t + 12, opts.thresholdLabel || "limit",
        "threshold-label", nearRight ? "end" : "start"));
    }

    const dots = [];
    items.forEach((it, i) => {
      const x = xs(it.x), y = ys(it.y);
      const dot = svgNode("circle", {
        cx: x, cy: y, r: opts.numbered ? 10 : 6,
        class: "dot" + (it.muted ? " dot--muted" : ""),
        tabindex: "0"
      });
      const title = svgNode("title");
      title.textContent = `${it.label}: ${it.valueLabel}`;
      dot.append(title);
      svg.append(dot);
      dots.push(dot);
      if (opts.numbered) {
        svg.append(svgText(x, y + 3.5, String(i + 1), "point-label", "middle"));
      } else {
        const nearRight = x > W - pad.r - 100;
        const dy = it.labelDy || -9;
        svg.append(svgText(nearRight ? x - 8 : x + 8, y + dy, it.short || it.label,
          "point-label" + (it.muted ? " point-label--muted" : ""), nearRight ? "end" : "start"));
      }
    });
    root.append(svg);
    return { dots };
  }

  function scatterLegend(selector, items, dots) {
    const root = $(selector);
    if (!root) return;
    root.innerHTML = "";
    items.forEach((it, i) => {
      const row = el("div", "legend-row");
      row.append(el("span", "legend-num", String(i + 1)), el("span", "legend-name", it.short || it.label),
        el("span", "legend-val", it.valueLabel));
      row.addEventListener("mouseenter", () => dots[i] && dots[i].classList.add("dot--active"));
      row.addEventListener("mouseleave", () => dots[i] && dots[i].classList.remove("dot--active"));
      root.append(row);
    });
  }

  function pill(kind, text) {
    return el("span", "pill pill--" + kind, text);
  }

  function statusKind(s) {
    const t = String(s).toLowerCase();
    if (t.includes("fail")) return "bad";
    if (t.includes("limited") || t.includes("attempted") || t.includes("not benchmarkable")) return "warn";
    return "good";
  }

  function engineTable(selector, rows) {
    const t = $(selector);
    if (!t) return;
    t.innerHTML = "";
    const head = el("thead"), hr = el("tr");
    ["Engine", "Status", "Best measured here"].forEach(h => hr.append(el("th", "", h)));
    head.append(hr);
    const body = el("tbody");
    rows.forEach(r => {
      const tr = el("tr");
      tr.append(el("td", "", r.engine));
      const st = el("td");
      st.append(pill(statusKind(r.status), r.status));
      const best = el("td", "", r.best || "n/a");
      best.dataset.label = "Best measured";
      tr.append(st, best);
      body.append(tr);
    });
    t.append(head, body);
  }

  function statusParts(s) {
    const text = clean(s);
    const bits = text.split(/\s+-\s+/);
    const head = bits.shift() || text;
    if (/^pass/i.test(head)) return { kind: "good", label: "pass", detail: bits.join(" - ") };
    if (/^fail/i.test(head)) return { kind: "bad", label: "fail", detail: bits.join(" - ") };
    return { kind: "note", label: head, detail: bits.join(" - ") };
  }

  function sparkMatrix(selector) {
    const t = $(selector);
    if (!t) return;
    t.innerHTML = "";
    const head = el("thead"), hr = el("tr");
    ["Task", "Spark 1.7B", "Spark 4B"].forEach(h => hr.append(el("th", "", h)));
    head.append(hr);
    const body = el("tbody");
    D.spark.tasks.forEach(r => {
      const tr = el("tr");
      tr.append(el("td", "task", clean(r.task)));
      [r.small, r.large].forEach((v, i) => {
        const p = statusParts(v);
        const td = el("td");
        td.dataset.label = i === 0 ? "Spark 1.7B" : "Spark 4B";
        const cell = el("div", "status-cell");
        cell.append(pill(p.kind, p.label));
        if (p.detail) cell.append(el("span", "status-copy", p.detail));
        td.append(cell);
        tr.append(td);
      });
      body.append(tr);
    });
    t.append(head, body);
  }

  const FIND_TASKS = [
    { id: "chat", label: "Chat and general questions", short: "Chat", tags: ["chat"],
      section: "#chat", evidenceLabel: "Read chat evidence",
      note: "Reply speed is what you feel while the model writes. Prompt speed is in the chart below.",
      value: r => r.measurements.decodeTokS,
      metric: r => [num(r.measurements.decodeTokS, 1), "tok/s"] },
    { id: "coding", label: "Write or debug code", short: "Chat", tags: ["coding"],
      section: "#chat", evidenceLabel: "Read chat evidence",
      note: "Ranks by coding-agent tasks passed, then reply speed. A model that is fast but fails the task is not the answer.",
      value: r => agentRatio(r) * 1000 + (r.measurements.decodeTokS || 0) / 100,
      metric: r => [num(r.measurements.decodeTokS, 1), "tok/s"] },
    { id: "agent", label: "Run an agent with tools", short: "Agents", tags: ["agent"],
      section: "#agents", evidenceLabel: "Read the Spark section",
      note: "Ranks by agent tasks passed, then speed. The task loops edit files and run tests, not just answer questions.",
      value: r => agentRatio(r) * 1000 + (r.measurements.decodeTokS || 0) / 100,
      metric: r => {
        const m = r.measurements;
        return m.agentTotal ? [m.agentPassed + " / " + m.agentTotal, "agent tasks"] : [num(m.decodeTokS, 1), "tok/s"];
      } },
    { id: "longcontext", label: "Read long documents", short: "Long context", tags: ["long-context"],
      section: "#ternary", evidenceLabel: "Read the long-context section", needContext: 102400,
      note: "Only configurations measured at 100K context or more are eligible. 32K is enough for most codebases.",
      value: r => r.measurements.decodeTokS,
      metric: r => [num(r.measurements.decodeTokS, 1), "tok/s"] },
    { id: "image", label: "Generate images", short: "Media", tags: ["image"],
      section: "#media", evidenceLabel: "Read the media section",
      note: "Throughput is batched across both cards. A single cold image takes longer; that is listed in the media table.",
      value: r => r.measurements.imagesPerHour ||
        (r.measurements.secondsPerImage ? 3600 / r.measurements.secondsPerImage : 0),
      metric: r => r.measurements.imagesPerHour
        ? [num(r.measurements.imagesPerHour), "images/hour"]
        : [num(r.measurements.secondsPerImage, 1), "s per image"] },
    { id: "video", label: "Generate short video", short: "Media", tags: ["video"],
      section: "#media", evidenceLabel: "Read the media section",
      note: "Lower seconds per clip is better. All clips are short; this is not a full-length video result.",
      value: r => r.measurements.secondsPerClip ? 1 / r.measurements.secondsPerClip : 0,
      metric: r => [num(r.measurements.secondsPerClip, 1), "s per clip"] },
    { id: "vision", label: "Understand an image", short: "Inkling", tags: ["vision"],
      section: "#inkling", evidenceLabel: "Read the vision result",
      note: "Seconds per image chat includes reading the image and writing the answer.",
      value: r => r.measurements.secondsPerImageChat ? 1 / r.measurements.secondsPerImageChat : 0,
      metric: r => [num(r.measurements.secondsPerImageChat, 1), "s per image chat"] },
    { id: "finetune", label: "Fine-tune an 8B model", short: "Memory", tags: ["finetuning"],
      section: "#memory", evidenceLabel: "Read the memory section",
      note: "Lower peak memory is better. Every row here completed; the run that ran out of memory is in the failure table.",
      value: r => -Math.round((r.measurements.peakVramMiB || 1e9) / 100),
      metric: r => [gib(r.measurements.peakVramMiB), "GiB peak"] },
  ];

  function agentRatio(r, fallback = 0.5) {
    const m = r.measurements;
    return m.agentTotal ? m.agentPassed / m.agentTotal : fallback;
  }

  function taskQuality(r) {
    const m = r.measurements;
    if (m.agentTotal) return m.agentPassed / m.agentTotal;
    if (m.clip) return m.clip;
    if (m.loss !== undefined && m.loss !== null) return -m.loss;
    return 0;
  }

  function rankRecords(list, task, priority) {
    const tier = t => t === "recommended" ? 2 : t === "viable" ? 1 : 0;
    return list.slice().sort((a, b) => {
      if (priority === "memory") {
        const am = a.measurements.peakVramMiB, bm = b.measurements.peakVramMiB;
        if (am == null && bm == null) return task.value(b) - task.value(a);
        if (am == null) return 1;
        if (bm == null) return -1;
        if (Math.abs(am - bm) < 256) return task.value(b) - task.value(a);
        return am - bm || task.value(b) - task.value(a);
      }
      if (priority === "quality") {
        return taskQuality(b) - taskQuality(a) || task.value(b) - task.value(a);
      }
      if (priority === "balanced") {
        return tier(b.recommendation.tier) - tier(a.recommendation.tier) ||
          task.value(b) - task.value(a);
      }
      return task.value(b) - task.value(a) ||
        tier(b.recommendation.tier) - tier(a.recommendation.tier);
    });
  }

  const memText = r => r.measurements.peakVramNote ||
    (r.measurements.peakVramMiB ? gib(r.measurements.peakVramMiB) + " GiB" : "not recorded");

  function findCard(r, task, primary) {
    const m = r.measurements;
    const card = el("div", primary ? "find-card" : "find-alt");
    const head = el("div", "find-head");
    head.append(el("p", "insight-kicker", primary ? "Best measured fit" : "Next best"));
    head.append(el("h3", "", clean(r.name)));
    const [val, unit] = task.metric(r);
    const metric = el("p", "find-metric");
    metric.append(document.createTextNode(val));
    metric.append(el("span", "", " " + unit));
    head.append(metric);
    card.append(head);
    const facts = el("dl", "find-facts");
    const usesContext = task.tags.some(t => ["chat", "coding", "agent", "long-context", "vision"].includes(t));
    [
      ["Cards", r.gpus === 2 ? "2 T4s" : "1 T4"],
      ["Peak memory", memText(r)],
      ...(usesContext ? [["Context", r.model.context ? Math.round(r.model.context / 1024) + "K tested" : "not tested"]] : []),
      ["Engine", (r.runtime.engine || "see source") + " · " + r.protocol],
    ].forEach(([k, v]) => {
      const d = el("div");
      d.append(el("dt", "", k), el("dd", "", v));
      facts.append(d);
    });
    card.append(facts);
    card.append(el("p", "find-why", clean(r.recommendation.reason)));
    const caveats = r.recommendation.caveats.concat(r.limitations || []);
    if (caveats.length) {
      const list = el("ul", "plain-list");
      caveats.forEach(c => list.append(el("li", "", clean(c))));
      card.append(list);
    }
    const links = el("div", "find-links");
    if (r.evidence.source) {
      const a = el("a", "quiet-link", "Source report");
      a.href = GH + encodeURI(r.evidence.source);
      a.target = "_blank";
      a.rel = "noopener";
      links.append(a);
    }
    const evidence = el("a", "quiet-link", task.evidenceLabel || "Read the evidence");
    evidence.href = task.section;
    links.append(evidence);
    card.append(links);
    return card;
  }

  function renderFinder() {
    const taskSel = $("#find-task");
    if (!taskSel || !D.index) return;
    FIND_TASKS.forEach(t => {
      const o = el("option", "", t.label);
      o.value = t.id;
      taskSel.append(o);
    });
    const root = $("#find-result");
    const params = new URLSearchParams(location.search);
    const pick = (sel, key) => {
      if (params.get(key) && [...$(sel).options].some(o => o.value === params.get(key))) {
        $(sel).value = params.get(key);
      }
    };
    pick("#find-task", "task");
    pick("#find-gpus", "gpus");
    pick("#find-ctx", "ctx");
    pick("#find-priority", "priority");

    function update(syncUrl) {
      const task = FIND_TASKS.find(t => t.id === taskSel.value) || FIND_TASKS[0];
      const gpus = $("#find-gpus").value;
      const ctx = Number($("#find-ctx").value || 0);
      const priority = $("#find-priority").value;
      const usesContext = task.tags.some(t => ["chat", "coding", "agent", "long-context", "vision"].includes(t));
      const need = usesContext ? Math.max(ctx, task.needContext || 0) : 0;
      $("#find-ctx").disabled = !usesContext;
      $("#find-task-note").textContent = task.note;
      const list = D.index.records.filter(r =>
        r.status === "measured_pass" &&
        r.recommendation.tier !== "avoid" &&
        task.tags.some(tag => r.tasks.includes(tag)) &&
        (!gpus || r.gpus === Number(gpus)) &&
        (!need || (r.model.context || 0) >= need));
      const found = rankRecords(list, task, priority);
      root.innerHTML = "";
      if (!found.length) {
        const none = el("div", "find-card find-card--none");
        none.append(el("h3", "", "No measured match"));
        none.append(el("p", "", "Nothing in this repository was measured inside those limits. Try Either cards, a different job, or a lower context filter. This page will not recommend an untested setup."));
        root.append(none);
      } else {
        root.append(findCard(found[0], task, true));
        if (found.length > 1) {
          const sub = el("p", "find-alt-head", "Also measured");
          root.append(sub);
          const alts = el("div", "find-alts");
          found.slice(1, 3).forEach(r => alts.append(findCard(r, task, false)));
          root.append(alts);
        }
      }
      const scope = D.index.records.filter(r => r.status === "measured_pass").length;
      $("#find-note").textContent = "Ranking uses " + scope +
        " measured configurations. Filters remove anything whose status is not a completed run, so a blank result is a real gap in the evidence, not a missing default.";
      if (syncUrl) {
        const q = new URLSearchParams();
        q.set("task", task.id);
        if (gpus) q.set("gpus", gpus);
        if (ctx) q.set("ctx", String(ctx));
        if (priority !== "speed") q.set("priority", priority);
        history.replaceState(null, "", "?" + q.toString() + location.hash);
      }
    }
    ["#find-task", "#find-gpus", "#find-ctx", "#find-priority"].forEach(s =>
      $(s).addEventListener("change", () => update(true)));
    update(false);

    const glance = $("#find-glance");
    if (glance) {
      glance.innerHTML = "";
      const head = el("thead"), hr = el("tr");
      ["Job", "Best measured", "Key result", "Peak memory", "Cards", "Evidence"].forEach(h => hr.append(el("th", "", h)));
      head.append(hr);
      const body = el("tbody");
      FIND_TASKS.forEach(task => {
        const eligible = D.index.records.filter(r =>
          r.status === "measured_pass" && r.recommendation.tier !== "avoid" &&
          task.tags.some(tag => r.tasks.includes(tag)) &&
          (!task.needContext || (r.model.context || 0) >= task.needContext));
        const best = rankRecords(eligible, task, "speed")[0];
        if (!best) return;
        const tr = el("tr");
        const job = el("td", "", task.label);
        job.dataset.label = "Job";
        const name = el("td", "", clean(best.name));
        name.dataset.label = "Best measured";
        const [val, unit] = task.metric(best);
        const result = el("td", "", val + " " + unit);
        result.dataset.label = "Key result";
        const mem = el("td", "", memText(best));
        mem.dataset.label = "Peak memory";
        const cards = el("td", "", best.gpus === 2 ? "2 T4s" : "1 T4");
        cards.dataset.label = "Cards";
        const linkCell = el("td");
        linkCell.dataset.label = "Evidence";
        const link = el("a", "", task.short || "Section");
        link.href = task.section;
        linkCell.append(link);
        tr.append(job, name, result, mem, cards, linkCell);
        body.append(tr);
      });
      glance.append(head, body);
    }
  }

  const TASK_LABELS = {
    chat: "Chat", coding: "Coding", agent: "Agent", "long-context": "Long context",
    image: "Image", video: "Video", vision: "Vision", finetuning: "Fine-tune"
  };
  const taskLabel = t => TASK_LABELS[t] || t;

  function keyResult(r) {
    const m = r.measurements;
    if (m.secondsPerImageChat) return num(m.secondsPerImageChat, 1) + " s per image chat";
    if (m.imagesPerHour) return num(m.imagesPerHour) + " images/hour";
    if (m.secondsPerClip) return num(m.secondsPerClip, 1) + " s per clip";
    if (m.secondsPerImage) return num(m.secondsPerImage, 1) + " s per image";
    if (m.decodeTokS) return num(m.decodeTokS, 2) + " tok/s";
    if (m.peakVramMiB) return gib(m.peakVramMiB) + " GiB peak";
    return "not recorded";
  }

  function tierPill(tier) {
    const kind = tier === "recommended" ? "good" : tier === "avoid" ? "bad" : "note";
    return pill(kind, tier);
  }

  function renderExplorer() {
    const q = $("#explore-q"), task = $("#explore-task"), tier = $("#explore-tier");
    const sort = $("#explore-sort"), t = $("#explore-table"), count = $("#explore-count");
    if (!q || !t) return;
    const tasks = [...new Set(D.index.records.flatMap(r => r.tasks))].sort();
    tasks.forEach(x => {
      const o = el("option", "", taskLabel(x));
      o.value = x;
      task.append(o);
    });
    function update() {
      const term = q.value.trim().toLowerCase();
      let rows = D.index.records.filter(r =>
        (!task.value || r.tasks.includes(task.value)) &&
        (!tier.value || r.recommendation.tier === tier.value) &&
        (!term || [r.name, r.runtime.engine, r.model.quant, r.recommendation.reason, r.tasks.join(" ")]
          .join(" ").toLowerCase().includes(term)));
      if (sort.value === "memory") {
        rows = rows.slice().sort((a, b) =>
          (a.measurements.peakVramMiB ?? 1e9) - (b.measurements.peakVramMiB ?? 1e9));
      } else if (sort.value === "cards") {
        rows = rows.slice().sort((a, b) => a.gpus - b.gpus || a.name.localeCompare(b.name));
      } else {
        rows = rows.slice().sort((a, b) => a.name.localeCompare(b.name));
      }
      count.textContent = rows.length + " of " + D.index.records.length +
        " configurations. Tier is the index recommendation, not a new ranking.";
      t.innerHTML = "";
      const head = el("thead"), hr = el("tr");
      ["Configuration", "Tasks", "Cards", "Tier", "Key result", "Peak memory", "Context", "Report"]
        .forEach(h => hr.append(el("th", "", h)));
      head.append(hr);
      const body = el("tbody");
      rows.forEach(r => {
        const tr = el("tr");
        tr.append(el("td", "", clean(r.name)));
        tr.append(el("td", "", r.tasks.map(taskLabel).join(", ")));
        tr.append(el("td", "", r.gpus === 2 ? "2 T4s" : "1 T4"));
        const tierCell = el("td");
        tierCell.append(tierPill(r.recommendation.tier));
        tr.append(tierCell);
        tr.append(el("td", "", keyResult(r)));
        tr.append(el("td", "", memText(r)));
        tr.append(el("td", "", r.model.context ? Math.round(r.model.context / 1024) + "K" : "not tested"));
        const src = el("td");
        if (r.evidence.source) {
          const a = el("a", "source-link", "report");
          a.href = GH + encodeURI(r.evidence.source);
          a.target = "_blank";
          a.rel = "noopener";
          src.append(a);
        }
        tr.append(src);
        body.append(tr);
      });
      t.append(head, body);
    }
    [q, task, tier, sort].forEach(x => x.addEventListener("input", update));
    update();
  }

  function renderCompare() {
    const sels = ["#cmp-a", "#cmp-b", "#cmp-c"].map(x => $(x));
    const tableEl = $("#cmp-table");
    if (!sels[0] || !tableEl) return;
    const recs = D.index.records;
    sels.forEach(sel => {
      recs.forEach(r => {
        const o = el("option", "", r.name);
        o.value = r.id;
        sel.append(o);
      });
    });
    const defaults = ["lfm25-8b-a1b", "spark-4b", "bonsai25-ptq-1gpu"];
    sels.forEach((sel, i) => { if (recs.some(r => r.id === defaults[i])) sel.value = defaults[i]; });

    function sourceCell(r) {
      const td = el("td");
      if (r.evidence.source) {
        const a = el("a", "source-link", "report");
        a.href = GH + encodeURI(r.evidence.source);
        a.target = "_blank";
        a.rel = "noopener";
        td.append(a);
      } else {
        td.textContent = "n/a";
      }
      return td;
    }

    function update() {
      const chosen = sels.map(sel => recs.find(r => r.id === sel.value)).filter(Boolean);
      tableEl.innerHTML = "";
      const head = el("thead"), hr = el("tr");
      hr.append(el("th", "", "Field"));
      chosen.forEach(r => hr.append(el("th", "", clean(r.name))));
      head.append(hr);
      const body = el("tbody");
      const rows = [
        ["Category", r => r.category],
        ["Tasks", r => r.tasks.map(taskLabel).join(", ")],
        ["Cards", r => r.gpus === 2 ? "2 T4s" : "1 T4"],
        ["Tier", r => r.recommendation.tier],
        ["Protocol", r => r.protocol],
        ["Engine", r => r.runtime.engine || "not recorded"],
        ["Quant", r => r.model.quant || "not recorded"],
        ["Context", r => r.model.context ? Math.round(r.model.context / 1024) + "K tested" : "not tested"],
        ["Peak memory", r => memText(r)],
        ["Key result", r => keyResult(r)],
        ["Why", r => clean(r.recommendation.reason)],
      ];
      rows.forEach(([label, fn]) => {
        const tr = el("tr");
        tr.append(el("td", "", label));
        chosen.forEach(r => tr.append(el("td", "", fn(r))));
        body.append(tr);
      });
      const tr = el("tr");
      tr.append(el("td", "", "Report"));
      chosen.forEach(r => tr.append(sourceCell(r)));
      body.append(tr);
      tableEl.append(head, body);
      $("#cmp-note").textContent = chosen.length + " records shown. Missing fields are not estimated; unlike tasks are shown side by side, not scored against each other.";
    }
    sels.forEach(sel => sel.addEventListener("change", update));
    update();
  }

  function renderScaling() {
    const bars = $("#scale-bars");
    if (!bars) return;
    const pairs = [];
    D.index.records.filter(r => /-1gpu$/.test(r.id)).forEach(one => {
      const two = D.index.records.find(x => x.id === one.id.replace(/-1gpu$/, "-2gpu"));
      if (two && one.measurements.decodeTokS && two.measurements.decodeTokS) {
        pairs.push({ one, two, speedup: two.measurements.decodeTokS / one.measurements.decodeTokS });
      }
    });
    barChart("#scale-bars", pairs.map(p => ({
      label: p.one.name,
      sub: num(p.one.measurements.decodeTokS, 2) + " -> " + num(p.two.measurements.decodeTokS, 2) + " tok/s",
      value: p.speedup,
      display: num(p.speedup, 2) + "x",
      color: p.speedup >= 1.5 ? "var(--good)" : "var(--accent)"
    })), { max: 2, unit: "x", threshold: 2, label: "Measured two-card speedup against an ideal 2x line" });
    table("#scale-table",
      ["Model", "One T4 tok/s", "Two T4s tok/s", "Speedup", "Two-card memory"],
      pairs.map(p => [clean(p.one.name), num(p.one.measurements.decodeTokS, 2),
        num(p.two.measurements.decodeTokS, 2), num(p.speedup, 2) + "x", memText(p.two)]));
    const pairedIds = new Set(pairs.flatMap(p => [p.one.id, p.two.id]));
    const twoOnly = D.index.records.filter(r => r.gpus === 2 && r.category === "llm" && !pairedIds.has(r.id));
    const noSplit = (D.index.failures || []).find(f => f.id === "inkling-4bit-split");
    const parts = [
      "Only " + pairs.length + " LLM pair" + (pairs.length === 1 ? " has" : "s have") + " both card counts measured.",
      twoOnly.length ? "Measured on two cards only: " + twoOnly.map(r => clean(r.name)).join(", ") + "." : "",
      noSplit ? "Inkling 4-8 bit files have no cross-GPU split, so a second card does not help." : ""
    ].filter(Boolean);
    $("#scale-note").textContent = parts.join(" ");

    const imgPairs = [...new Set(D.imageOptimization.map(m => m.model))].map(model => {
      const single = D.imageOptimization.find(x => x.model === model && x.mode === "batch4_single_gpu");
      const dual = D.imageOptimization.find(x => x.model === model && x.mode === "batch2_per_gpu_dual");
      if (!single || !dual) return null;
      return { model, single, dual, speedup: dual.imagesPerHour / single.imagesPerHour };
    }).filter(Boolean);
    const imgName = id => (D.imageModels.find(m => m.id === id) || {}).name || id;
    barChart("#scale-img-bars", imgPairs.map(p => ({
      label: imgName(p.model),
      sub: num(p.single.imagesPerHour) + " -> " + num(p.dual.imagesPerHour) + " img/h",
      value: p.speedup,
      display: num(p.speedup, 2) + "x",
      color: p.speedup >= 1.8 ? "var(--good)" : "var(--accent)"
    })), { max: 2.5, unit: "x", threshold: 2, label: "Image throughput speedup from one card to two" });
    table("#scale-img-table",
      ["Model", "One card img/h", "Two cards img/h", "Speedup", "Images per run"],
      imgPairs.map(p => [imgName(p.model), num(p.single.imagesPerHour),
        num(p.dual.imagesPerHour), num(p.speedup, 2) + "x", "4 total (4 vs 2+2)"]));
    $("#scale-img-note").textContent = imgPairs.length + " models measured the same 4-image batch on one card and on two. " +
      "This is batched throughput, not single-image latency.";
  }

  function formatDuration(sec) {
    if (!Number.isFinite(sec) || sec <= 0) return "0";
    if (sec < 60) return num(sec, sec < 10 ? 1 : 0) + " s";
    if (sec < 3600) return num(sec / 60, 1) + " min";
    return num(sec / 3600, 1) + " h";
  }

  function renderPlanner() {
    const t = $("#plan-table");
    if (!t) return;
    const limit = $("#plan-limit"), tokens = $("#plan-tokens");
    const eligible = task => D.index.records.filter(r =>
      r.status === "measured_pass" && r.recommendation.tier !== "avoid" &&
      task.tags.some(tag => r.tasks.includes(tag)) &&
      (!task.needContext || (r.model.context || 0) >= task.needContext));
    const rows = FIND_TASKS.map(task => {
      let rec;
      if (task.id === "finetune") {
        rec = D.index.records.find(r => r.id === "ft-unsloth-native");
      } else {
        rec = rankRecords(eligible(task), task, "speed")[0];
      }
      return { task, rec };
    });

    function perRunSeconds(row, tokenCount) {
      if (!row.rec) return null;
      const m = row.rec.measurements;
      switch (row.task.id) {
        case "chat": case "coding": case "agent": case "longcontext":
          return m.decodeTokS ? tokenCount / m.decodeTokS : null;
        case "image":
          return m.coldSecondsPerImage || (m.imagesPerHour ? 3600 / m.imagesPerHour : m.secondsPerImage) || null;
        case "video": return m.secondsPerClip || null;
        case "vision": return m.secondsPerImageChat || null;
        case "finetune": return m.secondsPerRun || null;
        default: return null;
      }
    }

    t.innerHTML = "";
    const head = el("thead"), hr = el("tr");
    ["Job", "Best configuration", "Per run", "Runs", "Time"].forEach(h => hr.append(el("th", "", h)));
    head.append(hr);
    const body = el("tbody");
    const entries = [];
    rows.forEach((row, i) => {
      const tr = el("tr");
      tr.append(el("td", "", row.task.label));
      const cfg = el("td", "", row.rec ? clean(row.rec.name) : "not measured");
      if (row.rec) cfg.append(el("span", "plan-cards", row.rec.gpus === 2 ? " 2 T4s" : " 1 T4"));
      tr.append(cfg);
      const per = el("td", "plan-per", "");
      tr.append(per);
      const runCell = el("td");
      const input = el("input", "plan-runs");
      input.type = "number"; input.min = "0"; input.step = "1";
      input.value = row.task.id === "chat" ? "20" : row.task.id === "image" ? "20" : row.task.id === "video" ? "2" : "0";
      input.setAttribute("aria-label", "Runs for " + row.task.label);
      if (!row.rec) input.disabled = true;
      runCell.append(input);
      tr.append(runCell);
      const minutes = el("td", "plan-minutes", "");
      tr.append(minutes);
      body.append(tr);
      entries.push({ row, input, per, minutes, tr });
    });
    t.append(head, body);

    function update() {
      const tokenCount = Math.max(1, Number(tokens.value) || 500);
      const limitMin = Math.max(0.5, Number(limit.value) || 9) * 60;
      let totalMin = 0;
      const items = [];
      entries.forEach(e => {
        const runs = Math.max(0, Number(e.input.value) || 0);
        const sec = perRunSeconds(e.row, tokenCount);
        const mins = sec === null ? 0 : sec * runs / 60;
        e.per.textContent = sec === null ? "not recorded" : formatDuration(sec) + " per run";
        e.minutes.textContent = mins > 0 ? formatDuration(mins * 60) : "-";
        totalMin += mins;
        if (mins > 0) items.push({ label: e.row.task.label, value: mins, display: formatDuration(mins * 60), color: "var(--accent)" });
      });
      const totalSec = totalMin * 60;
      const over = totalMin > limitMin;
      const summary = $("#plan-summary");
      summary.innerHTML = "";
      summary.classList.toggle("plan-summary--over", over);
      summary.append(el("strong", "", formatDuration(totalSec)));
      summary.append(document.createTextNode(
        " of " + num(limitMin / 60, 1) + " h used (" + num(totalMin / limitMin * 100, 0) + "%). " +
        (over ? "Over the limit by " + formatDuration((totalMin - limitMin) * 60) + "."
              : formatDuration((limitMin - totalMin) * 60) + " left. ")));
      const bars = $("#plan-bars");
      if (!items.length) {
        bars.innerHTML = "";
        bars.append(el("p", "tool-note", "Set at least one run count to see the session estimate."));
        return;
      }
      barChart("#plan-bars", items, {
        max: Math.max(limitMin, totalMin),
        unit: "min",
        threshold: limitMin,
        axis: ["0", num(limitMin / 60, 1) + " h", num(Math.max(limitMin, totalMin) / 60, 1) + " h"],
        label: "Estimated session time by job"
      });
    }
    t.addEventListener("input", e => { if (e.target.classList.contains("plan-runs")) update(); });
    [limit, tokens].forEach(x => x.addEventListener("input", update));
    update();
  }

  function failureTable(selector, rows) {
    const t = $(selector);
    if (!t || !rows) return;
    t.innerHTML = "";
    const head = el("thead"), hr = el("tr");
    ["Model", "Engine", "Stage", "Cause", "Next step", "Status", "Source"].forEach(h => hr.append(el("th", "", h)));
    head.append(hr);
    const body = el("tbody");
    rows.forEach(r => {
      const tr = el("tr");
      tr.append(el("td", "", r.model));
      tr.append(el("td", "", r.engine));
      tr.append(el("td", "", r.stage));
      const cause = el("td", "", r.cause);
      cause.dataset.label = "Cause";
      tr.append(cause);
      const next = el("td", "", r.resolution);
      next.dataset.label = "Next step";
      tr.append(next);
      const st = el("td");
      const kind = r.status === "measured_failure" ? "bad" : r.status === "abandoned" ? "warn" : "note";
      const label = r.status === "measured_failure" ? "failed" : r.status;
      st.append(pill(kind, label));
      tr.append(st);
      const src = el("td");
      src.dataset.label = "Source";
      if (r.evidence) {
        const a = el("a", "source-link", "report");
        a.href = GH + encodeURI(r.evidence);
        a.target = "_blank";
        a.rel = "noopener";
        src.append(a);
      } else {
        src.textContent = "n/a";
      }
      tr.append(src);
      body.append(tr);
    });
    t.append(head, body);
  }

  function render() {
    const topChat = D.llm.reduce((a, b) => a.decodeTokS > b.decodeTokS ? a : b);
    const inkPass = D.inkling.pass || { single: D.inkling.single, failed: [] };
    const topInk = inkPass.single[0];
    const topImage = D.imageModels.reduce((a, b) => a.bestThroughput > b.bestThroughput ? a : b);

    const spark4 = D.index && D.index.records.find(r => r.id === "spark-4b");
    const longCtx = D.index && D.index.records.find(r => r.id === "bonsai25-ptq-1gpu");
    const stats = [
      ["Fastest chat reply", num(topChat.decodeTokS) + "<span> tok/s</span>", topChat.model],
      ["Best small agent",
        (spark4 ? spark4.measurements.agentPassed + "/" + spark4.measurements.agentTotal : "3/3") + "<span> tasks</span>",
        "Spark 4B"],
      ["Longest context, one card",
        (longCtx ? Math.round(longCtx.model.context / 1024) + "K" : "100K") + "<span> tested</span>",
        "Bonsai 2.5 PTQ1_0"],
      ["Fastest image model", num(topImage.bestThroughput) + "<span> img/h</span>", topImage.name],
    ];
    const hs = $("#hero-stats");
    hs.innerHTML = "";
    stats.forEach(([label, value, note]) => {
      const d = el("div");
      d.append(el("dt", "", label));
      const dd = el("dd");
      dd.innerHTML = value;
      d.append(dd, el("p", "", note));
      hs.append(d);
    });

    const heroItems = D.llm.map(m => ({
      x: m.vramGB,
      y: m.decodeTokS,
      label: shortModel(m.model),
      short: shortModel(m.model),
      valueLabel: `${num(m.decodeTokS)} tok/s at ${m.vramGB} GB`,
      muted: /2x/i.test(m.gpus),
      labelDy: /Qwen3.8|Inkling|Gemma/.test(m.model) ? 15 : -9
    }));
    scatterChart("#hero-scatter", heroItems, {
      xDomain: [0, 24], yDomain: [0, 130],
      xTicks: [0, 5, 10, 15, 20], yTicks: [0, 30, 60, 90, 120],
      xLabel: "graphics memory (GB)", yLabel: "reply speed (tok/s)",
      label: "Model speed versus graphics memory"
    });

    const chat = D.llm.slice().sort((a, b) => b.decodeTokS - a.decodeTokS);
    barChart("#chat-bars", chat.map(m => ({
      label: shortModel(m.model),
      sub: m.gpus,
      value: m.decodeTokS,
      display: num(m.decodeTokS, 1) + " tok/s",
      color: /2x/i.test(m.gpus) ? "var(--ink-2)" : "var(--accent)"
    })), { max: 130, unit: "tok/s", label: "Reply speed by chat model" });

    barChart("#prompt-bars", chat.map(m => ({
      label: shortModel(m.model),
      sub: m.prefillTokS === null || m.prefillTokS === undefined ? "not measured" : m.gpus,
      value: m.prefillTokS || 0,
      display: m.prefillTokS === null || m.prefillTokS === undefined ? "n/a" : num(m.prefillTokS) + " tok/s",
      color: /2x/i.test(m.gpus) ? "var(--ink-2)" : "var(--accent)"
    })), { max: 5000, floor: 50, log: true, axis: ["50", "500", "5,000"], unit: "tok/s", label: "Prompt speed by chat model, log scale" });

    $("#chat-insight").textContent =
      "LFM2.5-8B-A1B is the fastest model for a single card at " + num(topChat.decodeTokS) +
      " tok/s. It is about 9x faster than Qwen3.8-27B at 13 tok/s and about 3x faster than Inkling. " +
      "Qwen3-Coder-30B is quick, but only reaches that speed by using both T4s.";
    const large = D.llm.find(m => /Qwen3-Coder/.test(m.model));
    const chatPicks = [
      ["Best all-round reply speed", topChat.model + " at " + num(topChat.decodeTokS) + " tok/s on one card."],
      ["Best large model", large ? large.model + " at " + num(large.decodeTokS) + " tok/s, but it needs both T4s." : ""],
      ["Best one-card 26B", topInk.name + " at " + num(topInk.tg, 1) + " tok/s with 32K context."],
    ];
    const cp = $("#chat-picks");
    cp.innerHTML = "";
    chatPicks.filter(x => x[1]).forEach(([k, v]) => {
      const li = el("li");
      li.append(el("strong", "", k + ": "), document.createTextNode(v));
      cp.append(li);
    });

    table("#chat-table",
      ["Model", "Reply tok/s", "Prompt tok/s", "VRAM (GB)", "GPUs"],
      chat.map(m => [m.model, num(m.decodeTokS, 1),
        m.prefillTokS === null || m.prefillTokS === undefined ? "n/a" : num(m.prefillTokS),
        m.vramGB, m.gpus]));

    const inkItems = inkPass.single.map(m => ({
      x: m.sizeGiB,
      y: m.tg,
      label: m.name,
      short: m.name.replace("ISTA GSQ-RCO ", "ISTA ").replace("Bonsai QAT v2 Mobile", "Bonsai QAT"),
      valueLabel: `${num(m.tg, 1)} tok/s, ${m.sizeGiB} GB file, ${m.agent} agent`
    }));
    const inkChart = scatterChart("#inkling-scatter", inkItems, {
      xDomain: [4, 16], yDomain: [28, 41],
      xTicks: [4, 8, 12, 16], yTicks: [28, 32, 36, 40],
      xLabel: "file size (GB)", yLabel: "reply speed (tok/s)",
      threshold: 15, thresholdLabel: "one T4: 15 GB",
      numbered: true,
      label: "Inkling speed versus file size, with the 15 GB line"
    });
    scatterLegend("#inkling-legend", inkItems, inkChart.dots);

    const picks = [
      ["Fastest here", topInk.name, `${num(topInk.tg, 1)} tok/s · 32K context`],
      ["Best quality claim", "ISTA GSQ-RCO IQ3_S", "99.2% vendor recovery · 10.6 GB"],
      ["Best tool-call evidence", "Ora 2.6bpw", "97.9% retention · 34.0 tok/s"],
    ];
    const ps = $("#inkling-picks");
    ps.innerHTML = "";
    picks.forEach(([k, n, v]) => {
      const d = el("div", "pick");
      d.append(el("span", "", k), el("strong", "", n), el("em", "", v));
      ps.append(d);
    });
    $("#inkling-verdict").textContent =
      "The fastest file is " + topInk.name + " at " + num(topInk.tg, 1) +
      " tok/s, with 32K context at " + gib(topInk.peakVramMiB) +
      " GiB peak. Every working file passed both agent tasks. AP-IQ2_XXS is the one failure: its NVFP4 tensors have no weight scale, so the file does not load.";

    table("#inkling-table",
      ["Quant", "File GiB", "Reply tok/s", "Prompt 512", "Prompt 4K", "Long prompt", "VRAM (GiB)", "Agent"],
      inkPass.single.map(m => [m.name, num(m.sizeGiB, 1), num(m.tg, 1), num(m.pp),
        m.pp4096 === null ? "n/a" : num(m.pp4096),
        m.ppLong === null ? "n/a" : num(m.ppLong) + " @ " + Math.round(m.longCtx / 1024) + "K",
        num(m.peakVramMiB / 1024, 1), m.agent]));
    const visionOk = D.inkling.vision.find(v => v.result === "works");
    $("#vision-note").textContent = visionOk
      ? "Vision still works on the older " + visionOk.config.replace(", one T4", "") +
        ": " + visionOk.wallS + " s per image chat. The other projector row runs out of memory during image encode."
      : "";

    sparkMatrix("#spark-matrix");
    const b = D.bonsai25;
    barChart("#ternary-bars", [
      { label: "Bonsai 2.5 PTQ1_0", sub: "two T4s", value: b.dual[1].decode512, display: num(b.dual[1].decode512, 1) + " tok/s", color: "var(--good)" },
      { label: "Bonsai 2.5 PTQ1_0", sub: "one T4", value: b.files[1].decode512, display: num(b.files[1].decode512, 1) + " tok/s", color: "var(--accent)" },
      { label: "Bonsai 2.5 Q2_0", sub: "two T4s", value: b.dual[0].decode512, display: num(b.dual[0].decode512, 1) + " tok/s", color: "var(--ink-2)" },
      { label: "Bonsai 2.5 Q2_0", sub: "one T4", value: b.files[0].decode512, display: num(b.files[0].decode512, 1) + " tok/s", color: "var(--ink-2)" },
      { label: "Bonsai 2 (old)", sub: "one T4", value: D.ternary.singleT4[0].tg128, display: num(D.ternary.singleT4[0].tg128, 1) + " tok/s", color: "var(--muted)" }
    ], { max: 36, unit: "tok/s", label: "Bonsai 2.5 one card versus two cards" });

    table("#spark-inference-table",
      ["Metric", "Spark 1.7B", "Spark 4B"],
      D.spark.inference.map(r => [clean(r.metric), clean(r.small), clean(r.large)]));

    const oldCtx = D.ternary.context.map(r => ({
      model: "Bonsai 2 (old)",
      cards: /split/.test(r.vram) ? "2 T4s" : "1 T4",
      context: r.context,
      vram: clean(r.vram),
      result: clean(r.notes)
    }));
    table("#ternary-context-table",
      ["Model", "Cards", "Context", "VRAM", "Result"],
      b.context.map(r => [r.model, r.cards, r.context, r.vram, r.result]).concat(oldCtx)
        .map(r => Array.isArray(r) ? r : [r.model, r.cards, r.context, r.vram, r.result]));

    table("#bonsai25-table",
      ["Model", "Runtime", "512", "4K", "16K", "32K", "64K", "Peak VRAM (GiB)", "Agent"],
      b.files.map(f => [f.name, f.runtime,
        num(f.decode512, 2), num(f.decode4k, 2), num(f.decode16k, 2),
        num(f.decode32k, 2), num(f.decode64k, 2),
        gib(f.peak1gpuMiB), f.agent]));

    const mtp = b.mtp;
    barChart("#mtp-bars", [
      { label: "PTQ1_0 plain", sub: "no draft", value: mtp[0].decode, display: num(mtp[0].decode, 1) + " tok/s", color: "var(--muted)" },
      { label: "PTQ1_0 MTP", sub: "3 drafts, p 0.1", value: mtp[1].decode, display: num(mtp[1].decode, 1) + " tok/s", color: "var(--accent)" },
      { label: "Q2_0 MTP", sub: "stock file in fork", value: mtp[2].decode, display: num(mtp[2].decode, 1) + " tok/s", color: "var(--ink-2)" }
    ], { max: 60, unit: "tok/s", label: "MTP draft decode speed" });

    const extra = [];
    b.vision.forEach(v => extra.push(["Vision chat", "Bonsai 2.5 " + v.model,
      "works", num(v.wall, 1) + " s · " + num(v.decode, 1) + " tok/s"]));
    b.swe.forEach(x => extra.push([x.task.replace(/_/g, " "), "Bonsai 2.5 " + x.model,
      x.pass ? "pass" : "fail", num(x.wall, 1) + " s · " + x.turns + " turns"]));
    table("#bonsai25-extra", ["Test", "Model", "Outcome", "Time"], extra);

    table("#ternary-pack-table",
      ["Cards", "Packing", "Prompt tok/s", "Reply tok/s"],
      D.ternary.singleT4.map(r => ["One T4", r.packing, r.pp512, r.tg128])
        .concat(D.ternary.dualT4.map(r => ["Two T4s", r.packing, r.pp512, r.tg128])));

    const images = D.imageModels.slice().sort((a, b) => b.bestThroughput - a.bestThroughput);
    barChart("#image-bars", images.map(m => ({
      label: m.name,
      sub: `${m.steps} steps · ${m.bestMode.replace(/_/g, " ")}`,
      value: m.bestThroughput,
      display: num(m.bestThroughput) + " img/h",
      color: "var(--accent)"
    })), { max: 400, unit: "img/h", label: "Images per hour by model" });

    const videos = D.videoModels.slice().sort((a, b) => a.perClip - b.perClip);
    barChart("#video-bars", videos.map(m => ({
      label: videoName(m),
      sub: `${m.frames} frames · ${m.steps} steps`,
      value: m.perClip,
      display: num(m.perClip, 1) + " s",
      color: m.perClip < 60 ? "var(--good)" : "var(--accent)"
    })), {
      max: 1200, floor: 10, log: true,
      axis: ["10 s", "100 s", "1000 s"],
      label: "Video seconds per clip, log scale"
    });

    table("#image-table",
      ["Model", "Seconds / image", "Images / hour", "VRAM (GiB)", "Quality score"],
      images.map(m => [m.name, num(m.coldMedian, 1), num(m.bestThroughput), (m.peakVramMiB / 1024).toFixed(1), m.qualityScore]));

    table("#video-table",
      ["Configuration", "Frames", "Seconds / clip", "Total seconds", "VRAM (GiB)", "Quality score"],
      videos.map(m => [videoName(m), m.frames, num(m.perClip, 1), num(m.wall, 1), (m.peakVramMiB / 1024).toFixed(1), m.qualityScore]));

    const tune = D.fineTuning.results;
    const isOOM = r => String(r.result).includes("OOM");
    const done = tune.filter(r => !isOOM(r));
    const lean = Math.min(...done.map(r => r.peakMiB));
    const heavy = Math.max(...done.map(r => r.peakMiB));
    $("#tune-note").textContent = "Unsloth completes at " + gib(lean) + " GiB peak. The stock transformers path peaks at " +
      gib(heavy) + " GiB, and the version with the Unsloth import blocked runs out of memory.";
    barChart("#tune-bars", tune.map(r => ({
      label: clean(r.arm).replace(/^soup /, ""),
      sub: isOOM(r) ? "ran out of memory" : "completed",
      value: r.peakMiB / 1024,
      display: isOOM(r) ? "OOM at " + gib(r.peakMiB) + " GiB" : gib(r.peakMiB) + " GiB",
      color: isOOM(r) ? "var(--bad)" : "var(--good)"
    })), { max: 16, unit: "GiB", threshold: 15, label: "Fine-tuning memory use" });

    barChart("#h3-bars", D.h3.weightsGiB.map(w => ({
      label: w.name,
      value: w.gib,
      display: num(w.gib, 1) + " GiB",
      color: w.gib <= 15 ? "var(--good)" : "var(--ink-2)"
    })), { max: 130, unit: "GiB", threshold: 15, label: "MiniMax-H3 weights versus one T4" });

    table("#tune-table",
      ["Method", "Result", "Peak memory (GiB)", "Training loss"],
      D.fineTuning.results.map(r => [clean(r.arm), isOOM(r) ? "ran out of memory" : r.result, gib(r.peakMiB), r.loss === null ? "n/a" : r.loss]));

    table("#h3-table",
      ["Precision", "Memory needed (GiB)", "Fits one T4"],
      D.h3.weightsGiB.map(w => [w.name, w.gib, w.gib <= 15 ? "yes" : "no"]));

    engineTable("#engines-table", D.engines.inference);
    engineTable("#engines-ft-table", D.engines.finetuning);
    $("#engines-verdict").textContent = D.engines.verdict;
    renderFinder();
    renderExplorer();
    renderCompare();
    renderScaling();
    renderPlanner();
    if (D.index) failureTable("#failure-table", D.index.failures);

    const limits = $("#caveats");
    limits.innerHTML = "";
    D.limitations.forEach(t => limits.append(el("li", "", clean(t))));
    $("#sources").innerHTML = "Source: personal research and benchmarking notes at <a href=\"https://blog.sdad.pro/\" target=\"_blank\" rel=\"noopener\">blog.sdad.pro</a>.";
    $("#generated").textContent = "Data updated " + D.generated + ".";
  }

  render();

  document.querySelectorAll(".mobile-menu a").forEach(a => {
    a.addEventListener("click", () => {
      const menu = a.closest(".mobile-nav");
      if (menu) menu.open = false;
    });
  });

  const navGroups = [...document.querySelectorAll(".nav-group")];
  navGroups.forEach(g => {
    g.querySelectorAll("a").forEach(a => a.addEventListener("click", () => { g.open = false; }));
  });
  document.addEventListener("click", e => {
    if (!e.target.closest(".nav-group")) navGroups.forEach(g => { g.open = false; });
  });
  document.addEventListener("keydown", e => {
    if (e.key === "Escape") {
      navGroups.forEach(g => { g.open = false; });
      document.querySelectorAll(".mobile-nav").forEach(m => { m.open = false; });
    }
  });

  const spy = () => {
    const links = [...document.querySelectorAll(".site-nav a[href^='#']")];
    let current = null;
    links.forEach(a => {
      const target = document.getElementById(a.getAttribute("href").slice(1));
      if (!target) return;
      const r = target.getBoundingClientRect();
      if (r.top <= 160 && r.bottom > 100) current = a;
    });
    links.forEach(a => {
      if (a === current) a.setAttribute("aria-current", "true");
      else a.removeAttribute("aria-current");
    });
  };
  let ticking = false;
  addEventListener("scroll", () => {
    if (ticking) return;
    ticking = true;
    requestAnimationFrame(() => { spy(); ticking = false; });
  }, { passive: true });
  spy();
})();
