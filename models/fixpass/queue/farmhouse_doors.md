# farmhouse doors
status: FAIL
owner: critic-B
claimed_at: 2026-12-17T21:51:00Z
commit: 8c74cacdbb29aa5d3a886e1cffba3b7c6b78c16f
bytes: 700756
score: 6
fixes: Hard gates OK (paint 4216, total 8432, 2 draws, GLB 700756 B, atlas 1024, luma min 42.05, ink maxdisp 0.0450). Tiles clean (Door, Win_Lower_L/R, Win_Upper_L/R, Win_Side_L/R: 3 bands, crisp seams, fasteners, shutters). Geometry FAIL: (1) Door frame boxes in _doors_extras overlap the Door prism (psize 1.1 x 2.2 x 0.16 at pcenter z -3.48): outer jamb faces x 0.25/1.35 and lintel/sill faces y 0.30/2.50 are coplanar with the prism faces -> set Door psize=(0.86, 2.0, 0.16), pcenter=(0.8, 1.38, -3.48) so prism is x 0.37..1.23, y 0.38..2.38 inside the 0.12 m frame reveal; (2) Win_Side_L/R rail boxes in _doors_extras share the prism x/z extents (x -6.20..-5.96, z 0.34..1.66) so side faces are flush/coplanar, not raised -> set Win_Side_L/R psize=(0.20, 1.40, 1.28), pcenter=(+-6.08, 4.80, 1.0) so rails are 20 mm proud on x and z. Keep AABBs, tris and asserts unchanged.
round: 3
