// No Origin — 12-Pass Nocturnal Cel + PBR Shader
// Combines crisp graphic cel bands & ink outlines with:
//  1. Procedural Noise (multi-octave fBm surface breakup)
//  2. Normal Map + procedural micro-normal relief & water ripples
//  3. Roughness Map + procedural micro-roughness & rain wetness variation
//  4. Ambient Occlusion (GTAO + tinted nocturnal crevice grounding)
//  5. HDRI Sky (multi-band nocturnal twilight sky + moon halo + IBL)
//  6. Soft Shadows (wide-penumbra soft sun + cool shadow tint + contact shadows)
//  7. Planar Reflection (screen-space planar water mirror + firelight streaks)
//  8. Subsurface Scattering (skin terminator warm wrap + backlit foliage SSS)
//  9. Particles (emissive atmospheric motes, lake mist & fireflies via VFX)
// 10. Volumetric Light (Henyey-Greenstein moon/lamp haze + subtle moonbeams)
// 11. Motion Blur (driven via Bones native Post.motion_blur)
// 12. Color Grade (dark-fantasy split-tone filmic curve + CAS sharpening)

//@light
//@with faces.wgsl

// 1. Multi-octave procedural fBm noise for organic albedo/roughness/normal breakup.
fn cel_fbm(p: vec2f) -> f32 {
  return ink_noise(p) * 0.56 + ink_noise(p * 2.13 + vec2f(7.3, 4.1)) * 0.29 + ink_noise(p * 4.37 + vec2f(13.7, 9.2)) * 0.15;
}

// 2. Procedural tangent-free micro-normal bump for stone, ground & timber relief.
fn cel_micro_normal(n: vec3f, w: vec3f, scale: f32, strength: f32) -> vec3f {
  let e = 0.045;
  let p = w.xz * scale + vec2f(w.y * scale * 0.71, -w.y * scale * 0.43);
  let h0 = cel_fbm(p);
  let hx = cel_fbm(p + vec2f(e, 0.0));
  let hz = cel_fbm(p + vec2f(0.0, e));
  let grad = vec3f(hx - h0, 0.0, hz - h0) * (strength / e);
  let proj = grad - n * dot(grad, n);
  return normalize(n - proj);
}

