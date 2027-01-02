// No Origin PBR-driven nocturnal cel shader.
// Preserves crisp cel bands & ink outlines while letting real PBR roughness,
// metalness, and normal relief differentiate stone, wood, leather, and metal
// under flickering torchlight and the handheld lantern.
//@light
//@with faces.wgsl
@diagnostic(off, derivative_uniformity) fn look_light(q: Ink) -> vec3f {
  let small = q.what == BONES_GRASS || q.what == BONES_LEAF;
  let is_skin = q.what == BONES_SKIN || q.what == BONES_FACE;
  var cool = q.cool;
  if (is_skin) {
    cool = mix(q.cool, q.warm * vec3f(0.90, 0.72, 0.66), 0.20);
    bones_line = 0.9;
  }
  var facing = q.facing;
  if (small) { facing = 0.45 + 0.4 * q.facing; }
  if (q.what == BONES_EYE) { facing = 1.0; }

  // Quantize only the directional key. The old third-band mix replaced
  // the entire accumulated colour and erased the local irradiance.
  let diffuse_albedo = q.albedo * (1.0 - 0.72 * q.metal);
  let sun_vis = smoothstep(0.20, 0.46, q.shadow);
  let lit = ink_cut(facing, LOOK_BORDER, LOOK_SOFT) * sun_vis;
  let upper = ink_cut(facing, LOOK_BORDER + 0.35, LOOK_SOFT) * sun_vis;
  let band = select(lit, lit * 0.48 + upper * 0.52, LOOK_STEPS > 2.5);
  // The key and shadow floor must not be equally bright. The named
  // night palette is a chromatic reference, not a second key light.
  let ambient_occlusion = mix(0.36, 1.0, q.ao);
  let moon_fill = cool * select(0.42, 0.62, q.living);
  let moon_key = q.warm * 0.72;
  var c = diffuse_albedo * mix(moon_fill, moon_key, band) * ambient_occlusion;
  if (q.what == BONES_GROUND) {
    c = max(c, diffuse_albedo * cool * 0.11);
  }
  // Indirect energy is independent of the cel threshold. Convert the
  // irradiance into the look's exposure domain and compress it uniformly
  // by luminance so a saturated nearby lamp cannot flatten the palette.
  let bounce_raw = max(bones_irradiance(q.n, q.w), vec3f(0.0));
  let bounce_exposed = bounce_raw * (0.55 * q.day / max(ink_noon(), 1e-5));
  let bounce = bounce_exposed / (1.0 + ink_grey(bounce_exposed));
  // Legacy probes were baked under the previous scene key. Mute their
  // hue without removing local irradiance; use actual rebakes for final GI.
  let bounce_color = mix(vec3f(ink_grey(bounce)) * vec3f(0.83, 0.92, 1.12), bounce, 0.38);
  let bounce_mix = mix(0.22, 0.34, 1.0 - band);
  c += diffuse_albedo * bounce_color * bounce_mix * mix(0.65, 1.0, q.ao);
  // Background masonry and small details need less internal ink than the
  // courier silhouette. Material data is used rather than world position.
  if (!q.living && !small && q.what == BONES_THING) {
    bones_line = mix(0.90, 0.60, smoothstep(0.45, 0.95, q.rough));
  }

  let h = normalize(q.v + bones.sun_dir.xyz);
  let nh = saturate(dot(q.n, h));
  let nv = saturate(dot(q.n, q.v));
  let fresnel = pow(1.0 - nv, 3.0);

  if (q.what == BONES_HAIR) {
    let band = abs(q.n.y - 0.45 + 0.05 * ink_noise(q.at.xz * 90.0));
    c += (q.albedo * 0.45 + 0.08 * (1.0 - look_mark_lock(q))) * LOOK_HAIR * lit * (1.0 - ink_cut(band, 0.09, 0.0));
  } else if (!small && q.rough < 0.62) {
    // Crisp moonlight specular glint scaled by PBR roughness & metalness.
    let spec_cut = mix(0.965, 0.88, q.rough);
    let spec_col = mix(vec3f(1.0), q.albedo, 0.35 + 0.65 * q.metal);
    let spec_str = mix(0.35, 1.35, q.metal) * (1.0 - q.rough * 0.85);
    c += spec_col * q.warm * LOOK_GLINT * spec_str * lit * ink_cut(nh, spec_cut, 0.015);
  }

  if (!small && q.what != BONES_GROUND) {
    let back = saturate(0.6 - dot(q.v, bones.sun_dir.xyz));
    let rim_str = mix(1.0, 1.75, q.metal);
    c += (q.albedo * 0.45 + 0.05) * q.warm * LOOK_RIM * rim_str * ink_cut(1.0 - nv, 0.76, 0.02) * lit * back;
  }

  // Torches and handheld lantern are the main light sources:
  // Softly quantized local torch pools preserve contact shadows and
  // avoid flattening the same floor with a uniform late ambient clamp.
  let l = max(ink_grey(q.lamps), 0.0);
  let smooth_l = l / (1.0 + 0.92 * l);
  let stepped_l = smoothstep(0.10, 0.23, smooth_l) * 0.28
                + smoothstep(0.32, 0.50, smooth_l) * 0.30
                + smoothstep(0.65, 0.90, smooth_l) * 0.28;
  let lamp_gain = mix(smooth_l, stepped_l, 0.42) * smoothstep(0.02, 0.14, l);
  let lamp_diff = select(vec3f(0.0), mix(q.lamps, vec3f(l), 0.22) * (lamp_gain / max(l, 1e-4)), l > 1e-4);

  // 2) Real PBR specular firelight response: gold, brass, iron gleam sharply
  // in torchlight, wood/leather pick up warm satin sheen, rough stone stays matte.
  let pbr_s = bones_surface(q.albedo, q.n, max(q.rough, 0.12), q.metal);
  let e = 0.55 * q.day / max(ink_noon(), 1e-5);
  let pbr_lamps = bones_lamps(pbr_s, q.v, q.w) * e;
  let raw_spec = max(pbr_lamps - diffuse_albedo * q.lamps, vec3f(0.0));
  let spec_l = max(ink_grey(raw_spec), 0.0);
  let cel_spec = smoothstep(0.04, 0.12, spec_l) * 0.45 + smoothstep(0.28, 0.42, spec_l) * 0.85;
  let spec_weight = select(0.0, mix(spec_l, cel_spec, 0.42) / max(spec_l, 1e-4), spec_l > 1e-4);
  let lamp_spec = raw_spec * spec_weight / (1.0 + spec_l * 0.8) * mix(0.58, 1.25, q.metal) * (1.0 - smoothstep(0.68, 0.92, q.rough));

  // Probe/sky reflection adds broad sheen to polished stone and metal.
  // Keep it secondary to the authored bands: diffuse stone and cloth stay matte.
  // The engine falls back to its sky cubemap if probes are unavailable.
  if (!small && q.rough < 0.72) {
    let env = ink_shown(bones_reflection(reflect(-q.v, q.n), q.rough, q.w));
    let f0 = mix(vec3f(0.04), q.albedo, q.metal);
    let surface_fresnel = f0 + (vec3f(1.0) - f0) * pow(1.0 - nv, 5.0);
    let polish = pow(1.0 - q.rough, 2.0);
    c += env * surface_fresnel * polish * 0.65 * mix(0.60, 1.0, q.ao);
  }

  // Subtle warm firelight rim on characters and metals near torches.
  let fire_rim = lamp_diff * fresnel * smoothstep(0.08, 0.35, l) * mix(0.10, 0.45, q.metal) * select(0.0, 1.0, !small && q.what != BONES_GROUND);

  return c + diffuse_albedo * lamp_diff + lamp_spec + fire_rim + q.glow;
}
/// A sky in three tones: the blue, the cloud, its lit side. By night it stays the game's own.
fn look_sky(c: vec3f, d: vec3f) -> vec3f {
  let blue = saturate((c.b - c.r) / max(max(c.r, max(c.g, c.b)), 1e-4)); let cloud = 1.0 - ink_cut(blue, 0.34, 0.02); let deep = mix(vec3f(0.55, 0.80, 0.95), vec3f(0.10, 0.36, 0.76), saturate(d.y * 1.5));
  let puff = mix(vec3f(0.58, 0.68, 0.84), vec3f(1.0, 0.99, 0.95), ink_cut(ink_grey(c), 0.50, 0.02)); let day = ink_day(); return mix(c, mix(deep, puff, cloud) * day, smoothstep(0.35, 0.6, day));
}
fn look_air(c: vec3f, w: vec3f, haze: vec4f) -> vec3f {
  // Keep volumetric fog readable at night: thicken the far haze a little and
  // let lamp-lit air stay warmer than the moonlit distance.
  let far = saturate(haze.a * LOOK_AIR * 0.93);
  let mist = mix(haze.rgb, haze.rgb * vec3f(1.08, 0.96, 0.82), saturate(haze.r - haze.b));
  return mix(c, mist, far);
}
fn look_water(q: InkWater) -> vec3f {
  let k = saturate(exp(-q.deep * 0.9)); let lit = mix(q.cool, q.warm, q.shadow); var c = mix(q.color * lit * 1.3, q.under, k * 0.7);
  let wave = ink_noise(q.w.xz * vec2f(1.1, 2.3) + q.time * vec2f(0.25, 0.4)) - 0.5 * ink_noise(q.w.xz * 3.1 - q.time * 0.5);
  c = mix(c, q.color * lit * 1.9 + 0.12, mix(step(0.52, wave), 0.12, smoothstep(0.12, 0.5, q.foot / max(q.v.y, 0.03))));
  let fresnel = pow(1.0 - saturate(dot(q.n, q.v)), 4.0);
  let env = ink_shown(bones_reflection(reflect(-q.v, q.n), 0.30, q.w));
  c = mix(c, env, 0.08 + 0.38 * fresnel);
  return mix(c, vec3f(0.85, 0.93, 0.90) * lit, smoothstep(0.09, 0.19, q.foam) * 0.82);
}
//@page
//@with folds.wgsl
fn look_page(q: Page) -> vec3f { return mix(q.c, LOOK_INK, max(q.line, look_fold(q))); }
