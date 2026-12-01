# Translating the Rytm site to English

Each Swedish source file under `src/` gets an English twin under `src-en/` with the SAME relative path and
file name (for example `src/pages/appen.html` -> `src-en/pages/appen.html`).

Keep exactly as they are
- Every HTML tag, attribute name, class, id, `data-*` attribute and its value, inline `style`, and the order of elements.
- Every placeholder in double curly braces such as `{{PHONE_APP}}`, `{{CTA}}`, `{{APP}}`, and comment markers
  such as `<!--BODY-->`.
- Every `href` and `src` value, including the Swedish file names (`cykeln.html`, `fragor.html`).
- Any metadata lines at the top of a file (for example lines such as `title: ...`): keep the key, translate the value.
- Numbers, units and scientific references (author names, journal names, years, DOIs, URLs).

Translate
- All visible text, plus the values of `aria-label`, `alt`, `title` and `placeholder` attributes.

Style
- Rytm is a training and nutrition app for women that follows the menstrual cycle. Voice: calm, plain, concrete,
  confident. Short sentences. Neutral international English. No exclamation marks, no em dashes,
  no hype words.
- Terms: menscykel -> menstrual cycle, mens -> period, follikelfas -> follicular phase, ägglossning -> ovulation,
  lutealfas -> luteal phase, pass -> session or workout, övningar -> exercises, recept -> recipes,
  kost -> nutrition, veckomeny -> weekly menu, inköpslista -> shopping list, hämtmat -> takeaway,
  personbästa -> personal best, kunskap -> knowledge, frågor -> questions, pris -> pricing.
- Headings on this site often have a plain half and an italic half in `<em>`. Keep that split and make both
  halves read naturally in English.
- Do not add claims that are not in the Swedish text. Health statements stay as careful as in the source.
- No å, ä or ö may remain in visible text (they may remain inside href values).

When done, check each file: the number of `<` characters and the list of `{{...}}` placeholders must match
the Swedish source exactly. A quick check from the site folder:
`for f in <your files>; do a=$(grep -o '<' src/$f | wc -l); b=$(grep -o '<' src-en/$f | wc -l); echo "$f $a $b"; done`
