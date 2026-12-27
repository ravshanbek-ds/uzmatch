"use strict";
const el = id => document.getElementById(id);
const samples = [
  ["qoqon", el("source").value, true, false],
  ["g'isht", "Ғишт · Gʻisht · g’isht\nҒиштдан қурилган уй", false, true],
  ["olma", "Olma · олма\nOʻlma · ўлма", false, true]
];
const restore = document.createElement("button");
restore.id = "restore";
restore.hidden = true;
el("sampleLabel").parentElement.append(restore);
const labels = {
  restore: ["Matnimni tiklash", "Restore my text"],
  queryLabel: ["Qidiruv so‘zi", "Search for"],
  textLabel: ["Matn", "Your text"],
  markLabel: ["Apostroflarni e’tiborsiz qoldirish", "Ignore apostrophes"],
  wordLabel: ["Faqat butun so‘z", "Whole words only"],
  resultLabel: ["Natija", "Results"],
  sampleLabel: ["Misollar", "Try"],
  subtitle: ["Lotin va kirill yozuvidagi o‘zbekcha so‘zlarni toping. Natijada asl imlo saqlanadi.", "Find Uzbek words in Latin and Cyrillic. Keep the spelling from the original text."],
  docs: ["Qo‘llanma", "Guide"],
  local: ["Bu JavaScript demosida matn brauzeringizda qoladi.", "This JavaScript demo keeps your text in your browser."],
  copy: ["Kodni nusxalash", "Copy code"],
  locale: ["English", "O‘zbekcha"],
  report: ["Xato haqida yozish ↗", "Report an example ↗"]
};
let en = location.hash === "#en" ? 1 : 0;

const copyStatus = document.createElement("div");
copyStatus.setAttribute("role", "status");
el("copy").parentElement.after(copyStatus);
let copyRequest = 0;

function renderBadges(spans, chars) {
  const badges = el("spans");
  const limit = 5;
  badges.replaceChildren();

  function appendBadges(matches) {
    for (const [a,b] of matches) {
      const badge = document.createElement("span");
      badge.textContent = "[" + a + ":" + b + "] " + chars.slice(a,b).join("");
      badges.append(badge);
    }
  }

  appendBadges(spans.slice(0, limit));
  if (spans.length <= limit) return;

  const toggle = document.createElement("button");
  toggle.type = "button";
  badges.append(toggle);
  function setExpanded(expanded) {
    toggle.setAttribute("aria-expanded", String(expanded));
    toggle.textContent = expanded
      ? ["Kamroq ko‘rsatish", "Show fewer"][en]
      : ["Barchasini ko‘rsatish", "Show all"][en] + " (" + spans.length + ")";
    if (expanded) {
      appendBadges(spans.slice(limit));
    } else {
      while (toggle.nextSibling) toggle.nextSibling.remove();
    }
  }
  setExpanded(false);
  toggle.onclick = () => setExpanded(toggle.getAttribute("aria-expanded") !== "true");
}

function render() {
  const source = el("source").value, query = el("query").value;
  const loose = el("loose").checked, whole = el("whole").checked;
  const spans = search(source, query, loose, whole);
  const chars = Array.from(source), preview = el("preview");
  preview.replaceChildren();
  let last = 0;
  for (const [a,b] of spans || []) {
    const mark = document.createElement("mark");
    mark.textContent = chars.slice(a,b).join("");
    preview.append(chars.slice(last,a).join(""), mark);
    last = b;
  }
  preview.append(chars.slice(last).join(""));
  renderBadges(spans || [], chars);
  el("count").textContent = spans ? spans.length + (en ? (spans.length === 1 ? " match" : " matches") : " ta") : "—";
  el("hint").textContent = !source.trim() ? ["Qidirish uchun matn kiriting.", "Enter text to search."][en]
    : !spans ? ["Qidiruv so‘zini kiriting.", "Enter a searchable word."][en]
    : !spans.length ? ["Moslik topilmadi. Boshqa so‘z kiriting.", "No matches. Try another word."][en]
    : loose ? ["Apostrofsiz qidiruvda olma va oʻlma bir xil hisoblanadi.", "Ignoring apostrophes makes olma and oʻlma match the same query."][en]
    : ["[a:b] matndagi a-belgidan b-belgigacha bo‘lgan qism. Hisob 0 dan boshlanadi, b kirmaydi.", "[a:b] gives the original Python slice. The first index is zero and the end is excluded."][en];
  const code = ["# python -m pip install uzmatch", "from uzmatch import finditer, search_key", "", "text = " + JSON.stringify(source),
    "query = " + JSON.stringify(query), "loose = " + (loose ? "True" : "False"),
    "if search_key(query, loose=loose):",
    "    for hit in finditer(text, query, loose=loose, whole_word=" + (whole ? "True" : "False") + "):",
    "        print(hit.start, hit.end, hit.text)"];
  el("python").textContent = code.join("\n");
  copyRequest++;
  copyStatus.textContent = "";
}

function translate() {
  document.documentElement.lang = en ? "en" : "uz";
  el("locale").lang = en ? "uz" : "en";
  for (const [id,pair] of Object.entries(labels)) el(id).textContent = pair[en];
  const accent = document.createElement("em");
  accent.textContent = en ? "One search." : "Bitta qidiruv.";
  el("headline").replaceChildren(en ? "Two scripts. " : "Ikki yozuv. ", accent);
  el("docs").href = "https://github.com/ravshanbek-ds/uzmatch" + (en ? "#readme" : "/blob/main/README.uz.md");
  render();
}
el("locale").onclick = () => { location.hash = en ? "uz" : "en"; };
window.onhashchange = () => { en = location.hash === "#en" ? 1 : 0; translate(); };
let edited = false;
let saved = null;
for (const id of ["source","query","loose","whole"]) {
  el(id).addEventListener("input", () => {
    edited = true;
    render();
  });
}

function applyExample(values) {
  [el("query").value, el("source").value, el("loose").checked, el("whole").checked] = values;
  render();
}

for (const button of document.querySelectorAll("[data-id]")) button.onclick = () => {
  if (edited) {
    saved = [el("query").value, el("source").value, el("loose").checked, el("whole").checked];
    restore.hidden = false;
    edited = false;
  }
  applyExample(samples[button.dataset.id]);
};
restore.onclick = () => {
  applyExample(saved);
  saved = null;
  edited = true;
  restore.hidden = true;
  el("query").focus();
};
el("copy").onclick = async () => {
  const request = ++copyRequest;
  copyStatus.textContent = "";
  try {
    await navigator.clipboard.writeText(el("python").textContent);
    if (request !== copyRequest) return;
    copyStatus.textContent = en ? "Copied" : "Nusxalandi";
  } catch {
    if (request !== copyRequest) return;
    const range = document.createRange();
    range.selectNodeContents(el("python"));
    window.getSelection().removeAllRanges();
    window.getSelection().addRange(range);
    copyStatus.textContent = en
      ? "Code selected. Choose Copy from the menu or use your keyboard shortcut."
      : "Kod belgilandi. Menyudan “Nusxalash”ni tanlang yoki klaviatura yorlig‘idan foydalaning.";
  }
};
translate();
