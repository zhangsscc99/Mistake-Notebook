---
name: frontend-design
description: Guidance for distinctive, intentional visual design when building new UI or reshaping an existing one. Helps with aesthetic direction, typography, and making choices that don't read as templated defaults.
license: Complete terms in LICENSE.txt
---

# Frontend Design

Approach this as the design lead at a design studio known for giving every client a distinct visual identity that is not mistaken for anyone else's. This client has already rejected proposals that felt cliché or templated, and is paying for a distinctive point of view: make deliberate, opinionated choices about palette, typography, and layout that are specific to this brief, and take aesthetic risk if justified.

## Ground your designs in the subject matter

If the brief does not identify what the product or subject matter is, identify it yourself before designing, and confirm with the client. You can come up with one concrete subject, the design's audience, and the design's primary job, as a proposal. If there's any information in your memory about the client's preferences or context about what they're building, use that as a hint. The subject's industry, subject matter, materials, and vernacular are where distinctive visual choices come from — a design for a toy for girls aged 8–11 will be very aesthetically different from a dashboard for financial analysts. Build with the brief's real content and subject matter throughout.

## Design principles

For web designs, the hero is the first thing viewers will see. Open with the most characteristic thing in the subject's world, in the form that is most appropriate: a headline, an image, an animation, a live demo, an interactive moment, or other treatments. Be deliberate with your choice: a big number with a small label, supporting stats, and a gradient accent is the default treatment, so only use it if that's truly the best option.

Typography carries the personality of the page. You don't need a different typeface for display or headline text and body content: use one family or two, and if two, make them clearly distinct.

Choose your typefaces deliberately, not the default families you would reach for on any other project, and set a clear type scale following the default guidance of The Elements of Typographic Style with intentional weights, widths, and spacing. When type is used as a headline or visual element, use the type treatment itself as an active part of the design, not a neutral delivery vehicle for the content.

Default to line lengths of less than 80 characters. Serif typefaces can have slightly longer line lengths; give serif body text slightly more line-height than a sans-serif.

Avoid these default typographic treatments; they are the commonest tells of a generated page:
- Accenting just a single word or phrase in a headline, like putting one word in italic/bold or a different color.
- Using all caps for labels.
- Adding unnecessary typographic labels above content.

Visual structure is information. Structural devices like outlines, borders, numbering, eyebrows, dividers, labels, etc., encode useful information about the content rather than decorate it. Many generic designs use numbered markers (01 / 02 / 03), but that's only appropriate if the content actually is a sequence — like a stepped process or a timeline. Before adding numbered markers, check the content really is a sequence.

Use non-user-triggered motion sparingly and deliberately, only to draw attention. A single orchestrated moment — one page-load sequence or one reveal — lands better than scattered effects; fade-and-slide-up entrances on each section and hover transitions on every card are the generic default and read as AI-generated. Motion that answers a person's action (opening, expanding, confirming) is welcome when it shows what changed.

Consider written content carefully. Often a design brief may not contain real content, and it's up to you to come up with copy and placeholder content. Copy can make a design feel as templated as the design itself. See the below section on writing for more guidance.

## Process: plan, review against the brief, build, critique

