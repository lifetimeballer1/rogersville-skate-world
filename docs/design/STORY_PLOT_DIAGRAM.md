# Rogersville: After the Quiet — main story plot diagram

Status: **design only.** No game code. Written 2026-12-18 for owner jesce.
Branch: `docs/story-plot`. Base: `feat/rogersville-skate-world`.

Look: Telltale's *The Walking Dead* comic ink. Muted warm palette (paper, bone,
rust, ochre). Heavy ink outline, flat shadow shapes. Dry local humour, not
grimdark. The town is the main character.

Sources read first: `docs/SURVIVAL_DESIGN.md`,
`docs/SWARM_CONTRACTS.md`, `docs/OBJECTIVES_DAYGATING_SPEC.md`,
`docs/SURVIVAL_PACING_AUDIT.md`, `docs/LANDMARKS_BLUEPRINT_POIS.md`,
`docs/LAYOUT_A_CORRIDOR.md`, `docs/GHOST_RESIDUAL_66.md`,
`docs/HISTORY_PURGE.md`, `docs/RECONSTRUCTION_CONFIDENCE.md`,
`data/game/pois.json`, `data/game/base_sites.json`, `data/game/businesses.json`,
`web/weapons.js`.

## 1. Premise (one line)

A courier rides into a sealed Rogersville on a skateboard with one package for
the old school radio mast, and the town's last voice on the radio is a kid who
needs it before the tenth night.

## 2. What the lore fixes (do not contradict)

- The highway and the power died in a chemical fire upstream. The town went
  quiet. The radio only receives.
- The player is the Courier. Unnamed. A board, a bag, a receive-only radio.
  Riders A–E are looks only.
- One safe window per day. The clock is the day gate. Night brings the Hollow
  (they follow noise) and, from Day 2, a night raid wave.
- Vehicles are day-gated: skate Day 1, bike Day 2, car Day 5, pickup Day 7,
  SUV Day 8. Speed is map access.
- Endgame is the **Beacon**: the mast at the Old Gym (the school). Power it and
  live through night 10. Endings: **Signal** (broadcast and leave in a working
  vehicle, 3 fuel) and **Homestead** (stay; garden, walls and 3 survivors).
  These are story endings: the run does not end at day 10 (F7 D2 — homestead
  card, then free roam with the night table held).
- The four factions: **The Remnant** (Town Hall, order and ration cards),
  **The Spokes** (Diamond Field, every road open), **The Vault traders**
  (Cypress Vault, water and fuel trade), **The Choir of the Shallows**
  (the lake, let the water take the town, main hostile faction). Raiders are
  not one of the four: they want loot and fuel, not bodies.
- Map names are the 15 POIs in `data/game/pois.json`. Base sites are the 8 in
  `data/game/base_sites.json`, with the three starter names kept.
- Blueprint POIs stay true: `fence_gate` at 1295, `workbench` at 1205,
  `generator` at Redrock, `beacon` at the Old Gym.
- **Guns and weapons are in the game** (owner rule, jesce). The live game has
  a pistol, a shotgun, a rifle, a bat, a knife, plus a crowbar, a hatchet, a
  claw hammer, the skateboard as a melee swing, and base traps. The old
  `SWARM_CONTRACTS.md` §3.3 line about no guns is out of date and does not
  block this story. Melee and traps stay in the beats, next to the guns.
- **Gunfire is loud.** A shot raises noise and heat, and noise draws the
  Hollow. The story uses that trade in every fight: the bat, knife and traps
  are quiet; the pistol and shotgun end a fight fast and bring company. Ammo
  is part of the haul, like fuel.
- Live clock and raid numbers, not old design numbers: Day 1 is 600 s, then
  660 / 720 / 780 / 840 s from Day 2 on (`web/day_cycle.js`). Safe light ends at
  0.8 of the day. Nights follow `web/night_ramp.js`: night 1 is one slow Hallow
  that bumps the barricade and leaves (F7 D1), first raider night 4, 4 raiders
  night 10, and the table holds after that.

