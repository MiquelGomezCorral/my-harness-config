# AI phrases

## Use judgment before patterns

These are contextual editing heuristics, not universal defects or an AI-authorship test.
Some source observations concern encyclopedic writing and do not transfer to every genre.
Flag an occurrence only when it adds empty padding, obscures meaning, inflates a claim, or
conflicts with the requested voice or format. A matching word or sentence shape is not enough.

Truth, meaning, and coverage come first. Explicit task and publication requirements, the
audience, and the writer's established voice take precedence over generic style defaults.
When writing as Miquel, use his profile's contextual preferences; when editing someone else,
preserve that author's voice. Do not apply Miquel's persona to every author or assistant reply.

## Constraints

Non-negotiable at every stage. An output that breaks one of these fails, whatever else it
improves.

- Preserve meaning, supported factual claims, and intent. Flag suspected factual errors
  instead of silently preserving them as verified or changing the claim without explanation.
- Preserve coverage: do not drop list items, options, or qualifiers (for example, removing
  one option from a list) unless they are truly redundant.
- Do not invent facts, dates, quotes, citations, the author's opinions, or personal experiences.
  Use the supplied material and, when research is part of the task, verified sources. During an edit, do not
  add new factual claims unless the requested scope includes that work.
- Do not imply a source ("according to…") unless you can name the actual source from the
  input or verified research. Preserve attribution, links, uncertainty, and evidence limits.
- Keep genre and audience intact (for example, neutral encyclopedic tone versus personal
  essay). Use `voice-soul` only when that voice fits.
- Do not rewrite quoted material unless the user asked to rewrite the quote itself.
  Preserve code, identifiers, literal strings, and citation formatting unless changing them
  is part of the request.
- Do not introduce new AI patterns. The output must pass the same contextual checks it applies.
  Common traps: "Here's the thing:", "It's not about X, it's about Y", and formulaic hooks
  that try to sound casual.

## Words to cut

Three groups of contextual signals. The governing test is the same for all of them: cut
the word when it adds nothing, keep it when it carries emphasis, uncertainty, contrast, or the
writer's rhythm. Precise terminology, literal usage, names, and quotations are not filler.

**Often-inflated vocabulary, prefer a plain alternative when it preserves meaning:**
delve, foster, leverage, utilize, facilitate, empower, streamline, robust, cutting-edge,
paradigm shift, game changer, this is huge, this changes everything, tapestry, realm, beacon,
multifaceted, meticulous, intricate, paramount, transformative, elevate, embark, supercharge,
harness, ever-evolving.

For example, keep "test harness" as a technical term and "robust" when the described
evidence supports robustness. Do not replace a precise term merely because it is on this list.

**Often-empty adverbs, cut when they add nothing:** just, literally, honestly, simply,
actually, truly, fundamentally, importantly, crucially, inherently, inevitably. Keep them
when they carry emphasis, uncertainty, contrast, or the writer's natural spoken rhythm.

**Often-empty phrases, cut when they delay the point:** it's worth noting, it's important to
note, at the end of the day, when it comes to, at its core, in today's world, in the age of,
in the world of, the reality is, the truth is, in terms of, with regard to, in order to,
going forward, in this article, let's dive in. Keep an occasional phrase when it is part of
the writer's recognizable voice and the sentence still earns its place.

## Patterns to cut

One owner per pattern. Each entry carries its upstream rule id where one exists and its
individual rule-reference impact: HIGH, MEDIUM, or LOW. Impact applies only to an occurrence
that fails the contextual test above; a justified use is not a violation.

### Content

- **`content-significance` (HIGH): importance puffery.** "Stands as a testament," "marks a pivotal
  moment," "plays a vital role," "solidifies its position," "underscores its significance."
  State the fact and let the reader judge whether it matters. "The launch marks a pivotal
  moment for the company" becomes "The company launched the product"; add why it matters
  only when the input or verified evidence supports that claim.
- **`content-notability` (MEDIUM): media name-dropping.** Cut outlet lists used only to imply
  prestige. Keep named sources, links, and publication context when they substantiate a claim;
  say what the source actually reported.
- **`content-ing-endings` (HIGH): superficial analysis.** Cut trailing `-ing` clauses that pretend
  to explain meaning: "highlighting," "underscoring," "reflecting," "showcasing." "The launch
  adds file search, highlighting the team's commitment to better workflows" becomes "The
  launch adds file search." Add a concrete user benefit only when it is supported.
- **`content-promotional` (HIGH): travel-brochure adjectives.** Cut "nestled," "vibrant,"
  "breathtaking," and their relatives when they are decorating rather than describing.
- **`content-vague-attribution` (HIGH): weasel attribution.** "Experts agree," "industry reports
  suggest," "many argue," "widely regarded as," "studies show." Name the actual source or
  flag the unsupported attribution. Never invent a source, delete a material claim silently,
  or convert an attributed view into an established fact.