@diagnostic(off, derivative_uniformity) fn look_light(q: Ink) -> vec3f {
  let small = q.what == BONES_GRASS || q.what == BONES_LEAF;
  let is_skin = q.what == BONES_SKIN || q.what == BONES_FACE;
  var cool = q.cool;
  if (is_skin) {
    cool = mix(q.cool, q.warm * vec3f(0.94, 0.74, 0.66), 0.26);
    bones_line = 0.88;
  }

  // 1 & 2. Procedural noise + micro-normal relief + 3. roughness variation.
  var n = q.n;
  var rough = q.rough;
  var diffuse_albedo = q.albedo * (1.0 - 0.72 * q.metal);

  if (q.what == BONES_GROUND) {
    let turf = smoothstep(0.008, 0.055, diffuse_albedo.g - max(diffuse_albedo.r, diffuse_albedo.b * 0.92));
    let macro_n = cel_fbm(q.w.xz * 0.42);
    if (turf > 0.01) {
      let clump = ink_noise(q.w.xz * 1.45);
      let tuft_a = ink_noise(q.w.xz * vec2f(14.5, 6.2) + vec2f(clump * 1.8, -clump));
      let tuft_b = ink_noise(q.w.xz * vec2f(7.8, 17.5) + vec2f(3.7, 9.1));
      let blade_grain = smoothstep(0.28, 0.72, tuft_a * 0.62 + tuft_b * 0.38);
      let lush_col = diffuse_albedo * mix(vec3f(0.74, 0.84, 0.72), vec3f(1.36, 1.48, 1.12), blade_grain) * mix(0.84, 1.18, clump);
      diffuse_albedo = mix(diffuse_albedo, lush_col, turf * 0.88);
    } else {
      // Smooth earthy mineral variation on trodden dirt lanes (avoid harsh high-freq speckle).
      let grit = cel_fbm(q.w.xz * 0.95);
      diffuse_albedo *= mix(0.93, 1.07, grit * 0.55 + macro_n * 0.45);
      if (q.foot < 0.035) {
        n = cel_micro_normal(n, q.w, 1.15, 0.008);
      }
    }
    // 3. Rain dampness & organic roughness variation on flat ground / paths.
    let damp_patch = smoothstep(0.54, 0.78, cel_fbm(q.w.xz * 0.55 + vec2f(3.1, 1.7)));
    let wet = saturate(bones.look.x);
    let puddle_sheen = damp_patch * wet * (1.0 - turf * 0.85) * smoothstep(0.92, 0.99, n.y);
    rough = clamp(rough + (macro_n - 0.5) * 0.14 - puddle_sheen * 0.72, 0.07, 0.98);
    diffuse_albedo *= 1.0 - puddle_sheen * 0.24;
    n = normalize(mix(n, vec3f(0.0, 1.0, 0.0), puddle_sheen * 0.85));
  } else if (!q.living && !small && q.what == BONES_THING && q.foot < 0.045) {
    // Subtle weathering noise + micro-relief on stonework, walls, and timber.
    let grain = cel_fbm(q.w.xz * 1.9 + vec2f(q.w.y * 1.7, -q.w.y * 1.3));
    diffuse_albedo *= mix(0.92, 1.08, grain);
    rough = clamp(rough + (grain - 0.5) * 0.16, 0.08, 0.98);
    n = cel_micro_normal(n, q.w, 2.4, 0.016 * (1.0 - q.metal));
  }

  var facing = dot(n, bones.sun_dir.xyz);
  if (small) { facing = 0.45 + 0.42 * q.facing; }
  if (q.what == BONES_EYE) { facing = 1.0; }

  // 6. Soft Shadows: wide cool-tinted penumbra transitioning cleanly into cel bands.
  let sun_vis = smoothstep(0.18, 0.56, q.shadow);
  let lit = ink_cut(facing, LOOK_BORDER, LOOK_SOFT * 1.35) * sun_vis;
  let upper = ink_cut(facing, LOOK_BORDER + 0.34, LOOK_SOFT * 1.25) * sun_vis;
  let band = select(lit, lit * 0.44 + upper * 0.56, LOOK_STEPS > 2.5);

  // 4. Ambient Occlusion: colored midnight-indigo crevice grounding (never muddy grey).
  let ao_floor = select(select(0.24, 0.46, q.what == BONES_GRASS), 0.44, q.living);
  let ao_t = saturate(q.ao);
  let ambient_occlusion = mix(vec3f(ao_floor * 0.82, ao_floor * 0.90, ao_floor * 1.15), vec3f(1.0), ao_t);
  let moon_fill = cool * select(select(0.38, 0.62, q.what == BONES_GRASS), 0.62, q.living);
  let moon_key = q.warm * 0.82;
  var c = diffuse_albedo * mix(moon_fill, moon_key, band) * ambient_occlusion;
  if (q.what == BONES_GROUND) {
    c = max(c, diffuse_albedo * cool * 0.14);
  }

  // 8. Subsurface Scattering (SSS):
  //    - Skin & face: warm peach-crimson wrap bleeding softly across the shadow terminator.
  //    - Foliage & grass: backlit translucent emerald-gold glow from moonlight & lamps.
  if (is_skin) {
    let wrap = saturate((facing + 0.38) / 1.38) * (1.0 - lit * 0.72) * (0.35 + 0.65 * sun_vis);
    let term_band = smoothstep(-0.28, 0.16, facing) * (1.0 - smoothstep(0.14, 0.46, facing));
    let sss_tint = vec3f(0.96, 0.36, 0.24);
    c += diffuse_albedo * sss_tint * q.warm * (term_band * 0.26 + wrap * 0.10) * ao_t;
  } else if (small) {
    let back_moon = pow(saturate(dot(-bones.sun_dir.xyz, q.v)), 2.8) * (0.35 + 0.65 * sun_vis);
    let leaf_sss = diffuse_albedo * vec3f(0.88, 1.32, 0.62);
    c += leaf_sss * q.warm * (0.20 * back_moon + 0.08 * saturate(0.5 - facing)) * ao_t;
  }

  // Indirect HDRI sky + GI bounce.
  if (q.what == BONES_GRASS) {
    c += diffuse_albedo * (cool * 0.34 + q.warm * 0.16 * saturate(0.45 + 0.55 * q.facing)) * ambient_occlusion;
  } else if (small) {
    c += diffuse_albedo * cool * 0.18 * ambient_occlusion;
  } else {
    let bounce_raw = max(bones_irradiance(n, q.w), vec3f(0.0));
    let bounce_exposed = bounce_raw * (0.55 * q.day / max(ink_noon(), 1e-5));
    let bounce = bounce_exposed / (1.0 + ink_grey(bounce_exposed));
    let bounce_color = mix(vec3f(ink_grey(bounce)) * vec3f(0.83, 0.92, 1.14), bounce, 0.42);
    let bounce_mix = mix(0.18, 0.32, 1.0 - band);
    c += diffuse_albedo * bounce_color * bounce_mix * mix(0.58, 1.0, ao_t);
  }

  if (!q.living && !small && q.what == BONES_THING) {
    bones_line = mix(0.95, 0.72, smoothstep(0.50, 0.96, rough));
  }

  let nv = saturate(dot(n, q.v));

  if (lit > 0.001) {
    if (q.what == BONES_HAIR) {
      let hband = abs(n.y - 0.45 + 0.05 * ink_noise(q.at.xz * 90.0));
      c += (q.albedo * 0.46 + 0.09 * (1.0 - look_mark_lock(q))) * LOOK_HAIR * lit * (1.0 - ink_cut(hband, 0.095, 0.01));
    } else if (!small && rough < 0.74) {
      let h = normalize(q.v + bones.sun_dir.xyz);
      let nh = saturate(dot(n, h));
      let spec_cut = mix(0.965, 0.86, rough);
      let spec_col = mix(vec3f(1.0), q.albedo, 0.35 + 0.65 * q.metal);
      let spec_str = mix(0.34, 1.45, q.metal) * (1.0 - rough * 0.82);
      c += spec_col * q.warm * LOOK_GLINT * spec_str * lit * ink_cut(nh, spec_cut, 0.012);
    }

    if (!small && q.what != BONES_GROUND) {
      let back = saturate(0.62 - dot(q.v, bones.sun_dir.xyz));
      let rim_str = mix(1.0, 1.75, q.metal);
      c += (q.albedo * 0.45 + 0.05) * q.warm * LOOK_RIM * rim_str * ink_cut(1.0 - nv, 0.75, 0.014) * lit * back;
    }
  }

  // Torches, braziers & handheld lantern: crisp cel-stepped warm firelight + SSS + PBR glints.
  let l = max(ink_grey(q.lamps), 0.0);
  var lamp_diff = vec3f(0.0);
  var lamp_spec = vec3f(0.0);
  var fire_rim = vec3f(0.0);
  if (l > 1e-4) {
    let smooth_l = l / (1.0 + 0.86 * l);
    let stepped_l = smoothstep(0.08, 0.16, smooth_l) * 0.28
                  + smoothstep(0.28, 0.40, smooth_l) * 0.32
                  + smoothstep(0.60, 0.76, smooth_l) * 0.30;
    let lamp_gain = mix(smooth_l, stepped_l, 0.54) * smoothstep(0.012, 0.095, l);
    lamp_diff = mix(q.lamps, vec3f(l), 0.16) * (lamp_gain / max(l, 1e-4));

    // Warm subsurface lamp translucency on skin and foliage near firelight.
    if (is_skin) {
      c += diffuse_albedo * vec3f(1.0, 0.42, 0.24) * lamp_diff * 0.18;
    } else if (small) {
      c += diffuse_albedo * vec3f(0.95, 1.18, 0.58) * lamp_diff * 0.24;
    }

    if (!small && rough < 0.82 && l > 0.012 && q.foot < 0.05) {
      let pbr_s = bones_surface(q.albedo, n, max(rough, 0.08), q.metal);
      let e = 0.55 * q.day / max(ink_noon(), 1e-5);
      let pbr_lamps = bones_lamps(pbr_s, q.v, q.w) * e;
      let raw_spec = max(pbr_lamps - diffuse_albedo * q.lamps, vec3f(0.0));
      let spec_l = max(ink_grey(raw_spec), 0.0);
      if (spec_l > 1e-4) {
        let cel_spec = smoothstep(0.03, 0.09, spec_l) * 0.48 + smoothstep(0.25, 0.36, spec_l) * 0.88;
        let spec_weight = mix(spec_l, cel_spec, 0.52) / spec_l;
        lamp_spec = raw_spec * spec_weight / (1.0 + spec_l * 0.72) * mix(0.65, 1.38, q.metal) * (1.0 - smoothstep(0.62, 0.82, rough));
      }
    }

    if (!small && q.what != BONES_GROUND && l > 0.05) {
      let fresnel = pow(1.0 - nv, 3.0);
      fire_rim = lamp_diff * fresnel * smoothstep(0.05, 0.26, l) * mix(0.14, 0.50, q.metal);
    }
  }

  // 5 & 7. HDRI sky IBL & wet-surface specular reflection on metals, glossy props & rain puddles.
  if (!small && (q.metal > 0.12 || rough < 0.56) && q.foot < 0.055) {
    let env = ink_shown(bones_reflection(reflect(-q.v, n), rough, q.w));
    let f0 = mix(vec3f(0.04), q.albedo, q.metal);
    let surface_fresnel = f0 + (vec3f(1.0) - f0) * pow(1.0 - nv, 5.0);
    let polish = pow(1.0 - rough, 2.0);
    c += env * surface_fresnel * polish * 0.72 * mix(0.58, 1.0, ao_t);
  }

  return c + diffuse_albedo * lamp_diff + lamp_spec + fire_rim + q.glow;
}

