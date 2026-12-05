# Responses: what each one is, when it wins, how it's written

Every argument is a chain: **uniqueness (status quo) → link (resolution causes X) → internal link(s) (X causes Y) → impact (Y is bad, this bad)**. Each response attacks exactly one step. Label the step before you pick the response.

## Defense (takes away their offense)

**[NU] Non-unique.** Their link or impact already happens in the status quo, so voting for them changes nothing.
- Works when the trend is already underway, or a bigger driver ("thumper") already triggered the link.
- Proof needed: a recent card showing the thing happening *now*, ideally bigger than what the resolution adds.
- Shape: `[NU]---Europe's __already rearming__---spending up __11%__ to __$634B__---growth should've __triggered__.`
- **Thumper**: a variant that says something bigger already caused their link and the impact didn't happen. "If X triggered it, 2026 would have."

**[NL] No link.** The resolution doesn't cause their first step.
- Works when the mechanism is wrong (money can't flow there, the law doesn't do that, the actor doesn't care).
- Shape: `[NL]---EU rearmament money is __locked to European industry__---India's __capped out__.`

**[DL] Delink / internal link defense.** The link happens, but it doesn't lead to the next step: the capability doesn't work, the actor won't respond that way, or the empirics say otherwise.
- Shape: `[DL]---Quantum sensing is __ineffective__ for submarine detection in the open ocean.`

**[NI] No impact / impact defense.** Even if it all happens, the impact is small, unlikely, or not existential.
- Mitigation (it's smaller) is weaker than terminal defense (it's zero). Say which one you have.
- Includes "empirically denied": the same thing happened before without the impact.

**[AC] Alt cause.** Something else causes the harm, so solving their piece doesn't fix it. Best against solvency or advocacy claims ("ratifying fixes hypocrisy"). It lowers their solvency, but it's not terminal unless the alt cause is *sufficient* on its own.

**No solvency / circumvention.** The resolution doesn't fix their harm: no enforcement, actors defect, it gets ignored. On TPNW-style topics: no verification, no nuclear states join, NATO doctrine unchanged.

**[ID] Indict.** An attack on the evidence itself:
- **Power-tag**: the tag claims more than the highlight says.
- **Clipped**: words deleted mid-sentence that change the meaning (diff_card.py finds these).
- **Context**: the next paragraph qualifies or reverses it.
- **Their author concedes ours**: rehighlight their card in pink. This is the strongest kind, because they can't attack their own author.
- **Date**: outdated, and events since have overtaken it.
- **Quals / bias**: no expertise, advocacy group self-reporting, or a conflict of interest.
- **Misread study**: correlation sold as causation, wrong sample, wrong country.
- **Contradiction**: their card A says the opposite of their card B. Read both, rehighlight both.
- `[DL+ID]` combines them: their own evidence breaks their internal link.

## Offense (gives you a reason to vote)

**[T] Link turn.** The resolution *reduces* their impact. Their argument flips into your offense.
- Shape: `[T]---The AFF makes first strike __easier__ even if quantum sensing is __feasible__.`

**[T] Impact turn.** Their impact is actually *good* (e.g., prolif → stability). It's high-risk and needs strong evidence. Only use it when the user wants to, or when the evidence is excellent.

**Never double turn.** A link turn (aff *prevents* X) plus an impact turn (X is *good*) means you're saying the aff prevents a good thing, which is offense for them. One turn type per link chain.

**NU vs. link turn conflict.** If you say "X happens anyway" (NU), your own turn saying "the aff stops X" becomes non-unique too. Read NU and a link turn on the same step only when the turn is about magnitude ("it's happening, and the aff makes it *worse*"). Say that explicitly in the tag.

## Weighing / comparison (analytics, usually no card)
- **Prefer our evidence**: more recent, better quals, empirical vs. predictive, analyzes actual decision-makers, consensus vs. one author. The blockfile's pattern:
  ```
  Prefer this to Adamsky
  a. It analyzes actual Russian action and spoke to those in Kremlin's military decision-making, not just exterior strategists
  b. International Crisis Group is a variety of experts compared to just one
  ```
- **Probability**: how many links have to go right. Count them out loud: "five independent steps at 50% each = about 3%."
- **Timeframe**: whose impact hits first, and whether their timeframe card actually says that.
- **Magnitude / reversibility**: and whether their magnitude claim is carded at all.
- **Strength of link**: carded causal claim vs. tag-only assertion.

## Balancing a response set
For one contention, in tech, in this order:
1. Best **offense** (1–2 turns), if you have a clean one.
2. The **defense** that hits the step their whole argument hinges on (usually NL/DL on the link).
3. **NU** if the trend is clearly in the status quo.
4. **ID** on their weakest or overclaimed card, ideally with a pink rehighlight.
5. **NI**/mitigation on the impact.
6. **Weighing** analytic.

Spread responses across different steps. Five responses on the impact while the link goes untouched is a bad set. In a 2nd rebuttal you usually have time for 3–5 responses per contention, so cut the extra responses down to the best ones and mark the others as backups.

## Analytics: how to write them
A logical assertion or common-knowledge empiric that doesn't need a card. Formula: **claim → because → so what**, in 25 words or fewer. Never pad.

Good (blockfile-style):
- `Their timeframe card is for when GPS goes __down__ and has __nothing__ to do with finding subs---no card says __detection__ arrives by 2027.`
- `Adamsky is a former IDF soldier---he's hasty to prioritize the oppressor.` (bias)
- `If Europe's 11% surge didn't trigger Indian escalation, the aff's marginal shift won't.`
- `Their link is a __maybe__ stacked on a __maybe__---"could" and "may" in every card. Probability is near zero.`

Bad: "It is important to note that the opponent's argument fails to take into account the various factors that..." (pure filler).

Re-explanation is fine when the original claim is a mouthful: one short line in plain words, then the punch.

Good analytic sources: their own concessions in cross-ex or their own cards, missing steps in their link chain, timeframe mismatches between their cards, double-counting, historical precedent everyone knows (Cuban Missile Crisis, Ottawa Treaty, NPT 1970), basic incentives ("states don't give up deterrents during a war on their border").
