# Banks — what fills each slot of a work message

One bank for each slot of a message. A draft for a work surface (a PR comment, a review reply, a
Slack or Teams message, an issue or ticket comment to a teammate) fills each slot from its bank. The
banks hold only what Liam's writing attests: `../SKILL.md`, the three sample files in this directory,
and `corrections.md`. `liam-session-messages.md` and the harvests admitted from it are a source too,
but an entry that only session messages attest enters at `rare`. Its level rises only when a later
harvest or one of the other sources shows it again. Session messages are written to an agent, and
they are more direct than what Liam writes to a person. So a check-in or closer that asks whether
the reader agreed or followed does not enter a bank on session evidence alone: it needs text written
to a person that shows it. An entry the attested text does not show is not added here.

**Levels.** Each entry has a level, `often`, `sometimes` or `rare`. A level says how often the entry
fills its slot across many messages, not inside one message. Pick `often` entries most, `sometimes`
entries now and then, `rare` entries seldom. **No entry appears twice in one message.**

**The "nothing" entry** means the slot stays empty: no marker at all. It is an entry like the
others, and it is picked as often as its level says. Without it every slot gets a marker, and a
message with a marker in every slot is a tell.

**Surface notes** restrict an entry to some surfaces, such as "Slack only" or "not in a PR comment".
An entry with no note is good on every work surface. The hard rules in `../SKILL.md` win over every
entry: rule 7 still limits a PR comment, and rule 18 still removes slang on a spec page.

## Openers

How the first words of the message start.

- **nothing** — go straight into the point — `often`. *"this return is lacking an `isLoading` property"*, *"is this change on purpose right?"*, *"can these ... just use one ..."*
- **bare `@mention`** — `@channel`, `@Mark`, or the PR author — `often`. *"@channel there are 2 PRs..."*, *"@Mark just pushed the fix..."*. Bare means no greeting word in front of it (rule 7).
- **`hey @channel :wave:` / `Hi Team :wave:`** — `sometimes` · Slack only. Never on a PR comment (rule 7).
- **`team,`** — the audience word, then straight in — `sometimes` · Slack or Teams only. *"team, had a question about..."*
- **`hello guys,`** — `rare` · Slack only.
- **`nice work over here`** — `sometimes` · PR summary only, light praise (rule 8).
- **`LGTM!`** — `sometimes` · PR summary only. *"LGTM! one thing before merge tho..."*
- **`nitpick:`** — `sometimes` · PR comment only, a small point.
- **`this is for later...`** — `rare` · PR comment only, a deferred point.
- **`same here,`** — `rare` · PR comment only, the same point made again.
- **`ok...`** — accepts the previous point and then moves on — `sometimes` · a reply only. *"ok... agree but a difference from the type those banks can be used randomized from its creation..."*
- **`yes...`** — accepts the previous point and adds to it — `rare` · a reply only. *"yes... for the [a control] too..."*
- **`so` after a mention or at the start** — `sometimes` · not on a spec page (rule 18). *"@Drews, Franciele so this one is not the G..."*
- **`Again,`** — `rare` · Slack only, when the point was made before.
- **`I looked at this one...` / `I checked this with...`** — `rare` · a spec-page reply only (rule 18).

## Closers

How the message ends.

- **nothing** — end on the last point or on the open question — `often`. *"...something that I'm not seeing?"*
- **`please` / `plis` on the ask** — `sometimes`. *"...and no JSX please"*, *"...suggestions and nitpicks plis."*
- **`And that's it from me` / `thats it` / `that's pretty much it`** — `sometimes` · Slack only, a long post.
- **end-of-thought emoji** — `sometimes` · Slack: `:slightly_smiling_face:`, `:joy:`; PR comment: only 🙌, ✅ or 😆 and only on praise, an approval or banter (rule 7).
- **`sorry if it wasnt clear`** — after correcting how the reader understood him — `rare` · a reply only. *"...i even said lets persist all the stuff that we need to persist... sorry if it wasnt clear"*
- **`thanks`** — `rare` · Slack only. *"...this specific part of our workflow, thanks :slightly_smiling_face:."*
- **`cc @name @name`** — `rare` · Slack only, on its own line.
- **`Till further notice :hand:`** — `rare` · an away message only (rule 2).

## Hedges and reframes

What softens a claim or turns it around.

