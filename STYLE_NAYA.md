# Naya style (2 Dec 2026, owner ka hukm): "ab se yahi style chahiye"

Owner ne ek reference video diya (3 min, 1080x1920, 30fps, kahani + shlok ka naam, ek doosre channel ka). Ab se SAARE Katha Chitra videos (naye topic, tyohar, bhagwan, viral, aur hafte ka Ramayan) is andaaz mein banenge.
Sirf ANDAAZ seekho. Us channel ka naam, logo, handle ya uske kirdaar kabhi mat lo. Hamara logo (Katha Chitra) hi lagega.

## Kya dikhta hai (reference se dekha)
1. SET mein gehraai: aage kirdaar, beech mein mandir/mehraab/stambh, peeche ped, pahaad, badal, aasmaan. Chitra platform jaisa nahi, jaise chhota 3D set. Mote kale kinare, seedhe-saade rang (peela, sona, laal, neela, hara), upar ki taraf roshni.
2. KAMERA hamesha chalta hai: dheere paas jaana, peeche se kirdaar ko dekhte hue andar jaana, upar se poora shehar/mela dikhana, neeche se bade kirdaar ko dikhana. Ek hi tasveer 3 second se zyada na ruke.
3. KIRDAAR bade, aadhe se zyada screen bharte hain (kamar se upar mukhya). Chehre par saaf bhaav: gussa (bhauhen), aansu, muskaan, hairaani. Bhagwan/devi ke peeche halka glow aur taj. Bheed wale kirdaar peeche chhote, par unke bhaav bhi kahani ke hisaab se.
4. Naam ka chip: jab naya bada kirdaar aaye, uske upar chhota patta "भगवान विष्णु". Granth ka hawala upar patta: "श्रीमद्भागवत 10.89.14–17" jab koi baat asli granth se ho.
5. SUBTITLE neeche, bada, mota, saaf; bola ja raha SHABD peela (highlight) ho jaata hai, baaki safed. Ek baar mein 3-4 shabd.
6. AWAAZ: ek hi kathavachak, saaf, bhaav ke saath; bhaav ke hisaab se dheema/tez, rukna jahan baat bhaari ho. Peeche halka sangeet, kahani ke mod ke saath (shaant, ghabrahat, jeet). Ghadi ki tarah kabhi na ruke.
7. Aakhir mein apna subscribe widget (Katha Chitra), aakhri line ke saath.
8. Lambai: reference 3 min ka hai. Hamare Shorts abhi 60-90 sec (owner ne lambai ka faisla abhi nahi bataya).

## Hamare purane niyam jo jaise ke taise rehte hain
- Kirdaar har scene mein ek jaisa. Haath mein UNGLIYAN dikhni chahiye (reference ke kirdaaron ke haath lakdi ki gudiya jaise hain, wo mat copy karo, owner ko "puppet" nahi chahiye).
- Scene = jo bola ja raha hai wahi dikhe. Bhaav chehre aur badan se, cheezon se nahi.
- Do kirdaar ek doosre par chadhein nahi. Insaan barabar size, bhagwan/rakshas bade + glow.
- Granth ya sources se bahar kuch na jodo; jo pakka na ho wo mat banao.
- Director check poora video dekh kar, phir hi post.

## Jahan lagana hai (kaam baaki)
- tools/engine: set ko parat-wale (aage/beech/peeche) banana, kamera chalna (zoom/pan/parallax), naam chip, granth patta, shabd-highlight subtitle.
- Naye kirdaar (bhagwan, devi, rishi, bhakt) ka roop pehle tay karna (BODY.md / character bible), phir banana.

## Tasveerein (seekhne ke liye): `style_ref/`
- `reference_18_frames.jpg` — reference video ke 18 frame (har 10 sec). `reference_3_close_frames.jpg` — 3 bade frame (set, kirdaar, subtitle). `reference_12_sec_flow.jpg` — 12 sec ka flow (0.5 sec ke frame, kamera kaise chalta hai).
- `hamara_abhi_ka_look_Bhag9.jpg` — hamara abhi ka look (Bhag 9) taaki farak dikhe.

## Reference aur hamare mein farak (2 Dec 2026, dono tasveer dekh kar)
1. Reference POORI screen (1080x1920) bharta hai, koi sajaawati frame/dibba nahi; hamare mein bada frame + chhoti khidki (kirdaar chhote).
2. Reference mein kirdaar screen ki aadhi se zyada oonchai lete hain (kamar se upar bade); hamare 25% ke aas-paas.
3. Reference mein set ki 3 parat: aage khamba/mehraab/patte, beech mein kirdaar, peeche pahaad/ped/mandir/aasmaan. Hamare mein ek hi samtal tasveer.
4. Reference mein subtitle tasveer ke upar (neeche), mote safed akshar, bola jaane wala shabd peela; koi alag dibba nahi. Hamare mein alag gehra dibba.
5. Reference mein naam ka chip kirdaar ke upar uske saath; granth ka hawala upar patte mein.
Isliye engine ko naya mod chahiye: episode.json mein `"STYLE": "full"` (poori screen, bade kirdaar, 3 parat ka set, subtitle tasveer ke upar). Purana mod (`STYLE` na ho) jaisa hai waisa chalta rahe, taaki purane episode na bigdein. Helper ko engine badalne ki azadi hai (CLAUDE.md "Code ki azadi"); naye mod ki jaanch pehle ek chhote test episode par karo.
