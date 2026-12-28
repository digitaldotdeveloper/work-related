# WORK RELATED — HANDOVER

**This folder is the whole project.** Nothing else is needed to run it, build it
or ship it. If you are picking this up cold, read this file, then run the
verifier, then look at section 9 for what is actually outstanding.

- **Live:** https://digitaldotdeveloper.github.io/work-related/
- **Repo:** `digitaldotdeveloper/work-related`, branch `main`, Pages off `main`
- **Local:** `C:\Users\it\Desktop\old\Work Related`
- **Version:** the title screen prints it. That is how you tell whether a deploy
  actually reached the browser — see section 6.

---

## 1. WHAT IT IS

A 2D side-on office beat-'em-up in the browser. You are FIRASS. You walk a floor
of an office tower, wind people up, grab them, slap them, throw them and wreck
the place. Six floors joined by a lift and a staircase.

Vanilla ES modules on canvas. No build step, no framework, no dependencies. It
runs by serving the folder.

## 2. TESTING-PHASE SCOPE — DELIBERATE, NOT BUGS

| Rule | Where |
|---|---|
| FREE ROAM only on the title | `FREE_ROAM_ONLY` in `js/config.js` |
| All floors unlocked | `UNLOCK_ALL` in `js/config.js` |
| One outfit, no appearance or colour choice | title screen; `TINT_SPRITES` in `main.js` |
| The main character is FIRASS | `js/config.js` |