## 2a. Weapons in the story

| Weapon | Kind | Where it fits in the story | Trade-off in the beat |
|---|---|---|---|
| Pistol | Gun, one hand, medium range | Ch3 hall fight (optional), Ch5 Redrock raiders, Ch7a base gate, Ch7b gym stairs. | Fast, loud. Each shot adds noise and can pull Hollow. |
| Shotgun | Gun, close range | Ch5 Redrock (close pump fight), Ch7a base breach, Ch7b stairs when the wave is on the barricade. | Stops a close group. Very loud. Few shells. |
| Rifle | Gun, long range | Ch7b roof and gym windows; covering the stairs from the roof walk. | Best for one far target on the roof line. Heavy, slow, loud. |
| Bat | Melee, quiet | Ch2 first night, Ch5 raider brawl, Ch7a breach, Ch7b close on the stairs. | Quiet and strong. Needs to be close. |
| Knife | Melee, silent | Ch4 Archive and Vault, Ch6 gym stairs, Ch7b roof. | Quiet, fast, weak. Good for Hollow without calling the Choir. |
| Crowbar, hatchet, claw hammer | Melee, tools | Anywhere a player has one instead of the bat. | Crowbar and hammer also suit breaking into locked rooms (hall radio room, Vault cage). |
| Skateboard | Melee, always carried | Any beat. The quiet default swing. | Low damage, never lost, never runs out of ammo. |
| Traps (base pieces) | Static | Ch2 base, Ch6 gym stairs, Ch7a base, Ch7b stairs. | Free damage on a fixed line. Needs to be placed ahead of time. |

## 3. Plot diagram (Freytag)

```
 tension
   ^
   |                                                        CX  night 10 hold the roof
   |                                                    __/\
   |                                       CR night 9  /    \   FA  dawn report
   |                                      __/\  storm /      \____
   |                      R3  R4        /    \/                 \  RES  A Signal
   |            R1  R2  _/\  _/\      /                          \      B Homestead
   |      II   _/\  _/   \/    \____/
   |   E _/\  /
   |____/  \/____________________________________________________________> time
       Day1  2    4    5-6   7   8-9      9      10    +1
       Ch1  Ch2  Ch3  Ch4  Ch5  Ch6      Ch7a   Ch7b   dawn
```

| Freytag step | Chapter beat | Day window | Place | Intensity |
|---|---|---|---|---|
| Exposition | Ch1 The Sign | 1–2 | US-72 west limit, First Creek bridge | 2 |
| Inciting incident | Ch2 The First Night | 2–3 | Starter base (1205 Turner Lindsey / US-72 strip camp / Lee St) | 4 |
| Rising action 1 | Ch3 The Ledger | 4–5 | The Ledger (Town Hall) | 5 |
| Rising action 2 | Ch4 Paper and Price | 5–6 | The Archive, Cypress Vault | 6 |
| Rising action 3 | Ch5 The Toll at Redrock | 7–8 | Redrock Fuel | 7 |
| Rising action 4 | Ch6 The Voice on the Roof | 8–9 | The Old Gym | 8 |
| Crisis | Ch7a Storm Night | 9 (night) | Base and the low road | 9 |
| Climax | Ch7b Signal Fire | 10 (night) | The Old Gym roof | 10 |
| Falling action | Dawn report | 11 (dawn) | The Old Gym roof, the base | 4 |
| Resolution | Ending A Signal / Ending B Homestead | 11 | The gate / the town | 2 |

Two rest beats sit before big spikes: the morning after each raid (untimed
base phase) and the ride out to the next place (skate, no combat). High
intensity never runs more than two beats in a row.

## 4. Acts

