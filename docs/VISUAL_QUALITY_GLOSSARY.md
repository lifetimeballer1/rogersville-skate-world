# Visual quality glossary and target

This is the shared language for the visual-quality pass. It is a working
document, not a graphics textbook. Each term has a short meaning and, where it
matters, a note on how we use it in Rogersville Skate World.

## Our visual target

**Sun-bleached small-town Alabama, readable at speed, warm and friendly.**

We are not making a photoreal game. We want a **stylized realism** look:

1. **Warm afternoon light, cool sky fill.** The sun is warm; shadows are cool
   and soft, not black.
2. **Grounded objects.** People, cars, signs and props need contact shadows and
   small ambient-occlusion darkening so they do not float.
3. **Hazy distance.** Fog and atmospheric perspective separate near, middle and
   far layers. The horizon must never be a hard line.
4. **Clean silhouettes.** Low-poly forms stay readable. Details support the
   shape; they do not add noise.
5. **A filmic final image.** Gentle bloom on bright signs and sky, a soft
   vignette, restrained grain, and a warm/cool color grade. No heavy effects
   that hide the road or the player.

**Performance rule:** the game must stay playable on a mid-range phone. Every
effect has an off switch or a lower-quality step. The existing auto-quality
governor is the safety net.

## Terms we will use

### 1. Core rendering

| Term | Meaning | Use here |
|---|---|---|
| Rasterization | Draws triangles into pixels. Fast and predictable. It does not naturally compute bounced light. | The base renderer. Keep it. |
| Ray tracing | Casts rays from the camera into the scene to find surfaces, shadows, reflections and some indirect light. | Reference only. We approximate its look; we do not add a ray-tracing renderer. |
| Path tracing | Casts many random rays per pixel and averages them. It simulates full light transport, including many bounces. It is noisy until denoised. | Reference only. Too expensive for this WebGL game. |
| Ray marching | Steps along a ray through a volume or signed-distance field. Used for fog, clouds and some effects. | Optional for sky/cloud shaders. |
| Global illumination (GI) | All light in a scene: direct light plus light bounced off other surfaces. | We fake GI with sky/ground hemisphere light, a warm bounce fill and contact shadows. |
| Direct lighting | Light that goes straight from a light source to a surface. | Sun, lamps, vehicle lights. |
| Indirect lighting | Light that reaches a surface after bouncing off something else. | Fake with hemisphere light, fill lights and ambient color. |
| Baked lighting | Lighting computed before the game runs and stored in lightmaps or probes. Cheap at runtime, static. | Good for buildings if we ever add a bake. Not required now. |
| Real-time GI | GI computed while the game runs. Expensive and often noisy. | Avoid. Use approximations. |
| Hybrid rendering | Rasterization for the main image plus ray tracing for selected effects. | Not available here. |
| Rendering equation | The formal equation for how light leaves a surface in all directions. | Background concept only. |
| BRDF | Bidirectional Reflectance Distribution Function: a function that describes how a surface reflects light. | PBR materials use a BRDF. We tune roughness and metalness, not the math. |
| Monte Carlo | A method that uses random samples and averages them to estimate a result. | Path tracing and some AO use it. We avoid per-frame noise. |
| Denoising | Removes noise from a sampled image, often with temporal or spatial filters. | Not needed unless we add ray-traced effects. |
| Forward rendering | Draws each object once with all lights that affect it. | Three.js default. Fine for our light count. |
| Deferred rendering | Stores surface data in a G-buffer, then lights the screen. Many lights become cheaper; transparency is harder. | Not needed. |
| Visibility buffer | Stores object/triangle IDs, then shades visible pixels later. | Not needed. |
| Draw call | One command from the CPU to the GPU to draw something. Too many draw calls cost CPU time. | Merge static geometry and use instancing. |
| Overdraw | Drawing the same pixel more than once, often from transparent layers. It costs fill rate. | Keep transparent foliage, particles and UI layers thin. |
| Fill rate | How many pixels the GPU can write per second. Large transparent surfaces and post effects use it. | Watch full-screen passes and big transparent quads. |
| Z-buffer / depth buffer | Stores the nearest depth per pixel so hidden surfaces can be rejected. | Standard. Keep depth precision healthy. |
| Depth prepass | Renders depth first, then shades only visible pixels. | Optional; not needed for this scene. |
| Frustum culling | Skips objects outside the camera view. | Three.js does this per object. |
| Occlusion culling | Skips objects hidden behind other objects. | Not built in. Use fog and distance limits instead. |
| LOD | Level of detail: swap high-detail meshes for simpler ones at distance. | Use for distant props and foliage if needed. |
| Impostor | A flat billboard that replaces a complex 3D object at distance. | Good for distant trees. |
| Batching | Combines many objects into fewer draw calls. | Static world geometry is already merged. |
| Instancing | Draws many copies of one mesh with one draw call. | Use for grass, flowers, rocks and repeated props. |
| GPU instancing | Instancing handled by the GPU. | Three.js `InstancedMesh`. |
| Texture atlas | Packs many textures into one image to reduce texture switches. | The world already uses trim atlases. |
| Trim sheet | One texture sheet reused on many modular pieces. | Existing building atlas. |
| Texel density | How many texture pixels cover a given surface area. | Keep consistent so details do not look blurry or noisy. |
| Mipmap | Smaller prefiltered copies of a texture for distant views. | Keep on. |
| Anisotropic filtering | Improves texture sharpness at oblique angles, such as roads. | Keep on for road and ground textures. |