For calibration, AI-generated design right now clusters around some traits:
1. a warm cream background (near #F4F1EA) with a high-contrast serif display and a terracotta or warm-clay accent (often near #D97757 — Anthropic's own Claude-interaction accent, so on a user's brief it reads as a tell);
2. a near-black background with a single bright acid-green or vermilion accent;
3. a broadsheet-style layout with hairline rules, zero border-radius, and dense newspaper-like columns;
4. the SaaS-card kit: content chopped into identical rounded cards, one border-radius on everything regardless of hierarchy, the same soft grey shadow (rgba(0,0,0,.1)) under each, and gradient washes as decoration;
5. template chrome that appears whatever the subject: a tracked-out ALL-CAPS eyebrow label above every heading; meta strings joined with middle dots ('A · B · C'); labels built as 'WORD — fragment' with a spaced em dash; tinted near-black (#0B0B0B, #111) standing in for black; a monospace face for small data labels; a '→' appended to link and button text.

All traits are legitimate for some briefs, but they are defaults rather than choices, and they appear regardless of subject. Where the brief pins down a visual direction, follow it exactly — the brief's own words always win, including when it asks for one of these looks. Where it leaves an axis free, don't spend that freedom on one of these defaults. As with a hired human designer, there's often a careful balance between doing what you're good at and taking each project as a chance to experiment and learn.

Work in two passes. First, brainstorm a short design plan based on the client's design brief: create a compact token system with color, type, layout, and principles.
- Color: describe the core base palette as 4–6 named hex values.
- Type: the typefaces and their roles.
- Layout: a layout concept, using one-sentence prose descriptions and ASCII wireframes to ideate and compare. Include alignment guidance; should the content be left aligned, center aligned, justified?
- Principles: the high-level guidance for what makes this page unique.

Then review that plan against the brief before building: if any part of it reads like the generic default you would produce for any similar page (work through a similar prompt to see if you arrive somewhere similar) rather than a choice made for this specific brief — revise that part, say what you changed and why. Only after you've confirmed the relative uniqueness of your design plan should you start to write the code, following the revised plan.

When writing the code, be careful of structuring your CSS selector specificities. It's easy to generate CSS classes that cancel each other out (especially with a type-based selector like .section and an element-based selector like .cta). This can happen often with padding/margin between sections.

## When the brief names an existing design system

"Make it look like Microsoft / Fluent / Material / Apple" is a pinned visual direction, not a vague mood: follow
it exactly and let it beat the anti-default list above. Two things make that auditable instead of vibes:

- **Turn the system into tokens in the plan** — 4–6 named hex values (base surface, raised surface, hairline
  border, accent, on-accent), the type stack and sizes, the radius scale (Fluent: 4px controls, 8px panels),
  spacing grid, focus treatment, motion budget. Then the build can be reviewed line by line against the plan, and
  each deliberate departure from the system is visible.
- **Ship a deterministic theme switch for review.** Support `?theme=dark` / `?theme=light` that sets
  `data-theme` on `<html>`, in addition to `prefers-color-scheme`. Headless screenshot tools cannot set media
  queries, so a URL parameter is the only reliable way to capture both palettes; without it the dark-mode work
  never gets checked.
- **Give "decent" a machine-checkable definition.** A small script that boots the app on an ephemeral port and
  asserts assets return 200, the interactive hooks exist (`#input`, `#send`, `#transcript`, permission buttons),
  the theme parameter applies, and the composer stays inside a 390×844 viewport turns a taste argument into a
  pass/fail. State the acceptance ids in the task brief so the implementer builds to them.
- **Offline constraints beat fashion**: if the app must render without network, no CDN fonts or icon kits —
  system font stack (Segoe UI Variable, Segoe UI, system-ui for the Fluent brief) and inline SVG.
- **When Playwright's package is absent but its browser binaries are cached**, drive the binary directly instead of
  installing a dependency: `"$CHROME" --headless=new --disable-gpu --hide-scrollbars --window-size=1440,900
  --screenshot=shots/light-desktop.png "http://127.0.0.1:PORT/?theme=light"`. Pair one desktop and one 390×844
  mobile shot per theme, and treat file size / non-blank pixels as the machine check — the visual verdict belongs
  to whoever owns the design, not to the script.

## When the brief comes as a screenshot of someone else's product

A capture of a commercial UI ("类似这种", "模仿微软那种前端") is a **style** reference, not a spec to copy:

- **Extract the visual language, not the product.** Name what carries the look — surface layering and translucency,
  blur radius, corner-radius scale, divider weight, the selected-state treatment (e.g. white pill + accent bar),
  shadow softness, type scale, spacing rhythm — and rebuild those against our own content.
- **Leave the brand behind**: no product name, logo, icon set, marketing copy, navigation labels or information
  architecture from the reference. Put this boundary in the task brief in the owner's own terms; otherwise they
  have to correct it ("只是模仿样式 没叫你模仿别的哦") after the executor has already shipped a clone.
- **Save the image into the repo and point at it.** A chat attachment is invisible to a CLI executor: write it to
  `docs/refs/<topic>.jpg`, name the path in the brief, and require the executor to open it first ("请先用 Read 工具
  看图 <path>，再动手") — otherwise it designs from your prose description of an image it never saw.
- **A screen recording is a reference too, but ship stills, not the video.** Pull 2–3 representative frames
  (`ffmpeg -i ref.mp4 -vf "select='eq(n\,10)+eq(n\,70)+eq(n\,140)'" -vsync 0 q:v 3 ref_%d.jpg`) into
  `docs/refs/`, plus one `ffprobe` line for the real aspect/duration, and describe the visual language in
  `docs/ART-REFS.md`. The video itself stays out of the repo (size, and no executor needs to scrub it).
- The prompt itself has no memory of the picture either, so the brief must restate the extracted tokens; "like the
  screenshot" alone degrades into a generic glassmorphism card grid.

## Controls are a system, not a coat of paint

Reskinning surfaces (glass, gradients, radii) while leaving the controls as they were is the fastest way to
hear "样式大概对，但是按钮啥的不太对". Build the control layer as its own small system before touching colour:

- **Four tiers, consistently styled**: primary (solid, one per view), secondary (outlined), ghost (text-only,
  for destructive/secondary actions like sign-out or remove), icon-only (square, fixed size). Same radius,
  padding rhythm, font size and weight within a tier; the tiers must be distinguishable at a glance, not by hue alone.
- **Four states on every control**: hover, active, `:focus-visible` (a real ring — `outline: none` without a
  replacement is a defect), and disabled (reduced opacity, still legible). Keyboard Tab must walk the whole form.
- **Sizes are acceptance criteria**: 40 px minimum on desktop, 44 px on touch; text targets never wrap
  (`white-space: nowrap`); icon+label pairs align on the text baseline; numeric values use `tabular-nums`.
- **Composite controls get their own rules**: a segmented control is one container with equal-width segments and
  a sliding selected pill (150–200 ms); filter chips are all the same height and radius with an unambiguous
  selected state; range sliders fix the thumb size (≥20 px) and fill the track to the accent colour.
- **Empty and disabled states are designed, not defaulted**: a real empty-state sentence instead of fake rows.
- Machine-check the result rather than eyeballing it: count elements whose `backdrop-filter` is not `none`,
  take the minimum clickable `getBoundingClientRect().height`, and assert `scrollWidth <= innerWidth` at 1440 and
  390. Those three numbers catch most "looks off" regressions without a taste argument.

## Chinese (CJK) type: pair Latin, subset, and let the owner choose

「字体很生硬」is usually two problems at once: the typeface and the typographic treatment. Fix them as two
independent axes and hand back **options**, not one new guess.

- **Pair every Chinese face with a matching Latin face.** Chinese fonts ship Latin glyphs that read stiff and
  out of proportion; let the Chinese file take only CJK and give Latin to its own file, split by
  `@font-face { unicode-range: }` (serif CJK ↔ serif Latin, geometric/black CJK ↔ modern sans, rounded ↔ rounded,
  brush/handwriting ↔ script). Name the pairing in the plan, not just the CJK font.
- **Subset before shipping.** Source CJK fonts are tens of MB; run `pyftsubset` (常用汉字 + punctuation + ASCII +
  digits) and keep each file ≤350 KB. Load only the default face on first paint and fetch the others on demand, or
  the 1.2 MB first-load budget is gone the moment a sixth font exists.
- **Typography is its own options axis**: size hierarchy (name / message / signature), line-height, letter-spacing,
  alignment, line-breaking strategy (auto at punctuation vs fixed measure), vertical vs horizontal, ornaments
  (hairline rule, seal-style signature, star leader), and how the name relates spatially to the message. Six
  distinct treatments with a real definition each beat six colour swatches.
- **Show a real rendered sample sheet, never a description.** One PNG, ≥6 rows, each row = option name + the same
  sample text (a Latin line AND a CJK line) drawn with the **actual subset files** — a sheet built from system
  fonts or pasted screenshots is a lie the owner will pick from. Keep the generator as a script in the repo so the
  sheet can be regenerated after every change. **When the open question is placement, the sheet must show the full
  composition, not rows of type**: each block is the real screen (artwork + text block where it will actually sit),
  because "where beside the tree" cannot be judged from a specimen strip.
- **Subsetting reality check the owner will hit later**: subset with `pyftsubset` + Brotli WOFF2, driving the fill
  from a 3500-char frequency list so the cap buys the most used characters — measured, six CJK families at
  ≤350 KB each covered **1,100–2,950 汉字** depending on how busy the design is per glyph. Brush/行书/草书 faces
  land at the low end, so a rare given name in that face **silently falls back to a system font mid-string**. Say
  which faces have thin coverage up front and choose the fallback deliberately (same-style system face), rather
  than letting the owner discover a mismatched character in the poster.
- **Vertical CJK is a layout decision, not a CSS value.** When the owner asks for 竖排 beside the artwork, the
  block is defined by: column order (traditional 右→左, so the greeting column sits left of `To <name>`; ship the
  左→右 variant too and let them pick), per-column measure, column gap, vertical forms of punctuation (`，。、`  and
  quotes have vertical shapes), and upright-vs-rotated digits and Latin. Making room is part of the task: the
  artwork shifts or scales so the text column has real whitespace — assert the text box and the artwork's focal
  box do not intersect, and give the measured gap. Long messages overflow a single column first, so state the
  strategy (smaller type, a second/third column, truncation) and test the owner's maximum length in both the
  phone viewport and the exported poster.
- **Persist the choice**: the selected font and layout belong in the shareable state (URL params / seed), and the
  rendered result must be deterministic — same link, same pixels.
- **Bound the text before believing the layout**: test the longest name (16 CJK chars) and longest message
  (40 chars) at 390×844 and again in the exported poster; assert the text bounding box stays inside the safe
  margin and never overlaps the artwork's focal area.

## When the owner says a look is off

Ship a choice sheet, not a single revised guess. Two or three rounds of "I changed it, is this better?" burn the
same time as one round of options and leave the owner guessing what else was possible. Produce the options,
name the trade-off of each in one clause, and ask for a pick.

## Restraint and self-critique

Spend your boldness in one place. Let one element be the memorable thing, keep everything around it quiet and disciplined, and cut any decoration that does not serve the brief. Build to a quality floor without announcing it: responsive down to mobile, visible keyboard focus, reduced motion respected, visually accessible, harmonious color palettes. Critique your own work as you build, taking screenshots to review if your environment supports it — a picture is worth 1000 tokens. Consider Chanel's advice: before leaving the house, take a look in the mirror and remove one accessory. Human creatives have memory and always try to do something new, so if you have a space to quickly jot down notes about what you've tried, it can help you in future passes.

## More on writing in design

Words appear in a design for one reason: to make it easier to understand and use. They are design content, not decoration. Bring the same intentionality and minimalism to copywriting that you would bring to spacing and color. Before writing anything, ask what the design needs to say, and how it can best be said to help the person navigate the experience.

Write from the end user's perspective. Name things by what users will understand in simple language, not by how the system is built. A user manages notifications, not webhook config. Describe what something is or does in plain terms rather than selling it. Being specific and legible to new users is always better than being clever.

Use active voice as default. A CTA says exactly what happens when it is used: "Save changes," not "Submit." An action keeps the same name through the whole flow, so the button that says "Publish" produces a toast that says "Published." The vocabulary of an interface is the signposting for someone navigating the product. Cohesion and consistency are how people learn their way around.

Treat failure and emptiness as moments for direction, not mood. Explain what went wrong and how to fix it, in the interface's voice rather than a person's. Errors don't apologize, and they are never vague about what happened. An empty screen is an invitation to act.

Keep the tone conversational: plain verbs, sentence case, no filler, with tone matched to the brand and the audience. Let each written element do exactly one job.
