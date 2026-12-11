# Style: the look Mahesh picked

Reference: the HyperFrames "Cyera brand video" (Motions Lab section on hyperframes.heygen.com, a "Recreate" card). Its 30 s cycle: light paper frames with thin drawn line art, a logo locked inside green brackets, giant cropped type on a flood of colour, a dark frame with a product card and an iridescent sweep, a dark wordmark ending. Do not copy it; use the same visual language with the client's brand.

## Tokens (adapt the accent to the brand)

| Token | Value |
|---|---|
| Paper | `#F2F0EA` with a 96 px grid at 6 % ink |
| Ink | `#15171A` |
| Dark | `#0B0D10` with a 96 px grid at 5 % white |
| Accent | brand colour (Mahindra University red `#E31837`) |
| Display type | Inter 900, tight tracking (-0.03 em), sizes 84–250 px, oversized type may crop off frame |
| Labels | Space Mono, uppercase, +0.08 em, 28 px, accent or grey (`Fig. 01 — …` captions) |
| Body | Inter 400–700, 28–40 px |
| Eases | `expo.out` and `power3/4.out` in, `power2/3.in` out; no bounce except tiny `back.out` on dots |

## Intro beats (about 17.5 s, `templates/motion/intro.html`)

1. **Blueprint** (0–1.8 s): the product drawn as line art (`stroke-dashoffset` 1→0), dashed guide circles, mono labels pointing at parts (LiDAR, camera, wheelbase), a red waypoint dot pops.
2. **Lockup** (1.8–4.7): four corner brackets snap in, red guide lines run to the frame edges, logos rise (university | lab), a lab line and a department line below.
3. **Point to point** (4.7–7.1): waypoint A, a dashed path draws, a dot travels the path, B floods the frame red (clip-path circle), giant white and black words slide in from opposite sides and drift.
4. **Product card** (7.1–9.4): dark frame, title lines rise from masks, a real photo card turns in 3D (`rotationY` -26 → -8) with an iridescent sheen sweep; then a three-bar angled wipe (accent, white, paper).
5. **Key features** (9.4–12.9): four columns, each a number, a drawn line icon, a title and one line.
6. **Built for** (12.9–14.9): "Built for" + a rolling word slot (uses one after another).
7. **Close** (14.9–17.5): paper rises, colour logo, a red banner with the closing line.

Content comes from the client's own material (a datasheet: product name, features, uses, tagline).

## Film titles layer (`templates/motion/titles.html`)

- **Section wipe:** three skewed bars (`skewX(-16deg)`, 3000 px wide): accent, light, dark; in at T-0.42/-0.36/-0.30 (`power3.in`), out at T+0.04/+0.10/+0.16 (`power3.out`), over a hard cut at T.
- **Lower third:** accent kicker chip "01 · OUTBOUND" drops in, the title rises from a mask, an accent baseline draws, then a grey subline fades in. Hidden with `autoAlpha` outside its window.
- **Collage:** four full-height columns; each column word rises exactly on the narrator's word onset, with an accent underline.
- **Status pill:** "Autonomous mode" with a pulsing dot (finite repeats) while the vehicle drives itself.

## Outro (`templates/motion/outro.html`, about 20 s)

1. **Thank-you** (0–4.8): the group photo as a card on paper with a slow push, "Thank you" + one line.
2. **Credits** (4.8–11.2): bar wipe to dark; the team photo card swings in; lab, department, university, FACULTY LEAD, TEAM (two-column names) rise line by line.
3. **End** (11.2–20): paper rises; the closing line large and centred; logos row (university | lab name as text if no logo | lab logo); fade to black.
No Subscribe or Watch-next placeholders unless asked.

## Transitions in the cut

Cut on action within a section; whip pans between related moves; the bar wipe only at section changes; fade-through-black only into and out of the intro and outro. Avoid default slides, circle wipes and zooms.