### 2. Lighting and shadows

| Term | Meaning | Use here |
|---|---|---|
| Key light | The main light that defines form and direction. | The sun. |
| Fill light | A softer light that lifts shadow detail. | A cool sky fill from the opposite side. |
| Rim light | A light from behind that outlines a subject. | Subtle rim on characters and cars. |
| Three-point lighting | Key, fill and rim/back light. | Use as a mental model for characters. |
| Ambient light | Directionless light that fills the scene. | Hemisphere light, not a flat white ambient. |
| Hemisphere light | A sky color from above and a ground color from below. | Main ambient fill. Warm ground bounce, cool sky. |
| Directional light | Parallel light from a very distant source. | Sun and moon. |
| Point light | Light from one point in all directions. | Lamps, small local glows. |
| Spot light | A cone of light. | Street lamps, headlights if needed. |
| Area light | A light with a physical size, giving soft shadows and highlights. | Reference only; expensive in WebGL. |
| Light probe | A sample of incoming light at a point, used for ambient or reflections. | Could add for key locations; not required. |
| Image-based lighting (IBL) | Uses an image (often an HDRI) as the environment light and reflection source. | A cheap procedural sky probe can improve materials. |
| HDRI | High Dynamic Range Image: an image with a very wide brightness range. | Reference for sky/lighting; no external asset needed. |
| PMREM | Prefiltered mipmapped radiance environment map. Three.js uses it to make rough reflections from an environment. | Use if we add a scene environment. |
| Lightmap | A texture that stores baked light on a surface. | Optional future bake. |
| GI probe | A probe that stores bounced light for dynamic objects. | Optional. |
| DDGI | Dynamic diffuse global illumination using a grid of probes. | Too complex for this pass. |
| Ambient occlusion (AO) | Darkens places where ambient light is blocked: corners, crevices, contacts. It is not a cast shadow. | Add subtle AO at building bases and under props. |
| SSAO | Screen-space ambient occlusion. Estimates AO from the depth buffer. Cheap, but only uses visible geometry. | Optional low-cost pass. |
| GTAO | Ground-truth ambient occlusion: a higher-quality screen-space AO. | Optional if performance allows. |
| HBAO | Horizon-based ambient occlusion. Another screen-space AO variant. | Reference only. |
| Contact shadow | A short, soft shadow where an object meets the ground. It grounds the object even when the main shadow map is coarse. | Use on player, pedestrians, cars and props. |
| Capsule shadow | A cheap shadow shaped like a capsule, often used for characters. | Alternative to contact shadow. |
| Shadow map | A depth image rendered from the light's point of view. | Sun shadow. |
| PCF | Percentage-closer filtering: averages several shadow-map samples to soften edges. | Current soft shadow filter. |
| PCSS | Percentage-closer soft shadows: shadow softness grows with distance from the caster. | Reference; not built in. |
| Cascaded shadow maps (CSM) | Several shadow maps at different distances for a large view. | Could improve near/far shadow quality. |
| VSM | Variance shadow maps: store depth moments and blur them. | Reference only. |
| Shadow bias | A depth offset that stops shadow acne. Too much causes peter-panning. | Tune carefully. |
| Shadow acne | Self-shadowing stripes caused by depth precision. | Fix with bias/normal bias. |
| Peter-panning | A shadow that detaches from its object because the bias is too large. | Avoid. |
| Contact hardening | A shadow is sharp near the contact and softer farther away. | Desired look; approximate with contact shadows. |
| Volumetric lighting | Light scattering through fog, dust or smoke. | Add subtle light shafts near the sun or lamps. |
| God rays | Visible shafts of light through openings or haze. | Use sparingly; they are a mood effect. |
| Caustics | Focused light patterns from refraction, such as water ripples on a wall. | Optional water detail. |
| Subsurface scattering (SSS) | Light enters a material, scatters, and exits at another point. Skin, wax, leaves. | Subtle skin/leaf warmth; no expensive SSS. |
| Transmission | Light passes through a material, such as glass. | Windows and bottles. |
| Emissive | A material that emits its own light. | Signs, lamps, tail lights. |

