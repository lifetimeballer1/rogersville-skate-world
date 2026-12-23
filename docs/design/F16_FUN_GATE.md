# F16 — Fun gate sheet (5 fresh testers)

Run after the device pass. Five first-time testers who have not seen the game. Each one plays on a phone at 390×844 (or their own phone) from **New game** with **no help from the tester**. A tester may answer one clarifying question: "snapshot — what are you doing right now, and why?" at about minute 5, minute 12 and after the first night.

The five questions are the five testable things from `docs/design/GAME_FUN_PLAN.md` §0 and §1.1–§1.4. Ask them after the first 15 minutes. Write Y / N and one short quote of what the tester said. The pass bar for each question is in the table.

## The five questions

| # | Ref | Question to ask the tester | Pass bar |
|---|---|---|---|
| Q1 | §1.1 | "In the last 15 minutes, did you make a decision where you gave something up and saw what happened? Tell me twice: 'I chose X and Y happened.'" | 4 of 5 testers say "I chose X and Y happened" at least twice, without a prompt. |
| Q2 | §1.2 | "From the start, with no help: were you riding within 60 seconds? Could you say what you were carrying and what the clock meant? Did the plate send you the right way? Did you make one choice without being told? At the lot, did you build or place one thing, and can you say what to do next?" | 5 of 5 riding within 60 s; 4 of 5 can state the next step; plate read without asking. |
| Q3 | §1.3 | "By the end of the first night: did a threat come that you saw coming? Did you do one thing that changed the outcome? Did the dawn report name what you did and what it cost? Did you keep or lose haul for a reason you can name?" | Yes to (a)–(d); tester can name the reason. |
| Q4 | §1.4 | "Your first real choice: was it yours to make? Did it change something within 10 minutes (a fight, a price, a door, wanted level)? Did it change something later (a character beat, an ending, a road that closes)? What did you give up?" | Yes to (a)–(c); tester names what they gave up. |
| Q5 | §0 / §1.2 | "What are you doing right now, and why?" (minute 5, minute 12, after the first night) | A clear answer at all three checkpoints. |

Names as written in the plan:
- Q1 §1.1 — Core loop: one real decision every 90 s, and you saw what it did
- Q2 §1.2 — First 10 minutes: taught the whole loop, and you knew the next thing to do
- Q3 §1.3 — First night: a readable threat and a defense that visibly worked
- Q4 §1.4 — First weighted choice: yours, changed soon, changed later, and you can say what you gave up
- Q5 §0 / §1.2 — Can say out loud what they are doing and why

## Results — five blank tester rows

Mark Y / N per question. Notes: one short quote or the reason for a N.

| Tester | Date | Phone | Q1 | Q2 | Q3 | Q4 | Q5 | Notes (what they said) |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |
| 4 | | | | | | | | |
| 5 | | | | | | | | |

## Gate decision

- **Q1** passes with 4 of 5 testers saying "I chose X and Y happened" twice without a prompt.
- **Q2** passes with 5 of 5 riding within 60 s and 4 of 5 stating the next step.
- **Q3** passes with 4 of 5 testers answering yes to (a)–(d).
- **Q4** passes with 4 of 5 testers naming what they gave up.
- **Q5** passes with 4 of 5 testers giving a clear answer at all three checkpoints.

If two or more questions miss the bar, the build does not pass the fun gate: write the top two frictions the testers named and fix those first.

```
Gate result:  PASS / FAIL        Signed: ______________        Date: __________
Top two frictions the testers named:
1. ____________________________________________________________________________
2. ____________________________________________________________________________
```
