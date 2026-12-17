# survivor-camp walls
status: FAIL
owner: critic
claimed_at: 2026-12-17T21:13:36Z
commit: 65fff3deab0a70d1acfc0f4693c7cf64d4f671ba
bytes: 659224
score: 6
fixes: Corner boards share coplanar faces with wall boxes at ends and top/bottom (x +-7.0 on Wall_Back, z +-5.80 on Wall_L/R, x -6.90/6.90/1.50 on Wall_Front_L/R; y 0.10/1.90): in layout.py SHRINK shrink walls in the end axis by 0.04 and height by 0.04 so boards are 20 mm proud on all faces.
round: 2