### 3. Materials and textures

| Term | Meaning | Use here |
|---|---|---|
| PBR | Physically based rendering: a material model that follows energy conservation and measured surface behavior. | The base for buildings, vehicles and characters. |
| Metallic-roughness | PBR workflow with a base color, metalness and roughness map. | glTF standard. |
| Albedo / base color | The surface color before lighting. | Building paint, clothing, vehicle paint. |
| Normal map | A texture that fakes small surface bumps by changing the shading normal. | Use for brick, siding and asphalt if available. |
| Roughness | How blurry a reflection is. Low = shiny, high = matte. | Roads matte, chrome shiny, painted metal semi-gloss. |
| Metalness | Whether a surface behaves like a metal. Metals tint reflections; non-metals do not. | Chrome and vehicle trim high; wood and concrete zero. |
| AO map | A baked texture that darkens crevices. | Optional for buildings. |
| Height map | A grayscale map used for displacement or parallax. | Optional for brick and ground. |
| Displacement | Moves vertices to create real surface relief. | Too expensive for the whole town. |
| Parallax occlusion mapping (POM) | Fakes depth in a flat surface by shifting texture coordinates. | Optional for brick. |
| Emissive map | A texture that controls which parts glow. | Signs and lamps. |
| Alpha test | Cuts pixels fully on or off. Cheap, hard edges. | Foliage cards, chain-link fences. |
| Alpha blend | Mixes transparent pixels. Soft edges, needs sorting. | Glass, soft particles. |
| Alpha-to-coverage | Uses alpha to decide sample coverage, giving softer cutouts with MSAA. | Optional foliage improvement. |
| Mipmap | Prefiltered smaller texture versions. | Keep on. |
| Texture filtering | How texels are sampled: nearest, bilinear, trilinear. | Bilinear/trilinear for most surfaces. |
| Anisotropic filtering | Sharpens textures at grazing angles. | Roads and ground. |
| Tiling | Repeating a texture across a surface. | Walls, roads, grass. |
| Triplanar mapping | Projects a texture from three axes, useful on rocks and terrain. | Optional for rocks. |
| Decal | A texture projected onto a surface: posters, stains, road marks. | Signs, graffiti, road wear. |
| Detail map | A small high-frequency texture layered over a base texture. | Asphalt grain, fabric weave. |
| Macro variation | Large-scale color variation that breaks up tiling. | Grass and road patches. |
| Vertex color | Color stored per vertex. | Cheap variation on merged geometry. |
| Lightmap UV | A second UV set used for baked lighting. | Only if we bake. |
| sRGB | The standard display color space. | Textures and final output. |
| Linear color | Light math happens in linear space. | Renderer color management. |
| Texture compression | Shrinks textures on the GPU (BCn, ASTC, ETC). | Not needed for this small asset set. |