| Act | Days | Chapters | Job |
|---|---|---|---|
| Act 1 — The Town That Closed | 1–3 | Ch1–Ch2 | Teach the loop. Show the sealed town and the radio voice. Give the courier a reason to stay. |
| Act 2 — What People Charge | 4–9 | Ch3–Ch6 | The town's four answers to the Quiet. Three choices. Each deal costs something. |
| Act 3 — The Tenth Night | 9–11 | Ch7a–Ch7b + endings | Lose one thing you cannot save. Hold the roof. Pick what the light is for. |

## 5. Chapter beats

Each beat is a short story state, not a cutscene. "Mechanic" names the shipped
or planned play it uses.

### Ch1 — The Sign (Exposition)

- **Place:** US-72 west town limit. Town sign, First Creek bridge, quarantine
  barricade with a skate-width gap, BRIDGE OUT board. Then the ride in: 1295
  spawn, 1205 house, US-72 strip.
- **Goal:** Get past the barricade and find a roof for the night.
- **Obstacle:** The gap fits a skateboard only. Light is short (4:00 on Day 1).
  Loot nodes sit along the road and searching makes noise.
- **Turn:** The receive-only radio catches a loop from the Old Gym. A girl's
  voice: "If you're the rider at the west sign, don't answer. Just listen.
  They're counting heads at Town Hall." It repeats.
- **Emotional point:** The town is not empty, and someone already knows the
  courier is here.
- **Mechanic:** Skate travel. Day clock. Looting the entrance slice. Claim a
  base (starter sites). Teaches: the board is quiet and fast.

### Ch2 — The First Night (Inciting incident)

- **Place:** The starter base. 1205 Turner Lindsey white house (140 m from
  the entrance), US-72 strip camp, or Lee Street house.
- **Goal:** Claim a lot and hold the first night raid.
- **Obstacle:** Night 2 brings the first wave (2 raiders) and no walls yet.
  A full noise bar brings Hollow. The bag holds one sealed package marked
  "Rogersville High — station." The player has a bat or knife at best. A
  gunshot here is a mistake: it empties both raiders and fills the noise bar.
- **Turn:** At golden hour the radio loop cuts off mid-word. At dusk the
  Remnant's bulletin comes on: the town seal holds, and the ration list
  closes at dawn on Day 5. In the morning a toll mark is scratched on the
  gate: "Fuel for the road. We come back."
- **Emotional point:** The courier came to deliver one box. Now the town has
  a claim on them, and a list says who counts.
- **Mechanic:** Base defense and repair (mend). Night wave. Build. Quiet melee
  (bat, knife, board) and a first trap. The Night-2 raid is the teacher: cheap
  to lose, hard to forget.

### Ch3 — The Ledger (Rising action 1)

- **Place:** The Ledger (Town Hall), downtown, about 500 m from the strip.
  Bike from Day 2; car from Day 5 makes the round trip safe.
- **Goal:** Find who keeps the mast key and when the seal lifts.
- **Obstacle:** Remnant guards, a fire hazard at the hall, and Chair Mara
  Vance. She will talk, but only about the list. The key ring is on her belt.
- **Turn:** The mast key is real and Mara has it. She will not hand town keys
  to a rider from outside. Sign the ration list and the key is the courier's.
  Refuse and the key must come from the hall's radio room by other means.
  The list closes at dawn on Day 5.
- **Emotional point:** Order is mercy to the people inside and a sentence to
  everyone else. Mara is not wrong and not kind.
- **Mechanic:** Choice C1 (The List). Looting (radio parts, blueprints, ammo).
  Skate travel. Optional Remnant guard fight if the player forces the radio
  room: pistol or crowbar on the door, bat in the hallway. Every shot brings
  Hollow to the hall fire. Elevated line: grind the hall rail instead of the
  front steps.

### Ch4 — Paper and Price (Rising action 2)

- **Place:** The Archive (library) and Cypress Vault (bank), both downtown.
- **Goal:** Get the mast plans from the Archive and the mast parts from the
  Vault.
- **Obstacle:** The Archive is dark and smoky; every search draws Hollow.
  At Cypress Vault, trader Hollis Meek holds the parts and wants the package
  as collateral. An electric hazard sits under the drive-through canopy.