- **`content-challenges` (MEDIUM): formulaic difficulty sections.** Remove the stock "Despite
  challenges…" paragraph that lists obstacles before declaring they were overcome. Report the
  actual obstacle. Preserve substantive obstacles, limitations, and unresolved problems.

### Language

- **`language-ai-vocabulary` (HIGH): inflated word stock.** Replace the often-inflated
  vocabulary above when a plain word preserves the meaning. Keep precise or characteristic usage.
- **`language-dual-adjectives` (MEDIUM): adjective padding.** Remove "innovative and
  comprehensive" style pairs when they add no information. Keep independent properties such
  as "read-only and encrypted"; do not choose one merely to reduce the adjective count.
- **`language-copula` (HIGH): fake-strong verbs.** Prefer "is" and "has" when they are clearer.
  "The app serves as a sponsor-management tool" becomes "The app is a sponsor-management
  tool." Do not invent capabilities to replace a vague description. "Stands as" and "serves as" are
  the usual offenders.
- **`language-contractions` (LOW): unnecessary stiffness.** Prefer contractions when the
  genre allows. "It is," "does not," and "cannot" read stiff in a message or a post; formal
  academic prose may keep the expanded form.
- **`language-negative-parallelism` (HIGH): empty binary contrasts and negative listing.** "This is not
  X. It's Y." / "The question isn't X, it's Y." / "It's not just X but Y." / "Not an X. Not a
  Y. A Z." State the claim directly when the contrast adds no information. Keep meaningful
  exclusions and distinctions: "The failure is in image decoding, not PDF parsing" identifies
  both the failing component and the component ruled out. Do not turn an exclusion into a
  comparative claim such as "Y matters more than X."
- **`language-rule-of-three` (MEDIUM): forced triples.** Do not push ideas into groups of three to
  sound complete. Use the number of items the content actually has.
- **`language-synonym-cycling` (MEDIUM): rotating the clear word.** If the clear word is right,
  repeat it. "The agent reviews the draft. The assistant scores the piece. The tool suggests
  fixes" becomes "The agent reviews the draft, scores it, and suggests fixes" only if all
  three subjects refer to the same agent. Preserve distinct actors and technical terms.
- **`language-false-ranges` (LOW): fake "from X to Y."** Cut the construction when X and Y are not
  part of a meaningful scale, progression, or scope.

### Style

- **`style-em-dash` (MEDIUM): em dash as a rhythm crutch.** Prefer commas, periods, or
  parentheses when they read naturally. Keep an occasional dash when it clarifies the sentence
  or preserves the writer's cadence. Remove repetitive or decorative dashes; do not impose a quota.
- **`style-boldface` (LOW): mechanical bold emphasis.** Reduce bold sprinkled mid-sentence for
  emphasis. Keep bold for skimmable headers and labels the reader genuinely scans.
- **`style-inline-headers` (MEDIUM): mechanical "Header: list" lines.** Keep the pattern when it
  improves skimming, and remove it when a plain sentence reads better. A short section can
  need a heading for navigation, and a short list can help readers compare or scan items.
  Format follows the content, it does not decorate it.
- **`style-title-case` (LOW): unnecessary title case in headings.** Default to sentence case;
  preserve names and follow the publication's house style.
- **`style-emojis` (MEDIUM): decorative emojis.** Remove decoration that does not fit the
  audience or voice. Keep functional symbols with accessible text labels and natural private
  message usage. Follow Miquel's explicit social-media prohibition when writing as him.
- **`style-curly-quotes` (LOW): inconsistent quote formatting.** Follow the publication's
  typography; use straight quotes in code and literal strings. Curly quotes in typeset prose
  are not a defect or evidence of AI authorship.
- **`style-rhythm` (MEDIUM): robotic cadence.** Adjust repetitive sentence and paragraph
  shapes when they make the prose monotonous. Do not manufacture variation in clear lists,
  parallel instructions, or the writer's natural rhythm.

### Communication

- **`comm-artifacts` (HIGH): assistant leftovers.** Remove "I hope this helps!", "Let me know if
  you need anything else", and other scaffolding that belongs to a chat reply rather than the
  document. Preserve a genuine invitation, request, or offer that belongs in the intended message.
- **`comm-cutoff` (HIGH): irrelevant version disclaimers.** Remove assistant boilerplate
  such as "as of my last update" from a document. Keep material dates, source limitations,
  verification gaps, and uncertainty; never make an unverified claim sound current or certain.
- **`comm-sycophantic` (HIGH): empty flattery.** Cut automatic praise and agreement that add
  nothing. Keep sincere, relevant thanks or praise in correspondence.

### Filler