// 5. HDRI Sky: deep nocturnal sky dome with luminous horizon twilight scatter,
// subtle silver-blue cloud bands, and soft lunar atmospheric halo.
fn look_sky(c: vec3f, d: vec3f) -> vec3f {
  let day = ink_day();
  let blue = saturate((c.b - c.r) / max(max(c.r, max(c.g, c.b)), 1e-4));
  let cloud = 1.0 - ink_cut(blue, 0.34, 0.02);
  let deep = mix(vec3f(0.55, 0.80, 0.95), vec3f(0.10, 0.36, 0.76), saturate(d.y * 1.5));
  let puff = mix(vec3f(0.58, 0.68, 0.84), vec3f(1.0, 0.99, 0.95), ink_cut(ink_grey(c), 0.50, 0.02));
  let day_sky = mix(deep, puff, cloud) * day;

  // Rich nocturnal HDRI sky gradient + horizon mist glow + soft moon corona.
  let up = saturate(d.y);
  let horiz = pow(1.0 - up, 3.2);
  let night_grad = mix(vec3f(0.045, 0.075, 0.135), vec3f(0.15, 0.23, 0.34), horiz);
  let moon_dot = saturate(dot(normalize(d), normalize(bones.sun_dir.xyz * vec3f(1.0, 1.0, 1.0) + vec3f(0.0, 0.42, 0.0))));
  let moon_halo = vec3f(0.32, 0.44, 0.66) * (pow(moon_dot, 8.0) * 0.42 + pow(moon_dot, 48.0) * 0.65);
  let wisp = cel_fbm(d.xz / max(up + 0.22, 0.22) * 1.6 + vec2f(bones.eye.w * 0.008, 0.0));
  let night_clouds = vec3f(0.12, 0.18, 0.28) * smoothstep(0.46, 0.74, wisp) * (1.0 - horiz * 0.5) * 0.45;
  let night_sky = max(c, night_grad + night_clouds + moon_halo);

  return mix(night_sky, day_sky, smoothstep(0.35, 0.62, day));
}