- **Turn:** The plans show the Old Gym mast needs three things: the antenna
  key, the courier's cell, and a generator run on fuel from Redrock. The
  Vault has the parts, the copper and the relays. Hollis will trade for
  chits, for a water debt on the town, or for one clean job: grind the
  canopy, take the parts from the upper cage, never touch the ground floor.
- **Emotional point:** Everyone in Rogersville is charging the courier for
  the town's own survival, and doing it politely.
- **Mechanic:** Choice (pay / take the Vault job / sign the water debt).
  Looting for blueprints, parts and ammo. Hollow noise pressure: knife or bat
  is quiet, a pistol shot across the lobby is not. Silent elevated route
  (grind line, no ground floor).

### Ch5 — The Toll at Redrock (Rising action 3)

- **Place:** Redrock Fuel (the fuel depot), fire and toxin hazards.
- **Goal:** Fill cans for the mast generator and for an escape vehicle.
- **Obstacle:** Rook Tandy's raiders hold the pumps. The ground is hot. The
  day is running out and dusk brings the wave.
- **Turn:** Tandy does not want the town. He wants fuel to move his people
  out. He is on the outside of Mara's list, and so are the thirty people
  with him. He names a toll. The courier can pay it, offer his crew a place
  at the base, or fight. Tandy's crew has bats, knives and one shotgun on the
  canopy.
- **Emotional point:** The raiders are neighbours the list left behind.
  "Loot, not bodies" is Tandy's rule, and he breaks it when he is scared.
- **Mechanic:** Choice C2 (The Toll). Raider fight or trade: shotgun for the
  close pumps, pistol for the canopy, bat and knife for a quiet push. A shot
  at Redrock is loud and the depot is a fire hazard, so traded shots draw
  Hollow onto both sides. Looting fuel and shells. Day gating: car (Day 5) and
  pickup (Day 7) carry enough fuel, parts and ammo in one run. Night wave
  clock pressure.

### Ch6 — The Voice on the Roof (Rising action 4)

- **Place:** The Old Gym (school), north side, 1,000–1,200 m out. Car from
  Day 5, pickup from Day 7, SUV from Day 8. North route past North Gate.
- **Goal:** Reach the roof, find the voice, fit the cell.
- **Obstacle:** The gym is a shelter for people left off the list. The roof
  walk needs fences ollied and rails ground. A collapse hazard sits on the
  east walk. Remnant guards arrive to claim the mast for the town.
- **Turn:** The voice is Juno Hale, fifteen, alone on the roof with a school
  radio and a jammed gate. The loop was a lure. She has been calling anyone.
  The mast will not light without fuel and the antenna key, and the Choir is
  coming at dark to stop any broadcast: "Noise calls them. Noise calls
  everyone."
- **Emotional point:** The voice that kept the courier moving is a scared kid
  who has been talking to an empty town. Who the roof belongs to is now a
  real question.
- **Mechanic:** Skate travel and roof line (ollie, grind). Choice C3 (The
  Mast). Night defense of the gym stairs: traps on the steps, knife and bat
  for quiet, pistol and shotgun if the Choir pushes through. Day gating
  (which vehicle can make the north run and bring fuel back).

### Ch7a — Storm Night (Crisis), night 9

- **Place:** The starter base and the low road to the gym.
- **Goal:** Keep the cell, the base and the route to the Old Gym alive
  through one storm night.
- **Obstacle:** The storm stops bikes and cars (skate only). The Choir cuts
  the low road and floods the crossing. The combined night wave hits the base
  and the gym stairs at the same time. The cell can be in one place only.
- **Turn:** The storm and the Choir split the courier in two. Carry the cell
  to the gym and the base takes the hits. Stay and hold the base and the low
  road is gone by dawn, so Day 10 starts with the long high-school route and
  less light to spare. No choice saves both.
