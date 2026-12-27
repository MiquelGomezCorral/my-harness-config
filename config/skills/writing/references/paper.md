# Paper, thesis and formal report

Rules for the text. The model is Miquel's finished thesis. Captions, tables, figures and
appendices are in `paper-figures.md`; LaTeX mechanics are in `latex.md`.

The examples are LaTeX source, so commands such as `\textbf{...}` show as written. In them,
FARM is the method the thesis presents, and an RM (Reward Machine) is a small state machine
that pays an agent reward. FARM, RM and the like are the thesis's own words, not words to
bring into another text.

## Order and openings

### Keep the order of a thesis

Introduction, state of the art ending in what is proposed, method, limits, evaluation,
results, conclusions, future work.

- Final: "On that basis, it presents the new method, FARM, together with its limits ... and then tests it and shows the results ... From those results, it draws the conclusions and names the work left open ..."

### Open each chapter and section, briefly

A chapter opens with a short paragraph, a section with a sentence or two, two or three lines
at least, shorter than what follows (medians in the thesis: 54.5 and 45 words). The opening
says what the part shows, before any result.

- Before: "The thinking-level study runs FARM's generator on 46 cases picked around past mistakes, three times at each level, on the frozen code, with one model pair and one provider. Right machines rise with the thinking level ... 105 of 138 runs at none ..."
- After: "This section shows the influence of the selected LLM and its thinking level on the generation of RMs. It shows how many right RMs FARM generates from the 46 texts, and how long a run takes, ..."

### Follow the order of the section's figure

When a section has a diagram or a pipeline, present its parts in the diagram's order. Where
a part needs an idea that comes later, describe it in other words.

- He said: "If the section has a schema / drawing / pipeline etc, then I think that the seccions should be adjust and presented on the same order, and then make sure to not use ideas, concepts or anything that has not been presented yet unless strictly necessary. ..."

### Explain each term where it first appears

Where a term first appears, say what it is in plain words, and spell out an acronym or a
name. If the reader does not need the name yet, use only the plain words. When you rewrite
a draft, check the terms it already uses the same way: each one is explained where it first
appears or replaced by plain words.

- Before: "... reviews Reward Machines, ARM-FM, temporal logic and hard and soft constraints in planning, and ends with a critique of the methods that generate Reward Machines from language."
- After: "... the thesis starts with the concepts it builds on, where current methods stand, what they leave open and the approach it proposes ..."
- Final: "... \textbf{Reward Machines} (RMs) ... They are finite-state machines that pay reward as the steps of a task are completed, ..."

### State the aims, not your solution

Where the aims are set out, say what is wanted and what earlier work does wrong. How your
method does it has its own chapter.

- He said: "... a proposal is not a description of the of the thing you are doing with exact names and components but rather what you want to achieve based on what you have. ..."

### Put each point in the section where it belongs

A rule about how the runs are counted goes with the evaluation, not with the conclusions.
How the thing was built goes to an appendix; the body keeps what the method does.

- Before (in the conclusions): "A case whose RM was not built counts as not learned for that arm ..."
- After (in the evaluation chapter): "A task whose RM was not built counts as not learned."

## Paragraphs and sentences

### Give each paragraph one idea

Split a paragraph that holds an aim and its limit, or a rule and its numbers. No body
paragraph of the thesis passes 150 words, and the median is 49.

- Before: "... The third aim is that tasks of one kind share a schema, the form of the task with its objects left open, and that one schema gives one kind of machine. ... This is an aim, not a guarantee: ..."
- After: "... the third aim tries to attack it by making tasks of the same kind receive the same kind of RM, so that the result is predictable."
- And (next paragraph): "The one thing that can still vary is how the language model reads the task, so this is an aim and not a guarantee."

### Link the sentences and leave no stray fact

A paragraph is not a row of facts: the reader can tell how each sentence, and each paragraph
opening, follows from what came before. Often the wording already does it, because the
sentence carries on with the same subject or points back ("this", "that text", "either").
Leave such text as it is. Where the link is missing, use one of the three moves below, and
no more than the ideas need: a connector with no relation behind it is filler.

- **Count, then mark each one.** After "two costs" or "two things", mark where each one
  starts: "First, ... Second, ..." or "The first is ... The second is ...".
- **Start from what the reader just read.** "At this point, ...", "With this information,
  ...", "Both costs ...", "This condition ...".