// 10. Volumetric Light scattering in atmospheric fog (Henyey-Greenstein phase).
fn look_air(c: vec3f, w: vec3f, haze: vec4f) -> vec3f {
  let far = saturate(haze.a * LOOK_AIR * 0.85);
  let view_dir = normalize(w - bones.eye.xyz);
  let moon_fwd = dot(view_dir, normalize(bones.sun_dir.xyz + vec3f(0.0, 0.38, 0.0)));
  // Henyey-Greenstein forward scatter lobe for moonlight through misty forest air.
  let g = 0.58;
  let hg = (1.0 - g * g) / (4.0 * 3.14159 * pow(max(1.0 + g * g - 2.0 * g * moon_fwd, 0.05), 1.5));
  let vol_moon = vec3f(0.24, 0.36, 0.54) * saturate(hg * 0.24) * smoothstep(0.02, 0.45, far);
  // Subtle warm low-lying hearth/lantern air scatter near ground level.
  let low_mist = exp(-max(w.y + 0.5, 0.0) * 0.28) * far;
  let mist = mix(haze.rgb, haze.rgb * vec3f(1.10, 0.98, 0.86), saturate(haze.r - haze.b)) + vol_moon + vec3f(0.035, 0.048, 0.062) * low_mist;
  return mix(c, mist, far);
}

