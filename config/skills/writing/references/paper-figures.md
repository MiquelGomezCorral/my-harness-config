# Captions, tables, figures and appendices

In the examples, a DFA is the automaton built from one rule,
and FARM and ARM-FM are two methods that build RMs. FARM, RM and the like are the thesis's own
words, not words to bring into another text.

## Captions

### Say what it holds, then how to read it

Every caption in the thesis body says what the figure or table holds, and most go on to say
how to read it.

- Before: "Step 2. Each LTLf formula becomes one DFA."
- After: "Step 2. Each $\text{LTL}_f$ formula becomes one DFA. In the preparation, every state gets a label, ... Steps 2.1 and 2.3 are the two parts of FL-AT; the DFA preparation between them is what FARM adds."

### Give the key to every mark, shape and colour, in the caption

- Before: "The DFAs of the four templates of the running examples after Step~2, with MONA's first state already dropped."
- After: "... Double circles mark accepting states, S1 is the start state, ¬ is negation, and the $\top$ on a loop stands for any input ..."

### Move the argument to the text, and lose no fact

Few captions state a result (7 of 47 in the body); the argument goes in the running text. A
caveat needed to read the numbers stays in the caption. Any other number or caveat that
stands nowhere else is moved to the text, or stays in the caption when the caption is all
you write. None disappears.

- Before: "Right machines rise from 76\% with no thinking to 100\% at high and max; high reaches 100\% in 20 seconds, max in 88. ..."
- After (the text already gives those numbers): "Each point is one of the models called through a provider, ... at one thinking level. The axes give its median seconds per run, on a log scale, and its right RMs of the 138 runs, ..."
- Final (a caveat that stays): "Times can only be compared within a group, since each group runs on different machines."

## Tables

### Keep one short value in each cell

No sentence or list inside a cell, and results of different things get their own columns. A
count such as "6 of 6", or a keyed pair such as "9 / 110" for states and transitions, is one
value. A value you take out of a cell goes to a column, the text or an appendix. In one table
of the thesis the longest cell fell from 42 words to 6.

- Final (one column per shop and method, a check means learned): "2. + take the order & \faCheck & \faCheck & \faCheck & \faCheck & \faCheck & \faCheck"

### Mark yes and no with symbols

Check, cross and dash read faster than words.

- Final: "\faCheck{} marks a task learned and \faTimes{} a task trained and not learned."

### Give one result in one unit everywhere

The same result uses the same unit in every table and figure.

- Before: "... and its share of right RMs, ..."
- After: "... and its right RMs of the 138 runs, ..."

## Figures

### Keep only what adds to the point

Keep a figure or table only where it adds something; drop one that a sentence can say. In a
drawing, leave out the parts that are not its point.

- He said: "Show the templates & the LTLfs so you can show both examples have the same shape ... do not show the machine since that depends on the priority"

### Pick the simplest example that shows the point

When several would do, take the one that is easiest to read.

- He said: "change the example of the 3.6 for the Carefull key, which is much more simple and easy to read ..."

### Use real data in words a reader uses

Fill a figure with data from the work, labelled in natural words.

- He said: "... make it visually appealing, with real data that someone is going to understand and read, using expressions that are natural, not super complicated ones."

## Appendices

### Move how it was built to an appendix

The body keeps what the method does; what was done to make it work goes back.

- Before (in the method chapter, on a tool it uses): "... The fork changes two things: it drops MONA's first state when that state is redundant ..."
- After (in an appendix): "... FARM's fork changes two things in it. MONA's first state is removed only when it is redundant, ..."
- He said: "... it's not about the method, it's about the implementation behind it. ..."

### Open each appendix with what it holds

Say which chapter it backs and what it adds.

- Final: "Chapter~\ref{chap:farm} describes the method, and this appendix holds the detail behind it."