- **`filler-openings` (MEDIUM): throat-clearing and faux-insight setups.** Cut "Here's the thing,"
  "Here's what I mean," "Let me be clear," "I'll be honest," "The uncomfortable truth is,"
  "In today's fast-paced world," "This is the part most people skip," "What most people get
  wrong," "Here's what nobody tells you," "The part everyone misses." These flatter the
  writer as the lone expert before making the point. "The part everyone misses: distribution
  is the real moat" becomes "Distribution is the moat." Keep a personal opening when it
  contributes context or the writer's characteristic tone.
- **`filler-phrases` (MEDIUM): padded connectives.** Shorten the often-empty phrase list
  when the phrase delays the point; keep wording that conveys a relationship or natural cadence.
- **`filler-hedging` (MEDIUM): redundant uncertainty.** Reduce "could potentially possibly"
  without strengthening the claim. Preserve distinct limits such as "may help some users"
  and qualifiers about confidence, scope, conditions, or evidence.
- **`filler-transitions` (MEDIUM): needless signposting.** Reduce "moreover," "furthermore,"
  and "additionally" when the relationship is already clear. Keep connectors that help readers
  follow a comparison, inference, or shift in thought.
- **`filler-conclusions` (MEDIUM): empty or unnecessary endings.** Cut a recap when it merely
  repeats a short message. Keep a useful conclusion or recap in a long explanation, paper,
  or presentation. Replace vague optimism with a supported outcome or next action.

### Voice

- **`voice-soul` (HIGH): lost authorial voice.** Preserve the writer's supplied opinions,
  humor, uncertainty, and cadence when they fit the genre. Do not inject experiences, feelings,
  or opinions to make neutral writing seem personal. Reference prose can remain neutral.

### Patterns with no upstream id

These come from the editing source and have no upstream rule id. Their local impact is
noted beside each pattern. Apply the same contextual test.

- **Colon reveals (Style, MEDIUM).** A noun phrase, a colon, then a lowercase dramatic
  reveal: "The detail that makes it work: a separate agent grades it." "The best part: it
  learns." Rewrite as a plain sentence ("A separate agent does the grading, which is what
  makes it work"). Use colons for lists, labels, and quotes, not fake drama, and prefer
  sentence case after a colon unless grammar, a proper noun, a title, or code requires
  otherwise. Keep a natural colon that introduces an explanation without manufactured drama.
- **Interpretive metadiscourse (Content, HIGH).** Cut lines that step outside the subject to
  tell the reader what to notice, how much weight to give it, or how to interpret the prose:
  "That last part matters more than it sounds," "The key point is," "As you can see," "This
  distinction matters," and redundant "In other words." If the point is clear, delete the
  aside. Otherwise keep a useful explanation or replace empty commentary with supported
  reasoning. Explanatory glosses such as "in other words" can help readers learn.
- **Dramatic fragmentation (Style, MEDIUM).** "X. And Y. And Z." or "That's it. That's the
  whole thing." Combine fragments when the cadence is artificial or unclear; preserve a
  characteristic fragment or deliberate emphasis that works for the reader.
- **Rhetorical setups (Filler, MEDIUM).** "What if I told you…", "Think about it:", "Plot
  twist:", and self-answered "Question? Answer." pairs. Drop empty dramatic setups. Keep
  genuine questions, FAQs, and teaching questions when they serve the requested format.
- **Fake-profound kickers (Content, HIGH).** Cut the final "deep" line when it turns the
  point into an unearned metaphor, aphorism, or mic-drop sentence. Do not replace an empty
  flourish with another. Preserve a distinctive ending that earns its place. Otherwise end
  on a concrete sentence already in the draft. If the ending needs more closure, add a plain
  takeaway or next action supported by the piece.

## Self-check

Use the relevant checks at every stage. Apply the same exceptions as the rules above;
this checklist does not turn contextual guidance into bans.

- Does the output serve the requested stage, reader, and purpose without an unnecessary
  request for a draft, clarification, or approval?
- Are factual claims supported and hypothetical illustrations clearly labelled, with no
  invented data, author's opinions, experiences, sources, capabilities, actors, or certainty?
  Are suspected factual errors flagged clearly?
- For an edit, did meaning and coverage survive, including distinct actors, properties,
  exclusions, qualifications, evidence limits, attribution, quotations, and literal strings?
- Are changes proportional to the actual problem, with the writer's distinctive vocabulary,
  cadence, edge, humor, uncertainty, fragments, and useful structure preserved?
- Is agency clear where it matters, without forcing technical subjects or useful passive
  constructions into an invented human action?
- Did you remove empty padding and inflated claims while retaining precise terms, meaningful
  contrasts, useful connectors, explanatory glosses, and genuinely needed recaps?
- Does formatting help the reader and respect house style and the writer's explicit
  boundaries? Are punctuation and rhythm natural without arbitrary quotas or forced variation?
- Does the text sound natural for this writer and reader when read aloud, without forced
  personality, copied signature phrases, or generic flourishes?
- For detection, does each finding quote a contextual problem and suggest a short fix,
  without rewriting, guessing authorship, or adding an unsolicited score?