- **Emotional point:** You cannot save everything. For once the town has to
  carry some of it. If Gus Odom is at the chapel, he shows up after to wrap
  wounds and say nothing about the cost.
- **Mechanic:** Choice C4 (The Cell or the Gate). Night wave. Base defense and
  repair: traps at the gate, shotgun at the breach, bat inside the walls.
  Storm travel (skate only). The dawn report names what was lost.

### Ch7b — Signal Fire (Climax), day 10 and night 10

> **F7 D2 (2026-12-22):** day 10 is a HOMESTEAD card at dawn, then free roam
> continues with the night table held (`nightProfile(10+)`). The story ending
> comes from L6; no game over comes from the week deadline or from day 10. The
> hold-the-roof text below is the old finale idea and is kept for reference only.

- **Place:** The Old Gym roof and stairs.
- **Goal:** Run the generator on Redrock fuel, fit the cell and the antenna
  key, and hold the roof through night 10.
- **Obstacle:** The largest wave of the game: Hollow (cap 18) plus raiders,
  plus the Choir if the mast was opened to the Spokes. The roof line must be
  skated under pressure (roof gaps, rail grind, collapse walk). Barricades on
  the stairs are built from the base's stock. Juno holds the mic.
- **Turn:** The mast lights. The final order goes out in the courier's own
  words: the list, the open town, or the left-out names. Allies on the stairs
  and in the yard are the ones the three choices earned. The wave breaks at
  dawn. Outside, a voice answers on the channel — the first voice from
  outside Rogersville since the Quiet.
- **Emotional point:** The courier finally delivers the package. The town
  answers back. The courier decides what the light is for.
- **Mechanic:** Night wave and base defense at the gym. Guns on the stairs:
  shotgun when the wave is on the barricade, pistol at the door, rifle from
  the roof walk on the far stair. Bat and knife when they are over the wall;
  traps on the steps. Ammo is stock to manage next to fuel. Skate roof line.
  Ending choice at dawn.

### Falling action and resolution, dawn after night 10

- **Falling action:** The existing dawn report runs. Two story lines are
  added: what the stairs look like now, and who is standing at the gate.
  Defenders who fell are named in one line. The radio plays the outside
  voice once, then waits.
- **Night 10 wave and guns:** the pre-night forecast shows the wave and the
  ammo count in one line. Gunfire draws extra Hollow to the stairs; the
  defence works with bullets, but a quiet line of traps and melee keeps the
  wave smaller. Both are valid. The report names which.
- **Resolution:** At the mast the Courier picks **Ending A — Signal** or
  **Ending B — Homestead** (section 8). The choice is offered only if its
  condition is met. A one-line HUD note says what is missing if it is not.

## 6. Cast (8 named people)

The Courier is the player. Riders A–E stay looks only.

| Name | Where | Want (one line) | Flaw (one line) | Story job |
|---|---|---|---|---|
| **Mara Vance** | The Ledger (Town Hall) | A signed ration list and walls that hold. | She believes a short list is kinder than an honest one, and hides the seal order behind it. | Remnant chair. Holds the mast key. Choice C1. |
| **Willa Pratt** | Diamond Field and the Long Mile | Every road open and every gate unlocked. | Rides like the road owes her, and never asks for help. | Spokes courier. Rival on the Long Mile, ally for C1-C and C3-B. |
| **Hollis Meek** | Cypress Vault | Water and fuel trade under one ledger. | Hoards and calls it prudence. Puts a price on safety. | Vault trader. Holds the mast parts. The Vault job. |
| **Etta Cole** | The Shallows | Let the water take the town and the noise stop. | Mistakes surrender for peace. Lets followers walk into the lake. | Choir leader. Main hostile. Drives night 9. |
| **Rook Tandy** | Redrock Fuel | Fuel to move his people out of Rogersville. | Takes a toll in fear and cannot stop at enough. | Raider captain. Choice C2. May hold the roof on night 10. |
| **Juno Hale** | The Old Gym roof | Someone to answer. | Lies about being alone. The radio loop is a lure. | The voice on the radio. Holds the mic. Choice C3. |
| **Gus Odom** | First Light Chapel | The clinic open to anyone. | Hands meds to people who rob the town. Bad at saying no. | Medic. Heals between beats. Possible survivor at the base. |
| **Boone Kersey** | Orchard Co-op and Long Mile Yard | The orchard and the mast to both work. | Stays put, and keeps the jammed radio a secret. | Mechanic. Explains the mast in Ch4. Gives the workbench and fence-gate blueprints. |