- **Say the relation.** Reason ("since", "because"), result ("so", "thus", "therefore"),
  contrast ("but", "yet", "instead"), purpose ("To reduce ..., ...") or example ("For
  instance, ...").

Tie in or reshape a loose fact; cut it only when the point does not need it.

- He said: "note that it is properly wired up, like not just facts stated one after the other"
- He said, of two paragraphs that pointed back and used no connector: "the 2nd and 3rd paragraph are well connected even though they don't have connections between points"
- Final (linked with no connector): "A language model, referred to as the \textbf{Generator}, converts the natural-language task into a structured intermediate representation ... The \textbf{Generator} receives the task description together with additional context, ..."
- Before: "... so the reward decides what the agent learns ... Writing that reward is hard. ..."
- After: "... so the reward decides what the agent learns ..., but writing such reward is hard. Also, ..."
- Final (count, then mark): "Using RMs has two costs. The first is their design. Someone has to build the RM, ... The second is the labelling function, which is assumed to exist and to be correct. ... Both costs motivate generating RMs automatically."
- Final (start from what was just read): "At this point, the intersection automaton is not yet a Reward Machine (RM). Thus, FARM applies a refinement step that adds final states, ..."
- Final (reason first): "Since the first step of this pipeline relies on an LLM, a second one, the Critic, checks that its output (the clauses) matches what the task says. If it does not, the Critic rejects it with comments and the Generator tries again."

### Turn parallel points into a list

Problems, aims, results or cases that sit side by side become bullets or numbers, each
opening with a bold name. Reasons and argument stay in prose.

- Before: "... leave three needs open: a reward that says everything a person means, machines that need no expert to check them, and the same kind of machine for the same kind of task."
- After (then one bullet per problem): "Three problems in how it writes the RM are still present. This thesis takes each problem as an aim."
- And (one of the bullets): "\textbf{Human verification.} A person has to check each RM. ..."

### Cut what the point does not need

Name a known operation, cite it and show the final example, instead of walking through it.
Keep what its result means for the next step.

- He said: "... is just talking about a 'known' operation that we can referc and just show the final example right after it. can we prune it a lot?"

### Say how a mechanism works

Start with why the step exists. Do not only say what a tool does: say what goes in, what each
part does with it and what comes out.

- Before: "... a tool based on second-order logic that translates $\text{LTL}_f$ formulas into deterministic finite automata (DFAs)."
- After: "... that builds deterministic finite automata (DFAs): FL-AT rewrites each $\text{LTL}_f$ formula into MONA's input format, and MONA translates it into a DFA."

## Words

### Use one word for each thing

Pick the term and keep it, in the text, the titles and the tables. When you edit part of a
text, keep the word the rest of it uses. Do not use one word for two meanings.

- Before: "... measures the closest case, whether the rewordings of one task get the same machine ..."
- After: "... measures the closest case, whether the variations of one task get the same RM."

### Use plain, common words

Where an everyday word says it, do not use a rarer or literary one.

- Before: "... a task's variations seldom change FARM's, and change ARM-FM's more often ..."
- After: "Which variation is read \textbf{barely changes} FARM's RM."

### Give things names a reader recognises

A running example, a step or a case gets a short name, not only a number or an ID.

- He said: "... A robot would start with IDs and numbers instead of names and tags that are easily recognizable. ..."

### Say who acts, on what and why

Do not leave the reader to guess what "this", "it" or a bare noun refers to. A paragraph
about a table or an experiment names it.

- Before: "Exposing the structure enables dedicated learning methods."
- After: "Exposing the structure of the reward function through the states and transitions of the RM enables dedicated learning methods, which exploit them at each learning step."

### Say "we" for your choices

"I" stays in the acknowledgements.

- Before: "... FARM's prompt offers all eight, adding Absence, Precedence and NotCoExistence. ..."
- After: "We use a list of eight predefined templates taken from the Declare language. ..."

### State the method as it is, with no history

Describe it in the present; the conclusions may look back on the runs. No "the final
pipeline", "the final version" or "we changed". The reader never saw the earlier one.

- He said: "no mention about this change must be done on the paper, the paper assumes that is the true and, as no reference to 'the final pipeline' or the 'final version' is done, no mention to this is done."

## Numbers and claims

### Give each number its group, condition and total

Say "x of the y" and under what condition. A percentage takes at most one decimal, and keeps
it where rounding would change the claim (99.6\% is not 100\%); counts stay whole. Other values
keep the decimals they need, such as 0.03.

- Before: "Each task of the benchmark gives one, from its text, and 52 of the tasks have 155 more variations between them, each giving one more RM."
- After: "Each of the 111 tasks gives one, from its text, and 52 of them have 155 more variations between them, each giving one more RM."

### Say what a result means and what it costs

A bare fact leaves the reader to weigh it. Say what it gains and what it gives up.

- Before (run times at three thinking levels of a model): "The median run takes 4 seconds at none, 20 at high and 88 at max."
- After: "... \texttt{high}, where all 138 are right in a median of 20 seconds per run, so \texttt{max}, ... adds no right RM and only raises the time, to 88 seconds."

### Say no more than the evidence shows

Claim only what was run. Call a small gap "a few more", not a win, say when the intervals
overlap, and keep in the sentence the counts that carry its point.

- Final (on the chosen pair of models against others): "... the default pair at \texttt{high} is the setting that gets all 138 right in the least time, although the confidence intervals of Haiku 5.5, ... overlap the pair's, so this lead is not certain."

### In the conclusions, gather and add nothing new

Summarise the main things with few numbers, then list the open issues briefly.

- Before: "... Agents trained on its machines learn 43 of the 60 training cases (72\%, 95\% Wilson interval 59\% to 81\%), against 29 ..."
- After: "FARM generated 265 of the 266 requested RMs, none of which required manual editing. Moreover, agents learned most of the tasks for which they were trained using these RMs."

## Pointing back and forward

### Point back by distance and by how often it is used

- A term used again and again is explained once, then just used.
  - He said: "If you already explained what a rule, what a goal is, for example, just mention it again."
- Something described nearby gets no pointer.
  - He said: "There is no need to either explain it again nor to point at it because it's close."
- Something seen once and far back gets a pointer or a one-sentence reminder.
  - He said: "But if a concept has only been mentioned once, super far back, either you mention it with a reference or make a very brief explanation, like one sentence explanation, few words."
  - Final: "FARM's RMs pay as Section~\ref{sec:reward-assignment} sets out."

### Point forward only to say where a thing is treated

Drop a chapter pointer that the sentence does not need. The sentence must be clear without it.
A limit points to the future work that takes it up, in a few words.

- Before: "... fixed tools build the Reward Machine from those clauses alone (Chapter~\ref{chap:farm})."
- After: "... fixed tools then build the RM from that formalisation alone."
- Final: "The three subsections below present one aim each, and Chapter~\ref{chap:farm} presents the method built for them."

## Marks and finish

### Give each part the heading level that fits it

Section, subsection or run-in heading: change one that reads wrong for what it holds. A part
of a step sits one level under it.

- Before: "\subsection{Running examples: from formulas to DFAs}"
- After: "\subsubsection{Running examples: from formulas to DFAs}"

### Bold what a skimmer should catch

A term where it is defined, the finding in a sentence, the name that opens a bullet: a few
at most in a paragraph, and none in most paragraphs.

- Before: "Two kinds of state end it: the well, entered when the task can no longer be completed, and the final states, reached when it is done."
- After: "Two kinds of states are needed to do so: the \textbf{rejection well}, entered when the task \textbf{can no longer be completed}, and the \textbf{final states}, reached when the full task is \textbf{done}."

### Set off an added idea with long dashes

Use `---` rather than parentheses for an aside the sentence should carry, a few times in a
whole document. Use fewer colons.

- Before: "It compares three methods (\texttt{FARM}, \texttt{ARM-FM}, and \texttt{no RM}) on the 60 tasks ..."
- After: "It compares three methods---\texttt{FARM}, \texttt{ARM-FM}, and \texttt{no RM}---on the 60 tasks ..."

### Leave no unfinished text

No "this section will", placeholder or to-do box, sample caption or note to an agent survives
in the text. Write a run as done only if it was done; if not, cut the promise and tell him
what is missing.

- Before: "This section will compare FARM, the rebuilt ARM-FM and training with no Reward Machine ..."
- After: "To check that the rebuilt ARM-FM learns as its paper reports, we first train the three methods on tasks of that paper."

### Check another agent's suggestion before you use it

Follow it only where it makes sense; do not paste it in.

- He said: "... those were not written by me, the human. Yet I want to say that: follow them if them make sense (be critic) ..."