- **nothing** — state it plainly — `sometimes`. *"this return is lacking an `isLoading` property"*
- **`tho`** — `often`. *"This PR tho, introduces..."*, *"we should confirm this with design tho..."*, *"one thing before merge tho"*, *"even tho"*.
- **`I think`** — `often`. *"I think the name here is implying..."*, *"I think we need to refactor this..."*. On a spec page the next step is conditional instead (rule 18).
- **`maybe`** — `often`. *"maybe we can update the name to..."*, *"maybe in the future we can consider..."*
- **`I'd suggest` / `I'd say` / `I'd pass`** — `sometimes`. *"I'd suggest to create a utility function"*. `I'd say` also closes a clause: *"if it doesnt harm to add some kind of extra register then its ok id say..."*
- **`I'd argue here...`** — opens a disagreement with the previous point — `rare`. *"1. id argue here... i mean if we have a "[a translation key]" that just render Apply why we can have a "[another translation key]" that just render reset, and in german is always a 2 words thing?"*
- **`I'd push back a lil on...`** — a partial disagreement right after agreeing — `rare`. *"agreed but id push back a lil on the [a library] thing..."*
- **`if this is out of the scope of this PR...`** — `sometimes` · PR comment only.
- **`idk`** — `sometimes`. *"idk how that works in azure tho"*, *"idk tbh"*
- **`I mean`** — `sometimes` · Slack, Teams or casual. *"I mean lets reference it but we should move these files over there right?"*
- **`kinda`** — before the word it softens — `rare` · casual only. *"i dont see the purpose of having a kinda splitted screen here..."*
- **`for that matter`** — widens the scope after the fact — `rare`. *"on the [an area] record and in the [another area] too for taht matter..."*
- **`in theory`** — marks an expectation he has not checked yet — `rare`. *"we can use a /[a skill] to recon the work area too which in theory is just the [a page]... but it can affect other parts too"*
- **`basically`** — `sometimes`. *"you will analyse the session and basically gather what would be the best stuff"*
- **`from what I can tell`** — `rare`.
- **`I believe`** — `rare`. *"but i believe that a bank with options is what will make shine this skill"*
- **`although`** — reopens a point just after agreeing to it — `rare`. *"agreed... although if we reach understanding i have one more question"*
- **`in my opinion` / `from my point of view`** — `rare` · Slack only.
- **`now that I think of it`** — a revision mid-comment — `rare`. *"...that also can be a very good option now that I think of it"*
- **`you know what...`** — a change of mind in the middle of a message — `rare` · Slack or casual. *"you know what... lets remove the typos from this desing..."*
- **`That being said...`** — `rare` · Slack only, a long post.
- **`not gonna lie`** — `rare` · not in a PR comment.
- **`tbh`** — `rare`.
- **`correct me if I'm wrong`** — opens a question he half-knows the answer to — `rare`. *"correct me if i wrong on this one... but what is the indsutry standard to name custom hooks..."*
- **`worst case scenario`** — shrinks the stakes of an agreement — `rare`. *"Worst case scenario, if they ask specifically for something like this we should include it, otherwise I’d say that let’s stick with the natural way that react-i18next works."*, *"worst case scneario wee are just recommending stuff change on implementation..."*
- **`in any case`** — drops the detail he just gave and states the point that holds either way — `rare`. *"...seems a bit too much for the first version... in any case i can just add another player in the "exceptional" case where i need another type of settings/role."*
- **`but still`** — grants the point and keeps his question or his position — `rare`. *"seems complex enough to be a different app... which i wont agree... but still we should find a  graceful way of merging what we have..."*
- **`but wait...`** — pulls the scope back when his own example was taken further than he meant — `rare` · a reply only. *"ok but wait... i just said my use case... doesnt mean that we should support it now..."*

## Check-ins

The question that asks for the reader's side.

- **nothing** — a statement, an announcement or a heads-up asks nothing — `often`.
- **`wdyt?`** — `often`. *"maybe we can update the name to `isCategoriesFiltersActive`? wdyt?"*
- **`...right?`** at the end of a clause — `sometimes`. *"is this change on purpose right?"*, *"I get it because you cannot select further if you don't have a group right?"*
- **`something that I'm not seeing?` / `or is there something I'm missing?`** — `sometimes`.
- **`lmk` / `lmk if anything` / `lmk if there's a reason for it`** — `sometimes`.
- **`does that make sense tho?`** — `rare`.
- **`ykwim?` / `you know what I mean?`** — `rare` · casual only. *"like some times i just start directly liek "i was doing that"... ykwim?"*
- **`what do you guys think on this one?`** — `rare` · Slack only.
- **`Please share your thoughts about it`** — `rare` · Slack only, a long post.
- **`would you push back?`** — invites the disagreement right after he states his preference — `rare`. *"...so in my head it makes more sense to picture it as a player... wdyt? would you push back?"*

## Intensifiers

What turns a word up.

- **nothing** — `often`.
- **`really`** — `sometimes`. *"now looks really nice!!"*, *"really simple"*
- **doubled or tripled `!!`** — `sometimes`. *"now looks really nice!!"*
- **repetition, `very very veeeery`, `very very x1000`** — `rare` · Slack or casual.
- **`for sure`** — `rare`. *"it is a client component for sure"*
- **`af`** — `rare` · not in a PR comment, not on a spec page (rule 18). *"(guilty af)"*
- **`tf` inside a phrase** — `rare` · Slack only, not on a spec page. *"prop tf drill"*
- **`def`** — `rare` · casual only.
- **`100%`** — `rare`. *"and that is 100% proved that will work or do we need to have a ticket of mini-poc or something?"*
- **`by all means`** — a strong yes, after a condition — `rare`. *"if that can be achieved in a graceful way, meaning following the docs of the tools and stuff then by all means... lets do it"*

## Reactions

A short word that reacts to what someone else said or did.

- **nothing** — `often`.
- **`nice!`** — `sometimes` · PR reply after a suggestion was applied.
- **`agreed` / `i agree` / `agreed on the rest`** — a reply to a list of points — `sometimes`. *"agreed on the rest"*, *"agreed with the three policies and both choices..."*
- **`yep,`** — `rare`. *"yep, rule of 3, we need to move this..."*
- **a lone 😆** — `rare` · PR reply to a joke only (rule 7).
- **`hahahahah`** — `rare` · casual only.
- **`omg`** — `rare` · casual only.
- **`clear...`** — `rare` · a reply only. *"clear... next one then"*
- **`i see...`** — takes in an explanation before he answers it — `rare` · a reply only. *"i see... ok from my way of seeing it is player for sure, but i see your recommendations..."*
- **`ah ok...`** — a misunderstanding just cleared — `rare` · a reply only. *"ah ok... then yes have a different setthing per section seems a bit too much for the first version..."*