// 7. Water & Rain Puddles with True Planar Screen-Space Reflection + HDRI IBL + Firelight Glints.
fn look_water(q: InkWater) -> vec3f {
  // Dual-layer animated capillary ripple normal perturbation.
  let t = q.time;
  let r1 = cel_fbm(q.w.xz * 1.35 + vec2f(t * 0.22, t * 0.14));
  let r2 = cel_fbm(q.w.xz * 2.95 - vec2f(t * 0.18, -t * 0.26));
  let ripple_n = normalize(vec3f((r1 - 0.5) * 0.14 + (r2 - 0.5) * 0.08, 1.0, (r2 - 0.5) * 0.14 - (r1 - 0.5) * 0.08));
  let is_puddle = smoothstep(0.28, 0.06, q.deep);
  let wn = normalize(mix(q.n, ripple_n, mix(0.38, 0.18, is_puddle)));

  // Sample refracted underwater scene cleanly right at the water pixel with subtle
  // capillary ripple offset (~3px max) instead of Bones' large 6% screen offset,
  // eliminating the "floating cel-outlined duplicate" artifact when wading!
  let base_uv = q.px * bones.screen.zw;
  let refr_uv = clamp(base_uv + wn.xz * (0.0055 * min(q.deep, 0.8)), vec2f(0.002), vec2f(0.998));
  let clean_under = textureSampleLevel(bones_scene_color, bones_linear, refr_uv, 0.0).rgb;

  // Beer-Lambert depth absorption over refracted bed (rich nocturnal midnight-teal tarn).
  let k = saturate(exp(-q.deep * 1.45));
  let lit = mix(q.cool, q.warm, smoothstep(0.18, 0.56, q.shadow));
  let water_col = mix(q.color * vec3f(0.85, 1.28, 1.48), q.color * 1.15, is_puddle);
  var body = mix(water_col * lit * 1.55, clean_under * mix(vec3f(0.68, 0.80, 0.90), vec3f(0.88), is_puddle), k * 0.74);

  // Subtle stylized caustic ripple highlight on shallow beds.
  let caustic = smoothstep(0.56, 0.78, r1 * 0.6 + r2 * 0.4) * k * (1.0 - is_puddle * 0.5);
  body += q.warm * 0.11 * caustic;

  // Schlick Fresnel reflection weighting (stronger at grazing angles & calm puddles).
  let ndv = saturate(dot(wn, q.v));
  let fresnel = 0.06 + 0.94 * pow(1.0 - ndv, 3.8);

  // Planar reflection ray (reflected across the water surface normal).
  let refl_dir = normalize(reflect(-q.v, wn));
  let sky_refl = ink_shown(bones_reflection(vec3f(refl_dir.x, max(refl_dir.y, 0.03), refl_dir.z), mix(0.10, 0.04, is_puddle), q.w));

  // Screen-space planar reflection march against the opaque scene colour/depth buffers.
  // Start past 1.5m on deep water so a wading player never self-reflects onto their own feet.
  var planar_col = sky_refl;
  var planar_hit = 0.0;
  let cur_clip = bones.vp * vec4f(q.w, 1.0);
  let cur_depth = cur_clip.z / max(cur_clip.w, 1e-4);
  let march_d = array<f32, 6>(1.6, 3.2, 5.8, 9.6, 15.0, 22.5);
  let dims = vec2i(bones.screen.xy) - vec2i(1, 1);
  for (var i = 0; i < 6; i++) {
    let sp = q.w + vec3f(refl_dir.x, max(refl_dir.y, 0.04), refl_dir.z) * march_d[i];
    let sc = bones.vp * vec4f(sp, 1.0);
    if (sc.w <= 0.05) { continue; }
    let suv = sc.xy / sc.w * vec2f(0.5, -0.5) + vec2f(0.5);
    if (suv.x < 0.01 || suv.x > 0.99 || suv.y < 0.01 || suv.y > 0.99) { continue; }
    let pix = clamp(vec2i(suv * bones.screen.xy), vec2i(0, 0), dims);
    let sz = textureLoad(bones_scene_depth, pix, 0).r;
    let rz = sc.z / sc.w;
    // Reverse-Z: larger depth value is closer to camera. Accept hits on scene geometry
    // genuinely above the water plane (and skip self-hits close to cur_depth).
    if (sz > 1e-5 && sz >= rz - 0.004 && sz < cur_depth - 0.0004) {
      let edge_fade = smoothstep(0.01, 0.11, min(min(suv.x, 1.0 - suv.x), min(suv.y, 1.0 - suv.y)));
      let dist_uv = clamp(suv + wn.xz * mix(0.018, 0.006, is_puddle), vec2f(0.005), vec2f(0.995));
      planar_col = textureSampleLevel(bones_scene_color, bones_linear, dist_uv, 0.0).rgb;
      planar_hit = edge_fade * 0.86;
      break;
    }
  }
  let refl = mix(sky_refl, planar_col, planar_hit);

  // Shimmering clustered firelight / lantern reflections dancing across ripples.
  let water_surf = bones_surface(vec3f(0.04), wn, mix(0.11, 0.05, is_puddle), 0.0);
  let e = 0.55 * q.day / max(ink_noon(), 1e-5);
  let lamp_refl = bones_lamps(water_surf, q.v, q.w) * e;
  let lamp_shimmer = lamp_refl / (1.0 + ink_grey(lamp_refl) * 0.65);

  // Moon glint across wave facets.
  let moon_h = normalize(q.v + normalize(bones.sun_dir.xyz + vec3f(0.0, 0.38, 0.0)));
  let moon_glint = pow(saturate(dot(wn, moon_h)), 96.0) * q.warm * 1.45 * smoothstep(0.18, 0.55, q.shadow);

  let refl_weight = clamp(0.16 + 0.68 * fresnel + is_puddle * 0.18, 0.0, 0.90);
  var c = mix(body, refl, refl_weight) + lamp_shimmer * 1.25 + moon_glint;

  // Crisp stylized shoreline foam on deeper lake edges (suppressed on calm rain puddles).
  let foam_mask = smoothstep(0.09, 0.20, q.foam) * (1.0 - is_puddle * 0.85);
  return mix(c, vec3f(0.84, 0.92, 0.94) * lit, foam_mask * 0.78);
}