### 4. Reflections and transparency

| Term | Meaning | Use here |
|---|---|---|
| Cubemap | Six images forming a 360-degree environment. | Cheap reflections for cars and glass. |
| Reflection probe | A captured environment used for local reflections. | Optional for storefronts. |
| Planar reflection | Renders the scene mirrored across a plane, such as water. | Expensive; use a simple water shader instead. |
| Screen-space reflections (SSR) | Reuses the visible frame to fake reflections. Only reflects what is on screen. | Optional for wet roads. |
| SSGI | Screen-space global illumination: uses the visible frame to approximate bounce light. | Optional; can add color bleed. |
| Refraction | Light bends when it passes through a material. | Glass, water. |
| Dispersion | Different colors bend by different amounts, creating rainbow edges. | Very subtle on glass; optional. |
| Clearcoat | A thin shiny layer over a base material, like car paint. | Vehicles. |
| Sheen | Soft fabric-like reflection at grazing angles. | Clothing. |
| Iridescence | Color shifts with viewing angle, like soap bubbles. | Optional accent. |
| Anisotropy | Directional highlights, like brushed metal or hair. | Optional for metal. |
| Order-independent transparency (OIT) | Draws transparent surfaces without sorting artifacts. | Not needed; keep transparency simple. |
| Dithered transparency | Uses a pixel pattern instead of blending. Avoids sorting, adds noise. | Optional for foliage. |

### 5. Post-processing and color

| Term | Meaning | Use here |
|---|---|---|
| HDR | High dynamic range: brightness values above 1.0 are kept before display. | Needed for good bloom and tone mapping. |
| Tone mapping | Maps HDR brightness into the display range. | ACES now; consider AgX or a gentler curve. |
| ACES | A filmic tone-mapping curve. Warm highlights, strong contrast. | Current renderer setting. |
| AgX | A newer tone-mapping curve with softer highlight rolloff and more natural color. | Candidate for a softer look. |
| Reinhard | A simple tone-mapping curve. Can look flat. | Reference only. |
| Exposure | Overall image brightness before tone mapping. | Tied to time of day. |
| Bloom | Glow around very bright pixels. | Signs, sun, lamps, tail lights. |
| Halation | A warm red-orange glow around bright highlights, like film. | Very subtle. |
| Lens flare | Optical artifacts from a bright light in the lens. | Sun only, low intensity. |
| Anamorphic flare | A horizontal streak from an anamorphic lens. | Avoid; wrong style. |
| Vignette | Darkening toward the image edges. | Soft, low intensity. |
| Chromatic aberration | Color fringing at the edges. | Very subtle or off; can look cheap. |
| Film grain | Fine noise that adds texture. | Very subtle, animated. |
| Color grading | Final color and contrast adjustment. | Warm highlights, cool shadows, gentle saturation. |
| LUT | Lookup table: a saved color transform. | Optional; shader math is enough. |
| Lift/gamma/gain | Color grading controls for shadows, midtones and highlights. | Use in the final grade. |
| White balance | Makes whites neutral or shifts the image warm/cool. | Warm afternoon. |
| Saturation | Color intensity. | Boost signs and sky; keep skin natural. |
| Contrast | Difference between dark and light. | Medium; do not crush shadows. |
| Depth of field (DOF) | Blurs objects outside the focus distance. | Photo mode only; not gameplay. |
| Bokeh | The shape of out-of-focus highlights. | Photo mode. |
| Motion blur | Blurs fast movement. | Optional, very low; can hurt readability. |
| Anti-aliasing (AA) | Smooths jagged edges. | MSAA now; add FXAA/SMAA if needed. |
| MSAA | Multisample AA: samples geometry edges. Good quality, higher cost. | Current. |
| SSAA | Supersampling: render larger, then downscale. Expensive. | Optional photo mode. |
| FXAA | Fast approximate AA: a post filter. Cheap, slightly soft. | Fallback for low-end devices. |
| SMAA | Subpixel morphological AA: better than FXAA, still cheap. | Good candidate. |
| TAA | Temporal AA: blends past frames using motion vectors. Good quality, can ghost. | Avoid unless we add motion vectors. |
| TAAU | Temporal AA upscaling: renders lower resolution and reconstructs. | Optional performance path. |
| DLSS / FSR / XeSS | GPU upscalers from NVIDIA / AMD / Intel. | Not available in this WebGL build. |
| Sharpening | Restores edge detail after AA or upscaling. | Light amount. |
| Dithering | Adds noise to hide color banding. | Use in sky gradients and post. |
| Color banding | Visible steps in a smooth gradient. | Fix with dithering. |
| Resolution scale | Renders at a lower resolution and upscales. | Existing governor. |
| Frame generation | Creates extra frames between real frames. | Not applicable. |

