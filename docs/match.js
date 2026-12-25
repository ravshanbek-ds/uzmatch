// Browser preview of UzMatch 0.2.0. Spans count Unicode code points as in Python.
"use strict";
function prepare(text, loose) {
  const letters = [..."абвгдеёжзийклмнопрстуфхцчшъьэюяўқғҳöğşç"];
  const latin = "a b v g d e yo j z i y k l m n o p r s t u f x ts ch sh '  e yu ya o' q g' h o' g' sh ch".split(" ");
  const marks = new Set("'ʻʼ‘’\x60´ʹ＇");
  const src = Array.from(text), starts = new Map(), ends = new Map();
  let key = "", prev = "";
  for (let i = 0; i < src.length;) {
    const start = i;
    let ch = src[i++].toLowerCase();
    if (/^([уиg]\u0306|[еo]\u0308|[sc]\u0327)$/u.test(ch + src[i])) {
      ch = (ch + src[i++]).normalize("NFC");
    }
    let part = latin[letters.indexOf(ch)] ?? ch;
    if ((ch === "o" || ch === "g") && marks.has(src[i])) {
      part = ch + "'";
      i++;
    } else if (marks.has(ch)) {
      part = "'";
    } else if (ch === "е" && (!/^\p{L}$/u.test(prev) || "аеёиоуэюяўъь".includes(prev))) {
      part = "ye";
    }
    prev = ch;
    if (loose) part = part.replaceAll("'", "");
    if (!part) continue;
    starts.set(key.length, start);
    key += part;
    ends.set(key.length, i);
  }
  return { key, starts, ends };
}

function search(text, query, loose, whole) {
  const { key, starts, ends } = prepare(text, loose);
  const needle = prepare(query, loose).key;
  if (!needle) return null;
  const spans = [];
  function isWord(i) {
    if (i < 0 || i >= key.length) return false;
    if (key[i] === "'") return /\p{L}$/u.test(key.slice(0, i)) && /^\p{L}/u.test(key.slice(i+1));
    if (/[\uDC00-\uDFFF]/.test(key[i])) i--;
    return /[\p{L}\p{N}_]/u.test(String.fromCodePoint(key.codePointAt(i)));
  }
  let pos = 0;
  while (pos < key.length) {
    const left = key.indexOf(needle, pos);
    if (left < 0) break;
    const right = left + needle.length;
    if (starts.has(left) && ends.has(right) && !(whole && (isWord(left-1) || isWord(right)))) {
      spans.push([starts.get(left), ends.get(right)]);
      pos = right;
    } else {
      pos = left + 1;
    }
  }
  return spans;
}
