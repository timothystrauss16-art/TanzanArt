# Ghost Boy: New Character Design Brief

For use in Claude Code. Put this file at the project root as `CLAUDE.md` (or reference it from yours).

> Saved from the creator's Google Drive file `ghost-boy-character-design-brief.md` (uploaded 10 Dec 2026). Kept verbatim apart from markdown clean-up.

## How to work with me (the creator)

- I want options before changes. For every character, show 2 to 3 distinct options and wait for my pick before refining or changing anything I already approved.
- Only finished, approved work goes into my portfolio. Do not add unfinished designs anywhere public.
- Be honest about quality. A previous attempt at drawing Ghost Boy in plain code looked flat next to my painted art (I rated it 1/10). Aim to match the painted look, and say plainly where code falls short.

## The project

**Ghost Boy** is my original character and a planned series for social media (Instagram, Facebook, X, TikTok). Vertical 9:16, short episodes of about 20 to 30 seconds, light motion, loopable. Not a TV show.

### Ghost Boy's locked look (reference image: the standing full-body design)
- Round white face with a soft curl on top, big black oval eyes with a small lilac glint, pink cheeks, a small humble smile (never a smirk)
- Red-pink hood, navy varsity jacket with white and red striped cuffs, red #21 hoodie with white numbers, black shorts, white and red sneakers
- Soft painted shading, thin dark outlines, gentle gradients, light film grain
- Palette: hood red-pink, navy, warm white, lilac accents. Moods used so far: misty blue, sunset orange, purple bedroom.
- Inspirations: Justice League Unlimited cartoon look, DC New 52 mixed with Fairly OddParents, Paulo Dybala for the football side

### Character core
He helps people without being seen, and does it with a smile. Only the audience can see him. If someone notices him, he can give them one final wish, then can never interact with them again.

## The origin story (what the new characters live in)

Similar to Andrew Garfield's Spider-Man: ordinary teens, a first love, and a tragedy.

- **Act 1:** Jay-Tee and Rachel are close friends, both in love, never confessing. Just before their first kiss, Jay-Tee's family moves to another town.
- **Act 2:** They stay in touch over Skype, save money together for a first date, and finally meet in person at a famous Namibian tourism spot (Gondwana). Tone references the movie *Everything, Everything*.
- **Act 3:** On the way home, at a service station, Rachel is hit by a drunk driver and dies. Jay-Tee holds her. Death appears. Jay-Tee asks for one more minute and asks if there is an after. He ends his own life, and Death curses him to walk the earth as a ghost who gives love no one can return.
- **Bonus act:** The curse breaks only if someone loves him.

**Platform-safety rule:** The crash and Jay-Tee's death must never be shown. Use sound, light and cuts (headlights, white-out, silence, a closing hand, black screen). Design nothing that depends on showing either event. Nothing graphic or instructional.

## Characters to design

### 1. Jay-Tee, living teen (before the curse)
The human version of Ghost Boy. The white ghost face is what the curse does to him, so the living version should read as the same person with a normal face.
- Keep: the curl, hoodie with #21, navy varsity jacket, sneakers, the humble soft smile
- Change: normal skin tone (Namibian teen), normal-proportion eyes that still carry the big dark glint, natural hair under or beside the hood
- Needs: front, 3/4 and side views, plus expressions: shy, laughing, nervous, in love, devastated (restrained), determined
- Also needs a "transformation" pair: the living face next to the ghost face, so the change can be animated

### 2. Rachel
His first love, a friend before anything else.
- Same art style and proportions as Jay-Tee
- Warm, bright, expressive. She should look like someone worth moving a country for. Give her one signature item (jacket, hair detail or colour) that can show up as a motif later, for example in the ghost episodes
- Needs: front, 3/4 and side views, plus expressions: teasing, shy, laughing, tired and happy at the end of the date
- Keep the design clean enough to read at phone size

### 3. Death
Appears at the end of Act 3. Not horror.
- **Assumed default (change if I say so):** tall, faceless silhouette in a long hooded coat, with a soft glow and no face detail. This is the safest for platforms and fits the series tone. The hood echoes Ghost Boy's hood, so the two are visually linked.
- Alternatives to show me as options: (a) a dark mirror of Ghost Boy, same round face and hood language but black with no smile; (b) a gentle, ordinary tired figure in a long coat, kind rather than frightening
- Needs: full-body, a close-up of the hood or head area, and how he looks standing in the light of a service station at night

## Deliverables

1. For each character, 2 to 3 design options (a single clean sheet per option), then one approved final sheet per character
2. Final sheet per character: front, 3/4 and side views, 4 to 6 expressions, palette swatches, and a small size test at phone width
3. A group lineup of all four (Ghost Boy, Jay-Tee, Rachel, Death) at the same scale so proportions can be checked
4. Layered files so parts can be animated later: separate head, eyes, mouth, hair, hood, torso, arms, legs and shoes

## Technical guidance

- Output SVG for the character sheets so parts stay editable and animatable. Put the lineup in an HTML page so I can view it in a browser.
- To get close to the painted look in code: soft gradients, a thin dark outline, subtle shading shapes, light grain via an SVG noise filter, and consistent shading direction. Say where this will not be enough.
- If I have an image generator set up, I may use it for painted-style stills. If so, use the standing full-body Ghost Boy image as the style reference and keep the generator output only as a reference or final art I approve. Do not let it quietly change the locked Ghost Boy design.

## Reference images to place in `refs/`

Put these from my shared images into a `refs/` folder before starting:
1. The standing full-body Ghost Boy (the locked design)
2. The misty park sitting image with the notebook
3. The beach walk image
4. The bedroom headphones image
5. The Echo 21 comic page (for panel and colour mood)

## Folder suggestion

```
refs/ reference images
characters/ one SVG per character per option
sheets/ final approved character sheets
lineup.html all four side by side
```
