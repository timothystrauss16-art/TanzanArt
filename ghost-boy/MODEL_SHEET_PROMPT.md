# GHOST BOY — Model Sheet & Reusable Image Prompts

> **STATUS (10 Dec 2026):** `CLAUDE.md` in this folder is the creator's brief and takes priority. Its locked look is the original standing design (navy varsity jacket with striped cuffs, black shorts, white-red sneakers, red-pink hood). The outfit in this file and in the v3-v5 model sheets (teal jacket, jeans, brown shoes) was drawn from the park, beach and bedroom scenes and has NOT been approved as the locked look. Treat the outfit sections as **under review** until the creator picks.

Use with `reference/ghost-boy-original-design.jpg` as the reference image whenever the tool allows one. The reference locks the face and proportions better than words can.

---

## 1. Master character block (paste at the start of EVERY prompt)

```
Ghost Boy: a chibi cartoon ghost character. Large smooth white egg-shaped head, about half of his body height, with one soft swooping cowlick on the upper LEFT of the forehead. No ears, no nose. Two tall black oval eyes with no pupils. A tiny thin curved smile. Soft pink blush circles on the cheeks. White mitten-like gloved hands with simple finger lines. He wears a red-orange hoodie with the hood always up and cream drawstrings, a cream varsity number "21" on the chest, an open teal-green varsity bomber jacket with snap buttons and orange cuff trim, dark navy jeans and brown casual shoes. Large over-ear brown wood-grain headphones with concentric rings. The wired cable drops from the left headphone cup and runs down into his jacket pocket (it never trails to the ground and never goes into the trouser hems). Chunky torso, short stubby limbs. Clean dark outlines, soft painterly shading, 2D animated-film look.
```

**Negative / avoid:** eyelashes, eyebrows, extra arcs above closed eyes, anything that makes him look female (he is a MALE character), nose, ears, pupils in the eyes, visible mouth teeth, cowlick on the right, wireless earbuds, cable dangling on the floor, cable running into the trouser bottoms or shoes, hood down, changing the number from 21, realistic human proportions, extra fingers, text other than "21".

---

## 2. Model sheet prompt (turnaround + expressions)

```
Character model sheet on a plain off-white background, neatly laid out with thin labels.
[MASTER CHARACTER BLOCK]
Top row: full-body turnaround, same size, front view, three-quarter view, side view and back view, standing relaxed with hands in jacket pockets.
Middle row: five head-and-shoulder expressions: default gentle smile, flat-line focused mouth, small open "o" surprised mouth, eyes closed peaceful smile, big warm smile.
Bottom row: small color palette swatches (hoodie red-orange, teal jacket, white head, brown headphones, pink blush) and three props: a small instant Polaroid-style camera, a notebook with a pencil, a slice of carrot cake with a mug of coffee.
Consistent character design on every view. Clean lines, flat white background, professional animation model sheet.
```

**Aspect ratio:** 16:9 landscape (or 3:2).

---

## 3. Reusable scene template

```
[MASTER CHARACTER BLOCK]
Scene: [WHAT HE IS DOING], in [SETTING].
Mood and lighting: [MOOD LIGHTING].
Camera: [SHOT TYPE].
Keep the character identical to the reference image.
```

### Mood lighting presets

| Mood | Lighting text |
|---|---|
| Cozy | warm amber lamp light, golden highlights, soft shadows |
| Focus | cool teal ambient light, soft screen glow |
| Lonely / reflective | blue fog, dusk, muted blue tones, pale face reflecting blue |
| Peace | sunset orange-pink and gold, long soft shadows |
| Dream | deep purple night, soft glowing highlights |
| Café (Daai Ou Dae) | dusk plum, rose, coral, gold and sand palette, Atlantic blue accents |

### Ready-to-use scene lines

1. **Night Diary:** sitting on a low stone ledge in a foggy park writing in a small notebook, headphones on, cable trailing behind.
2. **Table 21:** sitting at a small wooden café corner table with a slice of carrot cake, a coffee mug, a notebook and an instant camera, warm window light.
3. **Kiekie moment:** holding up a Polaroid-style photo that shows two sets of footprints and a heart drawn in beach sand at sunset, no people in the photo.
4. **Sunset walk:** walking along the Atlantic shore at sunset with his hands in his jacket pockets, seagulls above.
5. **Astronaut dream:** lying in bed under a blue blanket with headphones on, an astronaut-in-red-flowers poster on the wall behind him, a green digital alarm clock on the bedside table.
6. **Gallery guide:** standing quietly beside a framed hyper-realistic wildlife painting on a café wall, looking up at it with his head tilted.
7. **Mask moment:** both hands raised in front of his face forming a simple mask gesture, eyes still visible, soft smile showing through.

---

## 4. Consistency rules

1. Always start with the **master character block**.
2. Always use the **reference image** when the tool allows it.
3. Generate several at once and pick the one closest to the model sheet.
4. Fix drift by adding the specific correction (for example "cowlick on the left") instead of rewriting the prompt.
5. Keep text out of images. Add titles and labels later in a design tool.
6. Save the chosen model sheet in `reference/` and use it as the reference from then on.

## 5. Cafe-specific variants (Daai Ou Dae)

- **Kiekie sticker:** Ghost Boy holding a Polaroid frame, transparent background, flat 2-3 colour, for cups and stamps.
- **Heat-reveal cup art:** single-colour line art of his head silhouette with cowlick and hood.
- **Menu spot illustrations:** small head-and-shoulders drawings with a dish or drink, white background.
- **Table 21 sign:** simple icon of headphones and the number 21.

---

## 6. Generation log

