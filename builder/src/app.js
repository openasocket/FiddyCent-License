(() => {
  const $ = id => document.getElementById(id);
  const source = JSON.parse($("source").textContent);
  const {fields, validate, render, fold, parse, zip} = FiddyCent;
  const names = {project: "Project name", release: "Version", licensor: "Licensor",
    repository: "Repository URL", contact: "Contact email"};
  const papers = $("document");
  let entities = [], previous = null, files = {}, replaceDraft, timer;
  const data = () => ({...Object.fromEntries(fields.map(key => [key, $(key).value])), entities});
  const empty = () => !fields.some(key => $(key).value) && !entities.length && !$("entity").value && !$("badge").checked;
  const svg = (id, cls) => {
    const el = document.createElementNS("http://www.w3.org/2000/svg", "svg");
    el.setAttribute("aria-hidden", "true");
    if (cls) el.setAttribute("class", cls);
    const use = document.createElementNS(el.namespaceURI, "use");
    use.setAttribute("href", "#" + id);
    el.append(use);
    return el;
  };
  for (let i = 0; i < 36; i++) {
    const ellipse = document.createElementNS($("engraving").namespaceURI, "ellipse");
    for (const [key, value] of Object.entries({cx: 50, cy: 50, rx: 40, ry: 21, transform: "rotate(" + i * 5 + " 50 50)"}))
      ellipse.setAttribute(key, value);
    $("engraving").append(ellipse);
  }
  $("badgeImg").src = "data:image/svg+xml;charset=utf-8," + encodeURIComponent(source.badge);

  function notify(text, warn = false) {
    const box = $("message");
    clearTimeout(timer);
    box.hidden = false;
    box.classList.toggle("warn", warn);
    box.textContent = text;
    timer = setTimeout(() => { box.hidden = true; }, warn ? 6500 : 3800);
  }
  function invalid(key, message) {
    const field = $(key);
    const error = $(key + "-error") || document.createElement("span");
    error.id = key + "-error";
    error.className = "error";
    error.hidden = !message;
    error.textContent = message;
    field.setAttribute("aria-invalid", String(!!message));
    field.setAttribute("aria-describedby", error.id);
    (key === "entity" ? field.parentElement : field).after(error);
  }
  function check() {
    let focus;
    for (const key of fields) {
      const message = validate(key, $(key).value);
      invalid(key, message);
      if (message) focus ||= $(key);
    }
    if ($("entity").value.trim()) {
      invalid("entity", "Add this name or clear it before exporting.");
      focus ||= $("entity");
    }
    if (scheduleConflict()) {
      invalid("release", "Use a new version for a changed Schedule A.");
      focus ||= $("release");
    }
    if (focus) {
      if (document.body.classList.contains("expanded")) expand();
      focus.focus();
      notify("Check the highlighted release details.", true);
    }
    return !focus;
  }

  function inline(el, text) {
    // Build a small Markdown subset with text nodes. Never interpret input as HTML.
    for (const part of text.split(/(\*\*[^*]+\*\*|`[^`]+`)/)) {
      if (part.startsWith("**") && part.endsWith("**")) {
        const b = document.createElement("strong");
        b.textContent = part.slice(2, -2);
        if (b.textContent.startsWith("⟨")) b.className = "placeholder";
        el.append(b);
      } else if (part.startsWith("`") && part.endsWith("`")) {
        const code = document.createElement("code");
        code.textContent = part.slice(1, -1);
        el.append(code);
      } else el.append(part);
    }
  }
  function preview(reset = false) {
    const current = data();
    for (const key of fields) if (!current[key]) current[key] = "⟨" + names[key] + "⟩";
    files = render(current, source, $("badge").checked);
    const key = papers.value;
    const paper = $("paper"), position = $("viewer").scrollTop;
    const raw = $("raw").getAttribute("aria-pressed") === "true";
    $("fileName").textContent = key;
    $("fileCount").textContent = Object.keys(files).length + " files in ZIP";
    $("raw").hidden = key === "release.json";
    paper.replaceChildren();
    if (key === "release.json" || raw) {
      const pre = document.createElement("pre");
      pre.textContent = key === "release.json" ? JSON.stringify(data(), null, 2) : files[key];
      paper.append(pre);
    } else {
      for (const section of files[key].trim().split("\n\n")) {
        if (section.startsWith("# ")) {
          const row = document.createElement("div"), title = document.createElement("h2");
          row.className = "docHead";
          if (key === "LICENSE") {
            title.className = "licenseTitle";
            const subtitle = document.createElement("span");
            subtitle.textContent = "Software License";
            title.append("FiddyCent", subtitle);
          } else title.textContent = section.slice(2);
          row.append(title, svg("seal", "seal"));
          paper.append(row);
        } else if (/^##+#? /.test(section)) {
          const heading = document.createElement("h3");
          heading.textContent = section.replace(/^#+ /, "");
          paper.append(heading);
        } else if (section.startsWith("- ")) {
          const list = document.createElement("ul");
          for (const item of section.split("\n")) {
            const li = document.createElement("li");
            li.textContent = item.slice(2);
            list.append(li);
          }
          paper.append(list);
        } else if (section.startsWith("[![")) {
          const image = $("badgeImg").cloneNode();
          image.removeAttribute("id");
          paper.append(image);
        } else {
          const p = document.createElement("p");
          inline(p, key === "README-license.md" ? section.replace(/\[([^\]]+)\]\([^)]+\)/g, "$1") : section);
          paper.append(p);
        }
      }
    }
    $("viewer").scrollTop = reset ? 0 : position;
  }

  function scheduleConflict() {
    return previous && previous.release === $("release").value &&
      JSON.stringify(previous.entities) !== JSON.stringify(entities);
  }
  function compare() {
    const diff = $("diff");
    diff.hidden = !previous;
    $("baseline").hidden = !previous;
    if (!previous) return;
    $("baseline").textContent = "Imported " + previous.project + " · " + previous.release;
    const added = entities.filter(name => !previous.entities.includes(name));
    const removed = previous.entities.filter(name => !entities.includes(name));
    diff.textContent = ["Changes from " + previous.release + " · " + added.length + " added · " + removed.length + " removed",
      ...added.map(name => "+ " + name), ...removed.map(name => "− " + name)].join("\n");
    if (scheduleConflict()) diff.textContent += "\nChoose a new version before exporting.";
  }
  function updateList() {
    $("count").textContent = entities.length;
    $("entities").replaceChildren();
    entities.forEach((name, idx) => {
      const li = document.createElement("li"), remove = document.createElement("button");
      remove.className = "icon";
      remove.setAttribute("aria-label", "Remove " + name);
      remove.append(svg("close"));
      remove.onclick = () => {
        entities.splice(idx, 1);
        updateList();
        $("entity").focus();
      };
      li.append(name, remove);
      $("entities").append(li);
    });
    $("anthropic").hidden = entities.some(name => fold(name) === fold(source.preset.entities[0]));
    if (!scheduleConflict()) invalid("release", "");
    compare();
    preview();
  }
  function merge(additions) {
    const before = entities.length;
    const known = new Set(entities.map(fold));
    for (const name of additions) {
      if (!known.has(fold(name))) entities.push(name);
      known.add(fold(name));
    }
    updateList();
    return entities.length - before;
  }
  function add() {
    const name = $("entity").value.trim();
    const message = validate("entity", name);
    if (message || !merge([name])) {
      invalid("entity", message || "That name is already on Schedule A.");
    } else {
      $("entity").value = "";
      invalid("entity", "");
    }
    $("entity").focus();
  }
  for (const key of [...fields, "entity"]) {
    $(key).oninput = () => {
      invalid(key, "");
      if (key === "release") compare();
      if (key !== "entity") preview();
    };
  }
  $("entity").onkeydown = e => { if (e.key === "Enter" && !e.isComposing) add(); };
  $("add").onclick = add;
  $("anthropic").onclick = () => { merge(source.preset.entities); notify("Added Anthropic, PBC to Schedule A."); };
  $("badge").onchange = () => preview();
  papers.onchange = () => preview(true);
  $("raw").onclick = () => {
    $("raw").setAttribute("aria-pressed", String($("raw").getAttribute("aria-pressed") !== "true"));
    preview(true);
  };

  function save(blob, filename) {
    const url = URL.createObjectURL(blob), anchor = document.createElement("a");
    anchor.href = url;
    anchor.download = filename;
    document.body.append(anchor);
    anchor.click();
    anchor.remove();
    setTimeout(() => URL.revokeObjectURL(url), 30000);
  }
  $("export").onclick = () => {
    if (!check()) return;
    const values = data();
    const filename = ["FiddyCent", values.project, values.release].join("-")
      .replace(/[^\p{L}\p{N}._-]+/gu, "-").slice(0, 110);
    save(zip(render(values, source, $("badge").checked)), filename + ".zip");
    notify("ZIP prepared. Review the terms before publishing.");
  };
  $("copyBtn").onclick = async () => {
    if (!check()) return;
    const text = render(data(), source, $("badge").checked)[papers.value];
    try {
      await navigator.clipboard.writeText(text);
      notify("File text copied.");
    } catch {
      $("raw").setAttribute("aria-pressed", "true");
      preview(true);
      const range = document.createRange();
      range.selectNodeContents($("paper"));
      const selection = window.getSelection();
      selection.removeAllRanges();
      selection.addRange(range);
      notify("Text selected. Use your browser’s Copy command.");
    }
  };
  function expand() {
    const on = document.body.classList.toggle("expanded");
    document.querySelector("header").inert = on;
    document.querySelector(".settings").inert = on;
    $("expandBtn").replaceChildren(svg(on ? "close" : "expand"));
    $("expandBtn").title = on ? "Close preview" : "Expand preview";
    $("expandBtn").setAttribute("aria-label", $("expandBtn").title);
    $("expandBtn").focus();
  }
  $("expandBtn").onclick = expand;
  document.addEventListener("keydown", e => {
    if (e.key === "Escape" && document.body.classList.contains("expanded")) expand();
  });

  function replace(values, baseline) {
    replaceDraft = () => {
      for (const key of fields) {
        $(key).value = values?.[key] || "";
        invalid(key, "");
      }
      $("entity").value = "";
      invalid("entity", "");
      entities = values ? [...values.entities] : [];
      previous = baseline ? values : null;
      $("badge").checked = false;
      papers.value = "LICENSE";
      $("raw").setAttribute("aria-pressed", "false");
      updateList();
      $("viewer").scrollTop = 0;
      $("project").focus();
    };
    if (empty()) replaceDraft();
    else $("replaceDialog").showModal();
  }
  $("confirmReplace").onclick = () => { $("replaceDialog").close(); replaceDraft(); };
  $("example").onclick = () => replace(source.example, false);
  $("reset").onclick = () => replace(null, false);
  $("guideBtn").onclick = () => $("guide").showModal();
  $("presets").onclick = () => $("presetDialog").showModal();
  document.querySelectorAll(".dismiss").forEach(el => el.onclick = () => el.closest("dialog").close());
  $("savePreset").onclick = () => {
    $("presetDialog").close();
    if ($("entity").value.trim()) {
      invalid("entity", "Add this name or clear it before saving.");
      $("entity").focus();
      return;
    }
    save(new Blob([JSON.stringify({entities}, null, 2) + "\n"], {type: "application/json"}), "fiddycent-preset.json");
  };
  function choose(kind) {
    $("picker").value = "";
    $("picker").onchange = async () => {
      const file = $("picker").files[0];
      if (!file) return;
      try {
        const isPreset = kind === "preset";
        const values = parse(await file.text(), isPreset);
        if (isPreset) notify("New names added to Schedule A · " + merge(values.entities));
        else replace(values, true);
      } catch (error) { notify(error.message, true); }
    };
    $("picker").click();
  }
  $("loadPreset").onclick = () => { $("presetDialog").close(); choose("preset"); };
  $("import").onclick = () => choose("release");
  updateList();
})();