**Only the person you hit fights back** (v0.6.1, the user's call). One punch hits
one person, debris and chain reactions make no enemies, and security watches from
a distance until you hit them. Do not bring back the whole floor turning.
**Knocked-out colleagues revive** after `KO_TIME` (6s), full health and calm.

**The side missions were removed outright**, not hidden — the ladder, the run,
the in-shift tracker and the 3 o'clock deadline are gone from the code.

## 3. LAYOUT

```
index.html            boot, DOM overlays, HUD, loading screen
css/game.css          everything visual that is not canvas
js/
  main.js             game loop, draw order, the boot loaders at the bottom
  config.js           EVERY tunable number and the testing-phase flags
  player.js           movement, attacks, grab / throw / slap / choke
  office.js           Coworker + Boss classes, and buildOffice()
  art.js              sprite sets AND the pose selectors — see section 4
  engine.js fx.js input.js audio.js music.js
  chaos.js weapons.js story.js barks.js sabotage.js days.js
  character.js events.js
assets/
  player/base/                 82 frames — Firass
  cast/npc-{sami,rita,omar}/   38 frames each
  cast/boss-{calm,rage}/       15 / 14 frames
  audio/ bg/ props/ ui/ weapons/
tools/
  verify.js             RUN THIS. Pose coverage + anchors + 16 live checks
  cut-hits.py           supplied recordings -> punch and ouch clips
  cutout.py             green-screen render -> game frame + anchors.json
  cutout-world.py       the same, for props and backdrops
  normalise-render.py   fixes a render drawn at the wrong scale or canvas
  normalise-palette.py  locks skin / shirt / jeans across a set
  fix-heads.py          head anchors   (+ head-overrides.json)
  fix-hands.py          hand anchors, for anything held
.claude/agents/         the specialists — see section 8
```

## 4. THE ONE CONTRACT THAT MATTERS

`poseFor()`, `npcPoseName()`, `bossPoseName()` and `bossArtFor()` in `art.js`
map game state to a **frame filename**. A pose name that does not exist does not
throw — it silently falls back to `idle`. That is how the game once shipped with
colleagues "fighting back" by playing their run cycle.

So: **the selectors are the spec, `assets/` is the implementation, and
`tools/verify.js` compares them.**

Two things about that checker, both learned the hard way:

- It finds pose names by scraping **quoted literals** out of `art.js`. A name
  built by concatenation reads as fragments, so write whole literal names.
- It reads **comments too**. A comment that quotes those fragments to explain
  them keeps the failure alive.

## 5. RUN IT

```bash
python -m http.server 4320          # from this folder. NOT 4321 — that is
                                    # Gemini Studio and you will get its pages
node tools/verify.js                # static: coverage + anchors
node tools/verify.js --live         # + 16 in-game behaviour checks
URL=https://digitaldotdeveloper.github.io/work-related/ node tools/verify.js --live
```

Playwright is **borrowed** — this repo has no dependencies and is not getting
any:

```js
const PW = 'C:/Users/it/Desktop/Gemini Prompt Sender/dashboard/node_modules/playwright-core';
```

Test at **844x390 with `isMobile` and `hasTouch`**. That is a real landscape
phone, which is how this is played.

## 6. DEPLOYING, AND WHY A DEPLOY CAN LOOK LIKE IT DID NOTHING

Pages serves everything with `Cache-Control: max-age=600`. For ten minutes after
a push a returning player keeps the art they already had. A whole new main
character once went live and could not be seen: the PNGs on the server were
byte-identical to local and the browser simply never asked for them.

**So every asset URL carries `?v=VERSION`, and `VERSION` lives in
`js/config.js`. BUMP IT ON EVERY DEPLOY, code included, with
`python tools/bump.py X.Y.Z`** - it stamps config, `index.html` and every js
import. v0.6.1 shipped with bare imports and a returning player got the new
`main.js` running old cached `office.js` and `audio.js`. The title screen prints the version, so
"EARLY BUILD v0.6.0" is how you confirm a build actually arrived.

Always verify the DEPLOYED url before telling anyone to look. Pages lags a push
by a minute or two.

## 7. GENERATING ART — EVERY TRAP, IN ONE PLACE

All art comes from our own **Gemini Studio** at `http://127.0.0.1:4321`
(POST `/api/generate`, poll `/api/state`, token from its `tokens.json` — never
mint a new one). The prompt library lives in the Studio's `WEG` section.

Most of this project's lost time is in this list.

**The reference decides the output shape.** Every frame inherits the shape of
the image it is drawn against. The master sheet was 269x1024 portrait, so a
running stride physically could not fit and came back compressed — eight "run"
frames that were nearly identical. Rebuilt as **1024x559 landscape at the game's
datum** (figure 482px tall, feet at y=533) and wide strides appeared
immediately. Keep the master landscape.

**Two attachments leak colour.** A pose job that attaches a design sheet AND a
frame of another character takes the palette from BOTH. Measured:

```
2 attachments   shirt spread [45,34,32]   jeans [31,19,11]
1 attachment    shirt spread [ 8, 9, 8]   jeans [ 1, 2, 1]
```

Six attempts to fix that with wording — more adjectives, harder adjectives,
three reference sheets, a "redraw the same man" framing, a greyscale guide —
and the best of them only halved it. **Do not argue with the generator about
colour.** Either use one attachment, or fix it afterwards with
`normalise-palette.py`.

**Say what kind of game it is.** "Side view facing right" describes a camera,
not a game. Without a rule saying this is a strict 2D side-scroller where an
action only reads in silhouette along the horizontal, a flying kick comes back
angled out of the screen. That rule is now in every character prompt.

**Describe the mechanics of a pose, not its name.** "Uppercut" produced an arm
locked straight above the head — a celebration. A real one keeps the elbow bent
near 90 degrees and finishes at chin height. Then over-correcting on "compact"
produced a two-handed boxing GUARD, because nothing distinguished a raised fist
from a thrown one.

**Forbid the second figure explicitly**, including a second head, a ghost and an
after-image. And note: **you cannot detect a duplicate by ink area** — the
copies overlap, so the totals look normal. Check a contact sheet by eye.

**Generate each character against ITS OWN sheet.** Draw Rita from Sami's render
and the cast slowly turns into the same person. That has cost a full redo here.

**jobIds repeat across projects in the shared library.** Match on jobId AND a
timestamp at or after submission, or you will collect another project's images —
three ids once matched rows from a different day.

**`No image appeared before the timeout` is not a refusal.** The generator has a
5-minute cap and is sometimes slow. Retry.

### The pipeline, in order

```
generate -> normalise-render.py   scale + canvas onto the datum
         -> cutout.py             key, crop to the shared rect, pack, anchors
         -> normalise-palette.py  lock skin/shirt/jeans   (--self --skin for cast)
         -> fix-heads.py --write  head anchors
         -> fix-hands.py          hand anchors for anything held
         -> verify.js --live
```

`normalise-render.py` has a `POSE_HEIGHT` table. **Any pose that is not standing
height needs a row** — a crouch forced to standing height grows the whole
character. That was "he gets bigger when he stands up".

`normalise-palette.py` masks by COLOUR, not position. Both position rules tried
here failed: bounding the shirt to the top of the figure sliced the garment in
half and left a seam; bounding the jeans to the bottom breaks on inverted poses,
because in a backflip the legs are the top of the bounding box.

## 8. THE AGENTS — `.claude/agents/`

- **playtester** — drives the game in a real browser and reports what is wrong
  *with a number attached*. Measures; does not fix.
- **sprite-artist** — writes and submits character prompts.
- **sprite-cutter** — the render-to-frame pipeline above.
- **environment-artist** — props, rooms, backdrops.
- **sound-designer** — the synthesised SFX and the MP3 decks.

The rule they share: **a finding without a measurement is an opinion.**
Everything this project got badly wrong was invisible by inspection and obvious
the moment somebody measured it — a bot mashing one button earned 115,344
coins; the swing whoosh measured 42x below the hit that followed it; nine
seconds in front of two furious colleagues cost zero health.

## 9. OUTSTANDING

**Drawn and packed, but not wired to any input.** These need mechanics, not art:
`block`, `block-hit`, `parry`, `elbow-hit`, `knee-hit`, `roundhouse-1/2`,
`backflip`, `carry-small` + its walk cycle, `toss-small`, `air-throw-down`
(the jump-and-aim-down smash), and `jump-kick-rec`.

**Still to draw:**
1. A big **copier** and a small **printer**, with the printer off the floor.
2. Per-floor backdrops — every floor currently looks the same. `FLOOR_ROOMS`
   already defines and tints the rooms, but that is all.

**Known flaky:** the verifier's knockout check fails at random roughly one run
in four. It drives two real knockdowns against a live clock and sometimes runs
out of turns. Not a regression — but a check that fails at random is one people
learn to ignore, so it wants pinning down.

**No web manifest or icon**, so Add-to-Home-Screen gives a browser shortcut
rather than an app.

## 10. HOUSE RULES

- Fix things, then report what changed at the end. Do not ask permission step by
  step, and do not narrate options that will not be taken.
- Efficient craft critique. No market analysis, no monetisation advice.
- Test on the **live link**, not only localhost.
- **Measure before concluding.** Twice in this project a fix was applied to the
  wrong cause because the cause was assumed: the "white blocks" were blamed on
  particles when they were the untextured lift, and the shirt was blamed on a
  mask when sixteen source renders were simply drawn in the wrong outfit.