### v1 — `reference/ghost-boy-model-sheet-v1.jpg` (6 Dec 2026)
Generated from the section 2 prompt, **text only**: the reference image could not be uploaded from this environment, so the model never saw the original design.

**What worked:** turnaround (front, 3/4, side, back), five expressions, palette swatches, props (instant camera, notebook, carrot cake and coffee), the teal jacket and "21" hoodie, wired brown headphones.

**Drift from the canonical design (fix in v2 with the reference image attached):**
- The cowlick reads as a faint, semi-transparent blob inside the hood, not a bold white swoop that sits on top of the head.
- The head sits deep inside the hood. In the original, the head is larger and the hood frames it.
- The hoodie is more orange than the original, and the cheeks are fainter.
- The jacket has striped cuffs instead of plain orange trim.
- One expression (the big laughing smile) is off-model, since the character's default is a small thin smile.
- The side view shows the 21 partly hidden.

**v2 prompt additions:** "bold opaque white cowlick that sits ON TOP of the hood and head, clearly visible", "head larger than the hood opening, hood framing the face", "plain orange cuff trim, no stripes".

### v2a and v2b — with the original design as reference (6 Dec 2026)
Both were generated with `ghost-boy-original-design.jpg` attached as the reference image. The cowlick is now bold, opaque and on the left, the head is larger than the hood opening, and the jacket cuffs are plain orange.

- **`reference/ghost-boy-model-sheet-v2a.jpg`**: a clean four-view turnaround and five head expressions in a row, with palette and props. Best for expression variety and the turnaround. Eyes have a purple gradient, and the shoes are sneakers.
- **`reference/ghost-boy-model-sheet-v2b.jpg`**: a large hero front view with labels, plus three-quarter, side, back, expressions, colours and props. Closest to the original's face and mood (large black eyes with highlights, strong cowlick). Weakness: expression heads are small and cropped, and the flat-mouth expression is missing.

**Recommended:** use **v2b** as the main reference and v2a for the turnaround and expressions.
**Still to fix:** both use sneakers and a puffier jacket than the original, and both lack the original's hood tail. Add "brown casual shoes, not sneakers" and a "flat-line mouth" expression in v3.

### Cable rule (6 Dec 2026)
The headphone cable must **end in a pocket**, jacket pocket by default or trouser pocket as the alternative. It must never run into the trouser hems, trail on the floor or dangle loose. This is now part of the master character block and the negative list above.

### v3a and v3b — cable-into-pocket fix (6 Dec 2026)
Generated with the original design as the reference and the cable rule in the prompt. Also fixed: brown leather shoes instead of sneakers, plain orange cuffs, a flat-mouth expression, and a bolder cowlick.

- **`reference/ghost-boy-model-sheet-v3a-jacket-pocket.jpg`**: the cable drops from the left headphone cup and runs into the jacket pocket in the front, three-quarter and side views. Clean and readable. **Recommended as the new main reference.**
- **`reference/ghost-boy-model-sheet-v3b-trouser-pocket.jpg`**: cable into the jeans pocket. The cable is a messy scribble at the jacket hem in the hero view and there are paint-like smudges on the jacket, so it is the weaker option.

**Known quirks in v3a:** a small curled hood tail appears (brown here, dark blue in the original; decide whether it is canon and, if so, which colour), the eyes carry small white highlights, and one hand is in the pocket while the other is tucked away, so the hands are not fully shown.
**Next (v4):** lock the hood-tail decision, then regenerate the expression row at a larger size.

### Male-reading fix for closed-eye expressions (6 Dec 2026)
In v3a, expressions 4 and 5 (eyes closed) had thin eyelash-like arcs above the eyes, which read as a girl. **Ghost Boy is a male character.**

**Rule:** closed or happy eyes are **plain, thick, blunt dark lines or simple arcs**. No eyelashes, no eyebrows, no lines above the eyes, no lip colour. The face stays a plain white egg shape. This is also added to the negative list above.

- **`reference/ghost-boy-expressions-v4a-plain-lines.jpg`**: closed eyes as plain thick lines. Cleanest and most neutral. **Recommended for expressions 4 and 5.**
- **`reference/ghost-boy-expressions-v4b-bar-and-caret.jpg`**: expression 4 as sleepy bars (a bit robotic), expression 5 as thick ^ ^ arcs with a wide smile (cute and readable, but check it doesn't read girlish to you).

**Warning:** both v4 sheets drifted on the outfit. The jacket is blue like the original design, not the teal in v3a, and the eyes have a brown gradient. Use them only as a reference for the eye and mouth shapes, not for colours. Use v3a for the body, outfit and cable.

### v5a and v5b — full sheet with the male-reading eye fix (6 Dec 2026)
Generated with three references: v3a (body, outfit, cable), v4a (expression shapes) and the original design. Teal jacket, brown leather shoes, cable into the jacket pocket, plain orange cuffs, labelled expression row.

- **`reference/ghost-boy-model-sheet-v5b-labelled-FINAL-DRAFT.jpg`**: **recommended.** It has section labels (Three-Quarter, Side, Back, Expressions, Palette, Props). Expression 4 is plain thick lines, and expression 5 is plain arcs with a warm smile.
- **`reference/ghost-boy-model-sheet-v5a.jpg`**: the same design without labels, and with a slightly different expression row.

**Known leftovers (both):**
- A couple of the middle expressions (2 to 4) still carry a very faint tick mark above the eyes that could read as a brow. If it bothers you, remove it in an editor or add "no marks above eyes at all" to the next prompt.
- The curled hood tail is in both sheets, brown. The decision on whether it is canon is still open.
- The eyes carry small white highlights, which the original does not.
- Expressions sit at the same small size, so they are a reference, not final art.