### 6. Stylized and non-photorealistic rendering

| Term | Meaning | Use here |
|---|---|---|
| Stylized rendering | Deliberately simplifies or exaggerates reality for a look or readability. | Our overall approach. |
| Non-photorealistic rendering (NPR) | Rendering that does not aim for physical realism. | Reference for toon/outline options. |
| Cel shading | Quantizes lighting into a few bands, like a cartoon. | Too strong for the whole game; maybe subtle ramp. |
| Toon ramp | A gradient texture or math curve that controls cel bands. | Optional for characters. |
| Outline | A line around an object, often an inverted hull or edge filter. | Optional for characters; keep thin. |
| Inverted hull | Draws a slightly larger back-facing copy of a mesh to make an outline. | Cheap outline method. |
| Rim light | A bright edge from a back light. | Use on characters and cars. |
| Flat shading | One normal per face, giving faceted surfaces. | Good for low-poly props. |
| Low-poly | A style with few triangles and simple shapes. | The world's base style. |
| Faceted | Visible flat faces. | Rocks, roofs, some props. |
| Hand-painted | Textures painted by an artist rather than photographed. | Reference for signs and murals. |
| Painterly | A look like a painting: visible brush strokes, softened detail. | Sky/cloud reference. |
| Watercolor | Soft washes and paper texture. | Not our target. |
| Ink / hatching | Line work and cross-hatching for shading. | Not our target. |
| Halftone | Dot patterns used in print. | UI accent only, if any. |
| Posterize | Reduces the number of color levels. | Avoid on the main image. |
| Pixel art | Low-resolution art with deliberate pixels. | Not our target. |
| Voxel | Art made of cubes. | Not our target. |
| Isometric | A parallel projection with no perspective. | Not our camera. |
| 2.5D | 2D sprites in a 3D world, or 3D with a fixed view. | Not our target. |
| Billboard | A flat image that always faces the camera. | Clouds, distant trees, particles. |
| Sprite | A 2D image used in a 3D scene or UI. | Particles, icons. |
| Gradient map | Maps grayscale values to a color ramp. | Optional color grade. |
| Matcap | A material captured as a sphere image, used for quick stylized shading. | Not for the main world. |
| Stylized realism | Realistic proportions and light behavior with simplified shapes and colors. | **Our target.** |

### 7. Environment and atmosphere

