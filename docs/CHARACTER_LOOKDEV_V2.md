# No Origin: character look development v2
Date: 3 January 2027 AEDT. Proposed direction and acceptance brief, not an implemented art pass.
Audited main: 8bcbd9340feb494ea37c51629737cfa8cce4739a (five commits after the consolidated baseline). 
Companion to [ART_BIBLE.md](ART_BIBLE.md), [VISUAL_QUALITY_ROADMAP.md](VISUAL_QUALITY_ROADMAP.md), and [ROADMAP.md](ROADMAP.md). This document supersedes the earlier character-proportion and surface-detail assumptions **if approved**; all new numerical targets are starting art-test ranges, not engine limits.

## 1. The target already exists

![Original village concept](../assets/visual-dev/bloodshot-v1/reference/village-concept.png)
![Original dungeon concept](../assets/visual-dev/bloodshot-v1/reference/dungeon-concept.png)

These are our original AI-assisted Jan 1 concept boards, **not render captures or source-game assets**. The small hooded traveller in the village is the strongest target. A compact dark hood and cloak, silver fringe, simple warm reddish scarf trailing behind, little satchel and luminous lantern read immediately at play distance. The dungeon repeats the identity across four different scenes. The portrait tells us just enough about the face. It is neither realistic anatomy nor a close-up fighting-game character.

**Recommended direction: illustrated storybook anime, in real-time 3D.** A dark fantasy adventure drawn in ink and painted colour; clear silhouettes, broad deliberate shadow shapes, roomy handmade cloth, muted earths, warm fire and deep cool stone. Borrow rendering techniques and production processes from published games, never their assets, silhouettes, costume designs or characters.

Do not conflate:
- anime facial features + PBR gloss + edge detection (what we have);
- clean illustrated stylized 3D (the target);
- literal 2D fighter-style limited animation or high-budget photoreal rendering (not our goal).

## 2. Diagnosis of today's screenshots and source

| Area | Observed in screenshots | Likely cause / inspected source |
|---|---|---|
| Body | Tall, thin torso/legs and broad regular shoulders; tiny stiff hands. Figurine feeling. | `tools/courier.py` explicitly lengthens ribcage/neck and compresses head height to 86.4%; finish scales head-weighted X/Y to 88.5%. The underlying head rings span .312m before that transform (roughly .27m after), or ~6.2 head heights against 1.68m runtime height, before hair. The concept reads closer to 4–4.5 incl. hood, an approximate visual comparison rather than anatomical measurement. |
| Face | Big bright eyes sit against planar face shapes; small isolated nose/mouth; side view less coherent. | Head is lofted rings with separate cheek-plane patches, tubes/ovals for eyebrows, irises, catchlights, nose and lip. Procedural technique is not wrong, but lacks sculpted eyelid/socket continuity, intentionally edited normals and authored face shading. |
| Hair | Helmet-like crown, separate tied ponytail lump, chunky disconnected highlights; striped/speckled at gameplay zoom. | Repeating lofted locks and ring-shaped crown; `surface_height("hair")` uses 22/44-frequency grooves; hair normal strength .55 on many material slots. `cel.wgsl` adds a noisy band dependent on normal and world position. Test each separately; the exact source of temporal speckle needs captures. |
| Outfit | Overly symmetrical rigid armor plates, thick circular bracers, large shiny round buckle, bright trim everywhere. Looks generic rather than weary travelling mage. Road outfit loses the reference's identifying scarf/hood silhouette at gameplay distance. | Modular `CharacterProfile` toggles whole parts by material prefixes; creator defaults differ from the hooded concept. A material swatch change cannot create believable draped cloth or a distinctive shape. |
| Finish | Plastic sheen on leather, face and hair; jagged small detail and uneven light. | Source generates 64x64 repeated albedo/normal/roughness maps, including woven linen and hair grooves. The shader combines quantized key lighting, SSS-style wrap, lamp specular, reflection and rim. None is intrinsically bad, but sharp bands amplify fine normals and detailed highlights. Need an actor-only A/B, not a global lighting rewrite. |
| Gameplay | Hero still reads from behind as a narrow figure rather than hood/scarf/lantern icon; ground noise competes with it. | At distance the silhouette and value distribution dominate. Character creator is currently prioritizing head inspection. Camera/UI remain real strengths and should stay; verify at actual play camera, avoid judging only the enlarged menu version. |

These are visual/source inferences, **not a measured renderer fault isolation**. Do not conclude the flicker is caused by a particular filter until maps, shadow pass, resolution and AA have been isolated.

## 3. Study the right games (developer sources)

