/* The CLI and browser fill the same Markdown files. Keep the renderer text-only. */
const FiddyCent = (() => {
  const fields = ["project", "release", "licensor", "repository", "contact"];
  const schedule = "SCHEDULE-A-FORBIDDEN-ENTITIES.md";

  function validate(key, value) {
    if (typeof value !== "string" || !value || value.trim() !== value)
      return "Enter a value without leading or trailing spaces.";
    if (/[<>{}\[\]*`\\~]|[\p{C}\p{Z}]/u.test(value.replaceAll(" ", "")))
      return "Use plain text on a single line, without markup.";
    if (key === "repository") {
      const message = "Use a public HTTPS link without credentials, query or fragment.";
      if (!/^https:\/\/[^/]/i.test(value) || /[\s?#]/.test(value)) return message;
      try {
        const url = new URL(value);
        if (!url.hostname || url.username || url.password || value.split("/")[2].includes("@")) return message;
      } catch { return message; }
    }
    if (key === "contact" && !/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(value))
      return "Enter a public email address.";
    return "";
  }

  // Compare one code point at a time to avoid context-sensitive final sigma.
  // Expand ligatures and both sharp S forms, while keeping dotless i distinct.
  const fold = name => Array.from(name, c => c === "ı" ? c : c.toUpperCase().toLowerCase())
    .join("").replaceAll("ß", "ss");
  function parse(text, preset = false) {
    const allowed = preset ? ["entities"] : [...fields, "entities"];
    let data;
    try { data = JSON.parse(text); }
    catch { throw Error("Choose a valid JSON file."); }
    // A release or preset is flat. Count keys in the source as well so a second
    // entities field cannot silently discard names during JSON.parse.
    const keys = text.match(/"(?:[^"\\]|\\.)*"\s*:/g) || [];
    if (!data || typeof data !== "object" || keys.length !== allowed.length ||
        Object.keys(data).length !== allowed.length || !allowed.every(k => Object.hasOwn(data, k)))
      throw Error(preset ? "A preset must contain only an entities list." :
        "Choose a release.json with exactly the six public fields.");
    if (!preset) for (const key of fields) {
      const message = validate(key, data[key]);
      if (message) throw Error("Invalid " + key + ". " + message);
    }
    if (!Array.isArray(data.entities) || data.entities.some(name => validate("entity", name)))
      throw Error("Use a list of public names, one plain string per entity.");
    if (new Set(data.entities.map(fold)).size !== data.entities.length)
      throw Error("Duplicate entity name. Check the list and try again.");
    return data;
  }

  function render(data, source, includeBadge) {
    const entries = data.entities.map(name => "- " + name).join("\n");
    const values = {...data, entities: entries || "No entities are named for this release."};
    const files = {};
    for (const [name, template] of Object.entries(source.templates))
      files[name] = template.replace(/{{([a-z_]+)}}/g, (_, field) => values[field]);
    const heading = "### Schedule A: Forbidden Entities\n";
    const position = files.LICENSE.indexOf(heading);
    if (position < 0) throw Error("The license template is missing Schedule A.");
    files[schedule] = files.LICENSE.slice(position + 2);
    files["release.json"] = JSON.stringify(data, null, 2) + "\n";
    if (includeBadge) {
      files[source.badgePath] = source.badge;
      files["README-license.md"] = files["README-license.md"].trimEnd() + "\n\n" + source.badgeLink + "\n";
    }
    return files;
  }

  // Uncompressed ZIP with UTF-8 filenames. Each file has a local header and
  // central directory record. Fixed timestamps make repeated exports identical.
  function zip(files) {
    const encoder = new TextEncoder();
    const chunks = [], index = [];
    let offset = 0, size = 0;
    for (const [name, value] of Object.entries(files)) {
      const path = encoder.encode(name), body = encoder.encode(value);
      let crc = -1;
      for (const byte of body) {
        crc ^= byte;
        for (let i = 0; i < 8; i++) crc = (crc >>> 1) ^ ((crc & 1) ? 0xedb88320 : 0);
      }
      const local = new DataView(new ArrayBuffer(30));
      local.setUint32(0, 0x04034b50, true);
      local.setUint16(4, 20, true);
      local.setUint16(6, 0x800, true);
      local.setUint16(12, 33, true); // January 1, 1980
      local.setUint32(14, ~crc, true);
      local.setUint32(18, body.length, true);
      local.setUint32(22, body.length, true);
      local.setUint16(26, path.length, true);
      const central = new DataView(new ArrayBuffer(46));
      central.setUint32(0, 0x02014b50, true);
      central.setUint16(4, 20, true);
      new Uint8Array(central.buffer, 6, 26).set(new Uint8Array(local.buffer, 4, 26));
      central.setUint32(42, offset, true);
      chunks.push(local, path, body);
      index.push(central, path);
      offset += 30 + path.length + body.length;
      size += 46 + path.length;
    }
    const end = new DataView(new ArrayBuffer(22));
    end.setUint32(0, 0x06054b50, true);
    end.setUint16(8, index.length / 2, true);
    end.setUint16(10, index.length / 2, true);
    end.setUint32(12, size, true);
    end.setUint32(16, offset, true);
    return new Blob([...chunks, ...index, end], {type: "application/zip"});
  }
  return {fields, schedule, validate, fold, parse, render, zip};
})();