| Term | Meaning | Use here |
|---|---|---|
| Skybox | A large box or sphere around the scene with a sky image. | Current sky sphere. |
| Procedural sky | A sky generated by a shader or math, not a photo. | Better gradients, sun disk and clouds. |
| Atmospheric scattering | Light scatters in the atmosphere, making the sky blue and the horizon hazy. | Approximate with a gradient and fog. |
| Rayleigh scattering | Scattering by small molecules; makes the sky blue. | Sky color reference. |
| Mie scattering | Scattering by larger particles; makes haze and sun glow. | Horizon glow and sun halo. |
| Height fog | Fog that is thicker near the ground. | Morning/evening mood. |
| Distance fog | Fog that increases with distance. | Current `THREE.Fog`. |
| Volumetric fog | Fog that scatters light in 3D, producing shafts. | Optional light shafts. |
| Cloud | A volume or billboard layer in the sky. | Add soft low-poly clouds. |
| Sun disk | The visible sun in the sky. | Add a soft disk and glow. |
| Moon | The visible moon at night. | Add a simple moon. |
| Stars | Points of light in the night sky. | Add at night. |
| Time of day | A set of lighting presets for dawn, noon, golden hour, dusk and night. | Existing T key. |
| Golden hour | Low, warm sun with long shadows. | Best-looking preset; make it the hero. |
| Blue hour | Cool twilight after sunset. | Dusk preset. |
| Wetness | Darkened, shinier surfaces after rain. | Optional road shader. |
| Puddle | A flat reflective water patch. | Optional; simple dark shiny decals. |
| Rain | Falling water particles. | Optional weather. |
| Snow | Falling snow particles. | Not our setting. |
| Dust motes | Small floating particles in light. | Subtle near sunbeams. |
| Wind | Movement of foliage and cloth. | Subtle grass/tree sway. |
| Foliage sway | Vertex or shader animation of leaves/grass. | Optional; keep cheap. |
| Impostor | A billboard replacement for distant vegetation. | Distant trees. |

### 8. Characters and animation

| Term | Meaning | Use here |
|---|---|---|
| Skeletal animation | Moves a mesh with a hierarchy of bones. | Player and pedestrians. |
| Skinning | Assigns vertex weights to bones. | GLB characters. |
| GPU skinning | Skinning done on the GPU. | Three.js default. |
| Blend tree | Blends several animations by speed or state. | Walk/idle/run transitions. |
| Crossfade | Fades one animation into another. | Current clip changes. |
| Additive animation | Layers a motion on top of a base clip. | Breathing, look, wave overlay. |
| State machine | Rules for which animation state is active. | Idle/walk/emote. |
| Root motion | Animation moves the character's root. | We use in-place clips and code movement. |
| In-place animation | The clip stays at the origin; code moves the character. | Current. |
| Locomotion | The movement animation set: idle, walk, run, turn. | Player and pedestrians. |
| Turn-in-place | Rotates the character without moving the feet far. | On-foot mode. |
| Foot planting | Keeps feet from sliding by matching animation to ground speed. | Improve walk cycle. |
| Foot IK | Inverse kinematics adjusts legs to the ground. | Optional; expensive. |
| Look-at | Rotates the head/eyes toward a target. | Social interactions. |
| IK | Inverse kinematics: solves joint angles to reach a target. | Optional for hands/feet. |
| Secondary motion | Follow-through in hair, clothes or accessories. | Subtle watch/hoodie movement. |
| Squash and stretch | Exaggerates deformation for weight and impact. | Tricks and landings. |
| Anticipation | A small wind-up before an action. | Ollie, wave. |
| Follow-through | Motion continues after the main action. | Landing, wave. |
| Ragdoll | Physics-driven limp body. | Bail animation option. |
| Cloth | Simulated fabric. | Too expensive; fake with bones. |
| Morph target | A stored shape blend, often for faces. | Blinking, expressions. |
| Lip sync | Matches mouth shapes to speech. | Not needed. |
| Facial animation | Movement of face bones or blendshapes. | Blinks, look, small smiles. |
| Contact shadow | A soft shadow under the character. | Already added. |
| Rim light | Edge light that separates the character from the background. | Add to character materials. |
| Outline | A line around the character. | Optional thin outline. |