Casting note: each name is original. Nothing here uses a real brand, mark or
mural. Public place names (Town Hall, US-72, Turner Lindsey Road, County 92,
First Creek) stay as they are.

## 7. Choices and consequences

Each choice is a two- or three-panel comic card. No timer. The card can be
answered later at the same place. Until then the default state holds.

### C1 — The List (Ch3, The Ledger)

| Option | Now | Night 10 | Ending effect |
|---|---|---|---|
| **A. Sign it** | Key in hand. Remnant trust +. North Gate opens for the Courier. | 2 Remnant guards hold the gym stairs. | Signal: clean pickup, listed people only. Homestead: Choir and Tandy are hostile at the gate (wave +1 if C2 was refuse). |
| **B. Refuse** | Leave it blank. Key must be looted from the hall radio room. Willa +. Remnant −. | No Remnant guards on the stairs. The Courier's own walls hold. | Signal: anyone at the gate boards. Homestead: Vault prices +10% for a day (the list people sulk). |
| **C. Take it to Willa** | Remnant turns hostile in the street. Spokes publish the list; all town gates open at dawn Day 6. Key taken from a Remnant patrol. | 2 Spokes skaters hold the gym gate (fast, weak). Choir and raiders are no longer "outside". | Signal: open boarding, more people leave. Homestead: all gates stay open (one extra wall needed on night 10). |

### C2 — The Toll (Ch5, Redrock Fuel)

| Option | Now | Night 10 | Ending effect |
|---|---|---|---|
| **A. Pay 4 fuel** | Tandy's crew leaves the pumps. | 2 raiders from Tandy's crew fight the Hollow at the gym gate. | Redrock pumps are dry; escape fuel must come from another station or parked cars. |
| **B. Offer a place at the base** | Tandy's crew camps outside the base walls. | Walls at Block (tier 3) or better: 3 extra defenders. Below Block: they steal 1 stash resource per night from night 8, and leave on night 10. | Homestead: +1 survivor count toward the 3. Signal: Tandy's crew keeps the gate open at dawn. |
| **C. Refuse and fight** | Fuel kept. Tandy's crew is driven off with guns, bat and traps. Ammo spent here is ammo missing on night 10. | Raiders are a second hostile group on night 9 and night 10 (wave +1, they hit the roof stairs, armed with bats and a shotgun). | Tandy's last note stays on the pump: "We wanted loot, not bodies." |

### C3 — The Mast (Ch6, The Old Gym roof)