### Ravenswatch — primary game-camera benchmark
Passtech designed an illustrative look for an overhead action game and documents the concept-to-3D pipeline with the people modelling and animating the cast. Their art director describes a hand-drawn-looking screenshot as the production target.
- [How to Make a Hero, part 2: modelling/animation and top-down view](https://www.passtechgames.com/ravenswatch-news/behind-the-scene-ep-2/)
- [Studio art blast and individual artist work](https://www.passtechgames.com/ravenswatch-news/ravenswatch-artstation-blast/)
Take: gesture, silhouette, distinctive costumes, pose readability, high-level art approval before plumbing. Study the full figure at game camera and how each character reads amid scenery, not their specific outfits or designs.

### Guilty Gear Xrd — technique benchmark, not our proportions
In the [2015 GDC technical artist talk (PDF pp. 17–25)](https://media.gdcvault.com/gdc2015/presentations/Motomura_Junya_GuiltyGearXrd.pdf) the team discusses designing shading boundaries using edited mesh normals, threshold offsets, dedicated character light vectors, controlled shadow colours and variable outlines. Their [modelling tutorial compilation](https://www.youtube.com/watch?v=4KOoN65ZcrI) demonstrates translating an illustration into a model and editing normals.
Take: custom face normals where needed; explicit lit/shadow material colours; art-directed lighting and outline width; verify profile/three-quarter faces. Avoid their labor-heavy bespoke frame-by-frame deformation and giant rigs for the jam. We need smooth real-time locomotion.

### Granblue Fantasy: Relink — illustrative fantasy quality benchmark
[Cygames artwork page](https://relink.granbluefantasy.jp/en/artwork), [developer character production interview](https://cgworld.jp/article/202405-cgw309-relink01.html) and [Autodesk workflow article](https://www.autodesk.com/blogs/media-and-entertainment/granblue-fantasy-relink-brings-iconic-2d-aesthetics-into-3d-with-flexible-creative-tools/) show a painterly 2D concept-to-3D goal, reusable humanoid bases, artist-led finishing and view-dependent facial corrections. The published production scale is far beyond a jam; its lesson is to preserve illustration design, not to copy its mesh count or pipeline.
Take: original character orthographics, shared body topology, authored hair/hatching/masks where meaningful, expressive shape from multiple viewing angles.

### Dungeons of Hinterberg — small-team cohesive stylization
The [Microbird founders' Xbox interview](https://news.xbox.com/en-us/podcast/33-immortals-dungeons-of-hinterberg/) describes custom rendering in Unity to achieve deliberate lines, colour and shadows. Take: consistency between characters, village, dungeon and UI. It is a cleaner graphic/comic variant; do not adopt its modern costume aesthetic.

### Optional alternative: painted directional sprites
A high-res illustrated character atlas can give a direct route to the board's look, and dialogue portraits already can be illustrated independently. However, eight directions × equipment × actions explode asset counts; smooth free aim, climbing, cloth, camera creator, equipment and depth occlusion then need a separate solution. Only evaluate one sprite-rendered idle and walk on a parallel experiment if the 3D gate fails. No switch to pixel art.

## 4. Lock the original design, before making another GLB

Design **one** default Wayfarer (Ash) as a coherent costumed person. Keep 1.68m gameplay height and collider unchanged for first experiment; adjust relative volumes and verify rig feet/palms/sockets.
- A deliberate compact silhouette, around 4.3–4.8 head heights **including hair/hood**, start with a 4.5-head blockout. Compare 5.2 as a less super-deformed variant. No oversized infant eyes, exaggerated baby cheeks or toddler pose. Compact stylized young-adult fantasy traveller.
- Bigger continuous hood/head silhouette, shorter legs, compact shoulders, less exposed neck; boots broader at foot and narrower at ankle. One relaxed asymmetric posture, clear pointed elbow, non-identical sleeves.
- Dark warm charcoal cloak/coat with soft triangular drape; simple fold direction from shoulder/waist and at elbows. Taper coat opening and visible lining; no rigid football-shaped pauldrons. Refined matte gloves, seam lines, believable thumb/lantern grip. Remove ornamental gold on every edge. Preserve one brass fitting/rune and asymmetric bag.
- White/silver locks grouped into 5–7 large shapes with deliberate overlapping planes, controlled warm-gray shadow, one broad highlight, no random high-frequency strands. Tied alternate only after the default works. Hood should actually follow the head and expose coherent fringe from all directions.
- Face sculpt with eye socket and eyelid loops; simplify nose; lips a few planes and painted contour, not raised tubes. Eyes should belong to face at 3/4 and profile. Paint brow/lash or controlled line mesh, intentional nonspecular sclera and single highlight. Aim for composed, curious expression, not gloss-eyed vacant gaze.
- Red scarf is identity and motion signal, worn warm wine/red not bright plastic. Lantern brass rectangular frame and warm yellow core, a small hanging practical. Road outfit should retain a distinctive small scarf or equivalent identifier if narrative permits, and communicate progression without removing identity.
- Palette: charcoal #39343B, muted shadow #272A3A, warm mid cloth #54484B, scarf #A73D35 / shade #692B33, bone hair #E8DFD2 / shade #A89B92, leather #78553F / shade #4B3633, brass #C29A58; proposed sRGB swatches to compare against existing art bible, not wholesale palette replacement. Keep skin-tone options once default looks good. No baked fixed sun direction on base albedo.

## 5. Asset pipeline: Blood-native gameplay, proper artist mesh

1. Make an original orthographic target: front, side, rear, three-quarter, neutral and lantern-ready poses; profile and overhead face; 80px/120px silhouettes. **Approve the design**. Do not let every agent invent their own interpretation.
2. Sculpt/retopo one body and draped outfit in Blender. Baku is useful for targeted DCC operations; it is not a model that produces judgement or anatomy. A code-generated mesh can be a blockout, but model parts that cannot meet the orthographics must be replaced by editorial modelling, not repeated automatic lofts. Use UV atlas and authored broad folds/line masks. Keep editable .blend as source and deterministic export. Any AI text/image-to-3D candidate must be original, with verifiable rights, then judged on profile/clean topology/weighting and manually refined. No third-party proprietary game model donors.
3. Mesh test: no face seams/floating patches; proper eyelids, jaw/neck, shoulders, elbows, knees, and wrists; clean deforming joint loops; hair cap and locks integrate smoothly. Proposed initial character budget 12–25k triangles, ≤4 normalized skin influences, existing humanoid + scarf joints as much as possible; don't count extra triangle budget as quality. Preserve existing material names or explicitly map creator compatibility; don't redesign all hair/gear at once.
4. Shader test: in the **existing Bones 0.11.0 / Blood .28 native + WebGPU pipeline**, build actor-only variant before changing environment. First reproduce current captures, then suppress hair/cloth fine normals, nonmetal spec/rim and PBR reflections on skin/hair/cloth, compare. Two/three broad colour bands; per-material shadow tint and custom vertex normals if preserved by glTF/Bones skinning. Keep face light coherent but respect scene visibility; use a mild stable fill/key bias rather than an overpowered face light. Eye/skin/hair material classes already exist. Use selective outline at silhouette and thin internal painted contour, not strong lines on every crease; compare at 60/90/140px. Artifact isolation should check texture mips/normal maps vs temporal AA/shadow/outline passes separately. Only implement new data attributes after verifying pinned importer support.
5. Import GLB through `adopt_character` and existing creator path, use current animation logic and collision, measure deformation. Retarget limb lengths and IK if changed, check exact meshes and bone transforms, foot contact, staff/sword/shield/lantern reach, scarf, mantle, climbing. Do not ship model with grip or foot regressions.
6. Author one really good idle breath, walk/run, two-handed staff windup/contact/recovery and cast; stronger asymmetric key poses and follow-through. Simulation remains 60Hz authoritative; no transition to low-FPS input or physics. Optional stylized animation sampling only compare visually after motion is good.
7. Once approved, reuse body family, texture masks, outfit construction and the same character rendering for villagers. Differentiate by body silhouette/garments first; only then expand creator and equipment.

## 6. First sprint — decisions and deliverables

| Package | Deliverable / gate |
|---|---|
| CHAR-A art direction | One modelable original character sheet. Approve 4.5 vs 5.2 head design with same clothing and one colourway; compare with reference image at play-camera scale. |
| CHAR-B isolate renderer | Current GLB baseline and identical neutral/night/warm-lamp/crypt shots with coarse matte maps, character-only shading; no other renderer changes. Record frame timing, AA and capture settings. |
| CHAR-C hero replacement | Editable sculpted/retopologized hero GLB imported into a separate test branch, preserve gameplay, existing creator default. Front/back/side/3/4 plus actual game views. |
| CHAR-D motion qualification | Real native and WebGPU movement, 180° turn, weapon grip, roll, climb, scarf, blink and idle. Capture at 1280×720 and a smaller scale. Record regressions instead of claiming success from file parsing. |
| CHAR-E integration | Only after visual acceptance, re-enable modular hair/wardrobe/dyes and port the style to village cast. Assets original, source/licence record, compare performance at existing quality tiers. |

### Quality gate (visual acceptance in real runtime)
- On the same camera, background, exposure and resolution, new hero recognizable in grayscale by hood/scarf/lantern and body gesture. Clear at target camera and 60–90 px high, and appealing in character creator close-up, front, side and back.
- Broad matte shadow shapes; no dancing striped hair, glittering fabric or random specular hot spots. Hair and eyes remain stable through slow turn under both key and lamp. Skin neither waxy nor harshly patchy.
- Neutral ambient, sunny village and dim cool dungeon with warm lantern are each captured. Keep ground/floor texture's contrast subordinate to hero.
- Four gameplay-capture frames plus 10-second unedited actual gameplay replay. Compare current/new side by side at same scale; seek conscious visual approval before calling art complete. Include Blender front/side and GLB skin test separately, not as substitute for live capture.
- Existing `sh tools/court.sh check`, `sh tools/court.sh gear`, `sh tools/court.sh footwork`, `sh tools/court.sh climb`, and `sh tools/court.sh web` must pass when implemented; actual Mac Metal and browser device visual/performance checks still needed. Keep current playable baseline until candidate clearly wins.

**What not to do:** spend the next sprint adding more PBR features or three more hair options, smoothing the mannequin's geometry without a shape target, generating cinematic footage to imply in-game quality, or importing commercial game assets. Lock one good hero and camera-ready silhouette before expanding the cast. 