### 9. Composition and readability

| Term | Meaning | Use here |
|---|---|---|
| Value structure | The pattern of light and dark shapes. | Keep the road and player readable. |
| Color script | A plan for color and mood across a sequence. | Warm day, cool dusk, blue night. |
| Palette | The limited set of colors used. | Sun-bleached warm neutrals, teal shadows, sign accents. |
| Warm/cool contrast | Warm light against cool shadow. | Main lighting idea. |
| Complementary colors | Opposite colors that make each other pop. | Orange signs against blue sky. |
| Atmospheric perspective | Distant objects lose contrast and shift toward the sky color. | Fog and haze. |
| Silhouette | The outline of a shape. | Player, cars, buildings. |
| Focal point | The place the eye goes first. | Player and road ahead. |
| Leading lines | Lines that guide the eye. | Road edges, power lines, sidewalks. |
| Rule of thirds | Placing important elements off-center. | Camera framing. |
| Negative space | Empty area that gives the eye rest. | Sky and road. |
| Detail hierarchy | Important things get more detail; background gets less. | Player > near props > distant town. |
| Visual noise | Too many small details competing. | Avoid clutter near the road. |
| Readability | How easily the player sees what matters. | Gameplay clarity is more important than realism. |
| Gameplay clarity | Visual design that helps the player understand the game. | Keep the road, obstacles and UI clear. |
| Affordance | A visual cue that shows what can be used. | Ledges, rails, interact prompts. |
| Color coding | Using color to identify categories. | Signs, objectives, survival loot. |
| Diegetic UI | UI that exists inside the game world. | Signs, in-world markers. |
| Motion design | How UI and camera move. | Smooth transitions, no jarring cuts. |
| Easing | Acceleration and deceleration of motion. | Camera and UI. |
| Camera shake | Small camera movement for impact. | Landings, bails. |
| Field of view (FOV) | How wide the camera sees. | Speed FOV. |
| Depth cue | A signal that shows distance. | Fog, shadows, size, overlap. |
| Landmark | A recognizable object used for navigation. | Water tower, downtown block. |
| Wayfinding | How the player finds their way. | Minimap, landmarks, road layout. |

### 10. Performance and quality

| Term | Meaning | Use here |
|---|---|---|
| Frame time | Time to produce one frame. 16.7 ms = 60 fps. | Main budget. |
| GPU bound | The GPU is the bottleneck. | Fill rate, shadows, post FX. |
| CPU bound | The CPU is the bottleneck. | Draw calls, physics, JS. |
| Draw call | One draw command. | Merge and instance. |
| Triangle count | Number of triangles submitted. | Keep the world budget. |
| Overdraw | Repeated pixel writes. | Transparent layers and post FX. |
| Shader complexity | How much work each pixel/vertex does. | Keep custom shaders small. |
| Texture memory | GPU memory used by textures. | Use atlases and compression. |
| Bandwidth | How fast data moves to the GPU. | Large textures and render targets cost bandwidth. |
| Shadow map cost | Rendering the scene from the light's view. | Limit shadow distance and resolution. |
| Post FX cost | Full-screen passes after the scene. | Each pass is a full-screen draw. |
| Resolution scale | Render resolution multiplier. | Existing governor. |
| Dynamic resolution | Changes resolution at runtime to hold frame rate. | Could add later. |
| Quality governor | Automatic quality reduction when fps drops. | Existing. Extend it for new effects. |
| Profiling | Measuring where time goes. | Use browser performance tools. |
| Benchmark scene | A fixed scene used to compare performance. | Use the spawn view. |
| Budget | A planned limit for cost. | Set per-effect budgets. |
| LOD | Level of detail. | Distant props. |
| Culling | Skipping invisible objects. | Frustum culling. |
| Batching | Combining draws. | Static world. |
| Instancing | One mesh, many copies. | Grass, flowers, props. |
| Streaming | Loading data as needed. | Not needed for this small town. |
| Compression | Shrinking assets. | Textures, geometry. |
| Latency | Delay between input and response. | Keep controls responsive. |
| Motion sickness | Discomfort from camera motion. | Keep FOV and shake gentle. |
| Accessibility | Making the game usable by more people. | Contrast, readable UI, reduced motion. |