//@page
//@with folds.wgsl
fn look_page(q: Page) -> vec3f {
  var c = q.c;
  let ink_mask = max(q.line, look_fold(q));

  // Halo-free Contrast-Adaptive Sharpening on scene textures (keeps normal maps,
  // stone cracks, and linen weave razor-sharp without ringing outlines or flames).
  if (q.far < 9e4 && ink_mask < 0.05 && q.effect < 0.05) {
    let t = look.size.zw;
    let n = page_c(q.uv + vec2f(0.0, -t.y));
    let s = page_c(q.uv + vec2f(0.0,  t.y));
    let e = page_c(q.uv + vec2f( t.x, 0.0));
    let w = page_c(q.uv + vec2f(-t.x, 0.0));
    let lo = min(c, min(min(n, s), min(e, w)));
    let hi = max(c, max(max(n, s), max(e, w)));
    let headroom = saturate(min(lo, vec3f(1.0) - hi) / max(hi, vec3f(1e-3)));
    let contrast_gate = smoothstep(0.010, 0.045, ink_grey(hi - lo));
    let sharp = -sqrt(headroom) * 0.22 * contrast_gate;
    c = clamp((c + (n + s + e + w) * sharp) / (1.0 + 4.0 * sharp), vec3f(0.0), vec3f(1.0));
  }

  // 10. Volumetric Light: subtle atmospheric light bloom around bright torches/sky
  //     plus gentle drifting diagonal nocturnal moonbeam shafts.
  let rad = look.size.zw * 9.0;
  let b1 = page_c(clamp(q.uv + vec2f(rad.x, rad.y), vec2f(0.002), vec2f(0.998)));
  let b2 = page_c(clamp(q.uv + vec2f(-rad.x, rad.y), vec2f(0.002), vec2f(0.998)));
  let b3 = page_c(clamp(q.uv + vec2f(rad.x, -rad.y), vec2f(0.002), vec2f(0.998)));
  let b4 = page_c(clamp(q.uv + vec2f(-rad.x, -rad.y), vec2f(0.002), vec2f(0.998)));
  let halo_avg = (b1 + b2 + b3 + b4) * 0.25;
  let bright_halo = max(halo_avg - vec3f(0.56), vec3f(0.0));
  let shaft_coord = q.uv.x * 2.8 + q.uv.y * 1.15 - q.time * 0.025;
  let shaft_band = smoothstep(0.42, 0.85, ink_noise(vec2f(shaft_coord, q.uv.y * 0.65))) * (1.0 - q.uv.y * 0.72);
  let shaft_depth = smoothstep(4.5, 24.0, q.far);
  c += bright_halo * 0.26 + vec3f(0.09, 0.14, 0.22) * shaft_band * shaft_depth * 0.12;

  // 12. Dark-Fantasy Nocturnal Color Grade: cool slate-indigo shadows,
  //     balanced natural midtones, warm amber-gold highlights, subtle S-curve.
  let luma = ink_grey(c);
  let shadow_w = 1.0 - smoothstep(0.04, 0.34, luma);
  let high_w = smoothstep(0.48, 0.92, luma);
  c = c * mix(vec3f(1.0), vec3f(0.92, 0.98, 1.10), shadow_w * 0.55);
  c = c * mix(vec3f(1.0), vec3f(1.06, 1.01, 0.93), high_w * 0.45);
  // Gentle filmic S-curve micro-contrast while keeping darks readable.
  let scurve = c * c * (3.0 - 2.0 * c);
  c = saturate(mix(c, scurve, 0.16));

  return mix(c, LOOK_INK, ink_mask);
}