| Option | Now | Night 10 | Ending effect |
|---|---|---|---|
| **A. Give it to Mara (Remnant)** | Remnant guards take the stairs. Broadcast is closed: the ration list only. | Remnant holds the roof stairs (2 guards). Choir wave normal. | Signal: listed people only. Homestead: gates close at dusk; Vault trade restricted. |
| **B. Give it to Willa (Spokes)** | Open broadcast. Every gate unlocks at dawn Day 10. | The Choir hears the open signal and comes in full: wave +2, focused on the stairs. | Signal: anyone who can reach the gate leaves. Homestead: gates unlocked forever (more survivors arrive, weaker walls). |
| **C. Leave it to Juno (rooftop kids)** | The broadcast carries the left-out names. Juno stays on the mic. | Remnant recalls its guards. 1 rooftop kid helps on the stairs. | Signal: the kids decide who boards (the left-out and hurt first). Homestead: +1 survivor (Juno's group) at the base. |

### C4 — The Cell or the Gate (Crisis, night 9 storm)

| Option | Now | Day 10 | Midnight cost |
|---|---|---|---|
| **A. Carry the cell to the gym** | Skate the storm to the Old Gym. Mast ready at dawn. | Full light window on Day 10. | The base is hit: 1 barrier piece destroyed, 1 stash resource stolen (dawn report names them). |
| **B. Stay and hold the base** | Base keeps its walls and stash. Cell is safe in the stash. | Flood cuts the low road. Ride the long high route; less daylight for fuel and prep. | The Choir's wave hits the gym stairs harder (wave +1 if the mast is open). |

### Consequences that are always visible

- Gates: open or closed on the minimap and in the world (barrier mesh, sign).
- People: named NPCs move, stay or leave at POIs. Guards appear or vanish on
  the gym stairs.
- Night wave: size, kind and target change on nights 9 and 10. The existing
  pre-night forecast line names the extra crew ("2 Spokes skaters, 1 rooftop
  kid").
- Base: visitors, camp, theft, a new survivor.
- Noise and ammo: gunfire raises heat and pulls Hollow. The pre-night
  forecast and the minimap show the extra draw. Spent shells do not come back.
- Radio: the loop and epilogue lines change with the flags.
- Dawn report: one or two story lines added, each at most 120 characters.

## 8. Endings (2)

Both endings share the same climax: the mast lights on night 10. At dawn the
Courier picks the ending. Each ending shows its requirements from Day 6 on the
base dawn card as a one-line checklist.

### Ending A — Signal

- **Condition:** Beacon powered, one working vehicle at the gym or the gate,
  3 fuel in its tank.
- **What happens:** The Courier broadcasts and leaves in the vehicle.
  Rogersville stays quiet behind the tail lights, but it is on the map again.
- **Epilogue by choice:**
  - C1-A / C3-A: the vehicle carries the listed. Mara watches from the gate
    and writes down the plate number.
  - C1-C / C3-B: anyone who can reach the gate boards. Willa skates the
    guardrail beside the car for a mile.
  - C3-C: the rooftop kids pick the load. The officials stay.
  - C2-A: Tandy's crew salutes from the road with empty cans.
- **Closing radio line:** Juno keeps the loop running: "If you're a rider at
  the west sign, the bridge is passable now. Come in."

### Ending B — Homestead

- **Condition:** A producing garden plot (tier 2 Timber or better), walls at
  Block (tier 3) or better, and 3 survivors at the base.
- **What happens:** The Courier stays. The beacon stays lit as a lighthouse.
  The town is theirs to mend.
- **Epilogue by choice:**
  - C1-A / C3-A: gates close at dusk under the Remnant's list; the first
    ration card is printed with the Courier's name on it.
  - C1-C / C3-B: gates stay open. The first market opens at Diamond Field.
    Etta Cole's people come up from the lake to trade water.
  - C3-C: Juno moves the radio down from the roof to the base. The first
    school bell rings for nine kids.
  - C2-B: Tandy's crew joins the first wall raise.
- **Closing radio line:** Juno reads the weather, then reads the names of
  everyone who made it.

If neither condition is met at dawn, neither ending is offered. Day 10 never
ends the run: the homestead card shows and free roam continues (F7 D2). There
is no overrun game over.

## 9. Delivery inside the free-roam sandbox

The story never takes the controls away. No cutscene, no forced camera, no
locked gate that is not a real gate, no menu that steals a run.

**Channels**

| Channel | Shape | Where it shows | Controls |
|---|---|---|---|
| Radio | 2 lines max. Speaker name and a synth chirp. | Small ink banner in the top safe area. Auto-dismiss 6 s. Tap to dismiss. Replay in Notes. | None. Receive-only. |
| Note | 1 line on pickup, 3–5 short lines in Notes. | Loot-search result card, then the Notes tab. | Player taps once to read. |
| Dawn report | 1–2 story lines added to the existing report. | Existing dawn card. | Tap to dismiss. |
| World mark | One short line on a sign or a board ("SEALED", "OPEN", "TURN BACK", toll mark). | On the object in the world. | Read by arriving. |
| Person | One line of want, repeated on tap. | Small speech card near the NPC. | Tap Use once. No camera move. |

**Rules**

- **Short beats.** A beat is one radio line or one note, never both in a row.
  Two beats per day window at most. No beat fires during a night wave or while
  the build panel is open.
- **No lock.** Triggers are arrival in a POI radius, dawn, or the end of the
  previous beat. Ignoring a beat does nothing bad. The story resolves at night
  10 with the default flags (list unsigned, toll refused, mast kept for Juno,
  cell carried by the player's list).
- **Missions change the world.** Every flag writes `flags.story` in the
  survival profile and maps to visible world state (section 7). The player
  sees a gate, a person or a wave change, not a quest log number.
- **One goal line.** The HUD goal strip shows one line of at most 70
  characters, the same way the objective chain works today (sign → strip →
  hall). The story never sets a route, only a place name.
- **Free Skate and the 2:00 run never see the story.** No triggers outside
  survival mode.
- **Pause and recap.** Pause shows a one-screen "Story so far" (three lines,
  the three choices already made). No separate journal system.
- **Data shape.** Each beat is a plain record: `id`, `dayMin`, `dayMax`,
  `place` (POI id), `trigger` (`poi:entered` / `dawn` / `flag`),
  `radio` (`[{speaker, lines}]`), `note`, `choice`, `sets` (flags),
  `world` (list of changes). Workers read it from `data/game/story.json` and
  write flags to the existing profile. No code shape is fixed here.

**UI fit (phone first, 390×844)**

- Story cards sit above the thumb zone and never over the Use/Bag pads. The
  existing safe-area inset applies. Tap targets are 44 px or more.
- The weapon strip stays as shipped (three slots, ammo count). Story beats
  never add a fourth slot or hide the weapon UI.
- Choice cards are comic panels: 2 or 3 panels side by side, one line each,
  plus a "not now" tap-out. They pause nothing and close on a tap anywhere.
- Text contrast is 4.5:1 or better on the paper card. No colour-only signal
  for a choice: each option has a word label and an icon.
- Look: torn-paper card, 2–3 px ink border, warm paper fill, rust and ochre
  accents. Existing UI font, heavier weight. No new font files, no new
  textures, no brand marks.

**Audio (optional synth only)**

- Radio: a 3-note chirp and a short static tail. Choice: one low thud. Note
  pickup: a dry paper tick. Each named character gets a 2–3 note motif
  (Mara low and even, Willa fast and rising, Juno thin and high).
- All cues go to the existing SFX bus. No new loops, no voice files, no
  downloads. Audio failure is silent and never blocks a card.

## 10. Tone and sample lines

Dry local humour. Short sentences. The town talks like people who have known
each other too long.

- **Ch1 radio, Juno:** "If you're the rider at the west sign, don't answer.
  Just listen. They're counting heads at Town Hall."
- **Ch2 radio, Remnant bulletin:** "The seal holds. The list closes at dawn
  on Day 5. If your name is on it, you're inside. If it isn't, you're not."
- **Ch3, Mara:** "I'm not throwing anyone out. I'm writing down who's
  already in. There's a difference, and I'd like to keep it."
- **Ch5, Tandy:** "We want fuel, not bodies. Bodies are heavy and they don't
  burn clean."
- **Ch6, Juno:** "I said I had people up here. I have a radio. It's close."

## 11. Open questions for the owner

1. Is the Old Gym the mast site (lore says the school, `pois.json` calls it
   The Old Gym)? This doc says yes.
2. Does the story stay in one 10-day run, or reopen after an ending (New
   Game+ with different flags)? This doc assumes one run per save.
3. Should C4 (night 9) stay a hard either/or, or soften to "damage you can
   repair"? This doc keeps the hard choice so the crisis lands.
