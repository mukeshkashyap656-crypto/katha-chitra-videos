# Scene engine — episode sirf list se (code nahi)

Naya episode = sirf ek file `episodes/bhagN/episode.json`. Usme `SHOTS` ho to video system apne aap
`tools/engine/` se chitra, awaaz, camera, subtitle, logo, subscribe widget aur cover bana deta hai.
Jaanch: `python3 tools/engine/spec.py episodes/bhagN/episode.json` → "OK" ya galtiyon ki list.
Poora udaharan: `episodes/bhag6/episode.json`.

## Keys
| key | kya |
|---|---|
| `NAME` | `Ramayan_BhagN_<Title_Words>` (video file ka naam) |
| `COVER_NAME` | `Ramayan_BhagN_Cover` |
| `BHAG` | number |
| `QUESTION` | upar title box ka sawaal (Hindi, chhota) |
| `LINES` | `id: [hindi text, rate, pitch]` — kram se. Kathavachak `n1, n2...` `"+0%","+0Hz"`; Ram `"+2%","+10Hz"`; Vishwamitra `"-12%","-16Hz"`; Lakshman `"+0%","+4Hz"`; devta `"-15%","-25Hz"`; rakshas `"-10%","-30Hz"`. Aakhri line kathavachak ki: agle bhaag ka sawaal + "कमेंट में लिखिए: जय श्री राम" |
| `SPEAKER` | `line id: character` (kathavachak wali lines mat likho) |
| `KEYWORDS` | `line id: [1-2 khaas shabd]` — subtitle mein peele |
| `NEW_CHARS` | naya character (neeche) |
| `SHOTS` | shot list (neeche) |
| `COVER` | `{"bg": ..., "tag": "chhoti line", "cast": [1-2 characters]}` |
| `VERSION` | sudhaar par 1 badhao |

## SHOTS — har shot
`{"line": "vm1", "bg": "cloudvan", "cam": "auto", "mood": "none", "chip": "2-3 shabd", "at_word": "...", "cast": [...]}`
- `line`: kaunsi line chal rahi hai. Ek line ke kai shot ho sakte hain; doosra shot `at_word` (us line ka koi shabd) se shuru hota hai, jaise naam pukaarte hi cut.
- `bg`: `morning` (subah ka jungle), `cloudvan` (pahad ke paas baadal jaisa van), `divine` (sunehra aakash, devta/avatar), `ghorvan` (ghana andhera jungle), `ashram` (ashram + yagya kund), `river` (nadi kinara, naav), `palace` (raj-darbar, gaddi + chhatra).
- `cam`: `auto` (khud tay karega) | `wide` (sab poore) | `speaker` (bolne wale ka close-up, padosi poora bahar) | `two` (bolne wala + paas wala).
- `mood` (rang se bhaav): `none, joy, sorrow, anger, fear, wonder, night`. anger/fear par dhol, wonder par chamak ki awaaz apne aap.
- `chip`: hisse ki chhoti Hindi heading (optional).
- `src`: granth ka hawala upar beech mein patta, jaise `"श्रीमद्भागवत 10.89.14–17"` (optional, 40 akshar tak; jab baat asli granth se ho tab lagao). Naya style: STYLE_NAYA.md.
- `show`: (Bhag 9 se zaroori) ek line mein: is line mein jo bola ja raha hai wo screen par kya dikhega — kaun kya kar raha hai + chehre/sharir ka bhaav. Jo line mein hai wahi dikhna chahiye (NIYAM.md section 13).
- `cast`: 0-4 log: `{"who": "ram", "x": 620, "pose": "stand", "face": "neutral", "look": "auto"}`
  - `x`: 150-1210 (beech 680). Do logon mein kam se kam 260 ka faasla (bade devta/rakshas ke saath 330) — koi kisi par na chadhe.
  - `pose`: `stand, namaste, talk, bless, point, raise, walk (+ "to_x"), sit, bow, angry, dukh` (ek haath seene par). Aashirvaad/dilasa = `bless` (kohni neeche, hatheli kandhe ke paas).
  - `face`: `neutral, smile, joy, sad, worry, angry, firm, stern, shock` — kahani ke us pal ke hisaab se, peechhe walon ka bhi.
  - `look`: `auto` (bolne wale ki taraf) | `left` | `right` | `front`.
  - `shadow: true` — rakshas pehli baar: kaali parchhai + laal aankhen. Agle shot mein bina shadow ke dikhao.

## Characters (pehle se bane — roop character bible wala, mat badlo)
`ram, lakshman, vishwamitra, vasishtha, dasharatha, rishi1` (sleti jata, bhagwa), `rishi2` (kaali jata, safed),
`mantri, darbari1-4, maricha, subahu` (rakshas: bade, seeng, daant, kaali-laal chamak).

## NEW_CHARS — naya character (roop Valmiki se tay karke)
`"vaman": {"name": "वामन", "kind": "m", "child": true, "skin": "#3a5aa0", "hair": "#140c08", "tunic": "#f2c230", "sash": "#f6f0e2", "upper": "#f2c230", "lower": "#f2c230", "hem": "#e8902a", "bare": true, "skirt": 1.3, "kamandalu": true, "tilak": true, "glow": "gold"}`
- `kind`: `m` / `f` (f ke liye `saree`, `blouse`, `border` rang). `name` Hindi mein zaroori.
- Devta: `"big": true, "glow": "gold"`. Rakshas: `"big": true, "glow": "dark", "rakshas": true`. Insaan: big/glow nahi (sab insaan ek size, sir ke peechhe chamak nahi).
- Aur cheezein: `crown, jewel, beard, mous, jatabun, tilak, mala, kamandalu, ajina` (mrigchhala rang), `tall, build, belly, age, fw, fh`.

## Action (fx) aur udna (lift) — 20 Nov 2026
- Shot mein `"fx": [...]`:
  - `{"type": "astra", "from": "ram", "to": "maricha", "at_word": "चलाकर", "color": "#9fe0ff", "result": "thrown"}` — chamakta baan `from` se `to` tak, takkar par roshni + awaaz. `result`: `thrown` (door udkar gaayab, jaise Maricha samudra mein), `fall` (gir kar dheere gaayab, khoon nahi), `none`.
  - `{"type": "rain", "color": "#b0101a"}` — barish (laal = rakt varsha).
- Cast mein `"lift": 0-400` — character aasmaan mein (jaise rakshas upar se aate hain). Camera unhe poora dikhata hai.
- Astra ya chalne wale shot mein camera wide rehta hai (action ya poora raasta frame se bahar nahi jaata).

## Insaani harkat ki settings (build.py `STYLES`, har character ki apni)
`rest` (haath ke rest angle), `gest` (kaunse ishare), `gap`/`gs` (ishare ka gap/zor), `sway`, `tempo` (saans), `lean` (0 hi rakho), `talkel` (bolte waqt forearm kitna uthe, rad), `nod` (sir ka hilna, 1.0 = aam). Sir alag layer hai (`part="head"`, `head_js`): nod, anticipation, shot-shuru ka settle. Naye character ka style `body_style()` khud chunta hai (_female/_elder/_man/_devta/_rakshas).