## What we will add in this pass

These are the techniques that fit our target and budget:

1. **Procedural sky and atmosphere.** A gradient sky with a sun disk, soft
   clouds, horizon haze and stars at night. This replaces the flat sky texture.
2. **Better lighting.** A warm sun, a cool sky fill, a warm ground bounce and
   softer, better-tuned shadows. Contact shadows stay.
3. **A light post-processing chain.** Bloom for bright signs and sky, a gentle
   warm/cool grade, a soft vignette, subtle grain and dithering. It must have a
   low-quality and off path.
4. **Character rim light and material polish.** A subtle edge light, better
   faces, cleaner clothing accents and grounded feet.
5. **Street-level detail.** Instanced grass, flowers, rocks, lamps, bins,
   benches, mailboxes and signs. Visual only; no new collision.
6. **UI and title polish.** Better contrast, a calmer title panel, clearer HUD
   hierarchy and a cinematic frame that does not hide the game.
7. **Camera framing.** A slightly lower, more cinematic chase camera with a
   gentle intro move and better look-ahead. Keep the existing controls.
8. **Quality scaling.** New effects must step down with the existing governor.

## What we will not add

- Hardware ray tracing or path tracing. The WebGL renderer cannot do it at a
  playable frame rate.
- Real-time GI with probes or voxels. Too complex for this pass.
- Heavy motion blur, chromatic aberration, strong lens flares or strong film
  grain. They hurt readability.
- New collision, new gameplay systems or new external assets.
- A photoreal look. The target is stylized realism.

## Sources used

- Unreal Engine, "What is real-time ray tracing?":
  https://www.unrealengine.com/en-US/explainers/ray-tracing/what-is-real-time-ray-tracing
- NVIDIA Developer, "Ray Tracing":
  https://developer.nvidia.com/discover/ray-tracing
- NVIDIA Blog, "What Is Direct and Indirect Lighting?":
  https://blogs.nvidia.com/blog/2022/08/04/direct-indirect-lighting
- IEEE Technology Navigator, "Rendering (computer graphics)":
  http://technav.ieee.org/topic/rendering-computer-graphics
- Khronos Group, "PBR - Physically Based Rendering in glTF":
  https://www.khronos.org/gltf/pbr
- Epic Games, "Post Process Effects in Unreal Engine":
  https://dev.epicgames.com/documentation/unreal-engine/post-process-effects-in-unreal-engine
- Epic Games, "Contact Shadows":
  https://dev.epicgames.com/documentation/unreal-engine/contact-shadows-in-unreal-engine
- PlayCanvas, "Shadows":
  https://developer.playcanvas.com/en/user-manual/graphics/lighting/shadows/
- "A Survey of Temporal Antialiasing Techniques":
  http://behindthepixels.io/assets/files/TemporalAA.pdf
- three.js manual, "Post Processing":
  https://threejs.org/manual/pages/post-processing.html
- three.js docs, "SMAAPass":
  https://threejs.org/docs/pages/SMAAPass.html
- Wikipedia, "Glossary of computer graphics":
  https://en.wikipedia.org/wiki/Glossary_of_computer_graphics
- Game Developer, "How To Make Low Poly Look Good":
  https://www.gamedeveloper.com/design/how-to-make-low-poly-look-good
- Riot Games Technology, "VALORANT Shaders and Gameplay Clarity":
  https://technology.riotgames.com/news/valorant-shaders-and-gameplay-clarity
