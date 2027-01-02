// No Origin crisp PBR-driven nocturnal cel shader.
// Tight, graphic cel bands & ink outlines with full-resolution surface relief,
// pruned secondary lamp/reflection fetches for high FPS, and halo-free CAS
// sharpening in the page pass so stonework, timber, and cloth stay razor-sharp.
//@light
//@with faces.wgsl
@diagnostic(off, derivative_uniformity) fn look_light(q: Ink) -> vec3f {
  let small = q.what == BONES_GRASS || q.what == BONES_LEAF;
  let is_skin = q.what == BONES_SKIN || q.what == BONES_FACE;
  var cool = q.cool;
  if (is_skin) {
    cool = mix(q.cool, q.warm * vec3f(0.92, 0.74, 0.67), 0.22);
    bones_line = 0.9;
  }
  var facing = q.facing;
  if (small) { facing = 0.45 + 0.4 * q.facing; }
  if (q.what == BONES_EYE) { facing = 1.0; }

  // Crisp quantized directional moonlight key with clean cast-shadow cut.
  let diffuse_albedo = q.albedo * (1.0 - 0.72 * q.metal);
  let sun_vis = smoothstep(0.28, 0.44, q.shadow);
  let lit = ink_cut(facing, LOOK_BORDER, LOOK_SOFT) * sun_vis;
  let upper = ink_cut(facing, LOOK_BORDER + 0.34, LOOK_SOFT) * sun_vis;
  let band = select(lit, lit * 0.44 + upper * 0.56, LOOK_STEPS > 2.5);

  // Carve deeper contact & crevice grounding on architecture while keeping
  // characters clean and legible.
  let ao_floor = select(0.26, 0.42, q.living);
  let ambient_occlusion = mix(ao_floor, 1.0, q.ao);
  let moon_fill = cool * select(0.38, 0.60, q.living);
  let moon_key = q.warm * 0.80;
  var c = diffuse_albedo * mix(moon_fill, moon_key, band) * ambient_occlusion;
  if (q.what == BONES_GROUND) {
    c = max(c, diffuse_albedo * cool * 0.10);
  }

  // Indirect bounce: skip expensive GI probe fetches on dense foliage blades
  // where a simple cool sky fill reads identically and saves major GPU time.
  if (small) {
    c += diffuse_albedo * cool * 0.16 * ambient_occlusion;
  } else {
    let bounce_raw = max(bones_irradiance(q.n, q.w), vec3f(0.0));
    let bounce_exposed = bounce_raw * (0.55 * q.day / max(ink_noon(), 1e-5));
    let bounce = bounce_exposed / (1.0 + ink_grey(bounce_exposed));
    let bounce_color = mix(vec3f(ink_grey(bounce)) * vec3f(0.83, 0.92, 1.12), bounce, 0.38);
    let bounce_mix = mix(0.18, 0.30, 1.0 - band);
    c += diffuse_albedo * bounce_color * bounce_mix * mix(0.60, 1.0, q.ao);
  }

  // Keep crisp inner creases on carved stonework, lintels, and doorways while
  // keeping ultra-rough rubble slightly subtler than character silhouettes.
  if (!q.living && !small && q.what == BONES_THING) {
    bones_line = mix(0.95, 0.72, smoothstep(0.50, 0.96, q.rough));
  }

  let nv = saturate(dot(q.n, q.v));

  if (lit > 0.001) {
    if (q.what == BONES_HAIR) {
      let hband = abs(q.n.y - 0.45 + 0.05 * ink_noise(q.at.xz * 90.0));
      c += (q.albedo * 0.45 + 0.08 * (1.0 - look_mark_lock(q))) * LOOK_HAIR * lit * (1.0 - ink_cut(hband, 0.09, 0.0));
    } else if (!small && q.rough < 0.70) {
      let h = normalize(q.v + bones.sun_dir.xyz);
      let nh = saturate(dot(q.n, h));
      let spec_cut = mix(0.965, 0.87, q.rough);
      let spec_col = mix(vec3f(1.0), q.albedo, 0.35 + 0.65 * q.metal);
      let spec_str = mix(0.32, 1.40, q.metal) * (1.0 - q.rough * 0.82);
      c += spec_col * q.warm * LOOK_GLINT * spec_str * lit * ink_cut(nh, spec_cut, 0.008);
    }

    if (!small && q.what != BONES_GROUND) {
      let back = saturate(0.6 - dot(q.v, bones.sun_dir.xyz));
      let rim_str = mix(1.0, 1.75, q.metal);
      c += (q.albedo * 0.45 + 0.05) * q.warm * LOOK_RIM * rim_str * ink_cut(1.0 - nv, 0.76, 0.012) * lit * back;
    }
  }

  // Torches and handheld lantern: crisp cel-stepped warm firelight pools.
  let l = max(ink_grey(q.lamps), 0.0);
  var lamp_diff = vec3f(0.0);
  var lamp_spec = vec3f(0.0);
  var fire_rim = vec3f(0.0);
  if (l > 1e-4) {
    let smooth_l = l / (1.0 + 0.88 * l);
    let stepped_l = smoothstep(0.08, 0.16, smooth_l) * 0.28
                  + smoothstep(0.28, 0.40, smooth_l) * 0.32
                  + smoothstep(0.60, 0.76, smooth_l) * 0.30;
    let lamp_gain = mix(smooth_l, stepped_l, 0.56) * smoothstep(0.015, 0.10, l);
    lamp_diff = mix(q.lamps, vec3f(l), 0.18) * (lamp_gain / max(l, 1e-4));

    // Real PBR specular firelight response: run the second clustered lamp+shadow
    // pass only on glossy/satin surfaces within visible glint range.
    if (!small && q.rough < 0.80 && l > 0.015 && q.foot < 0.045) {
      let pbr_s = bones_surface(q.albedo, q.n, max(q.rough, 0.12), q.metal);
      let e = 0.55 * q.day / max(ink_noon(), 1e-5);
      let pbr_lamps = bones_lamps(pbr_s, q.v, q.w) * e;
      let raw_spec = max(pbr_lamps - diffuse_albedo * q.lamps, vec3f(0.0));
      let spec_l = max(ink_grey(raw_spec), 0.0);
      if (spec_l > 1e-4) {
        let cel_spec = smoothstep(0.03, 0.09, spec_l) * 0.48 + smoothstep(0.25, 0.36, spec_l) * 0.88;
        let spec_weight = mix(spec_l, cel_spec, 0.55) / spec_l;
        lamp_spec = raw_spec * spec_weight / (1.0 + spec_l * 0.75) * mix(0.62, 1.32, q.metal) * (1.0 - smoothstep(0.60, 0.80, q.rough));
      }
    }

    if (!small && q.what != BONES_GROUND && l > 0.06) {
      let fresnel = pow(1.0 - nv, 3.0);
      fire_rim = lamp_diff * fresnel * smoothstep(0.06, 0.28, l) * mix(0.12, 0.48, q.metal);
    }
  }

  // Probe/sky reflection only on metals and genuinely glossy surfaces nearby.
  if (!small && (q.metal > 0.12 || q.rough < 0.56) && q.foot < 0.05) {
    let env = ink_shown(bones_reflection(reflect(-q.v, q.n), q.rough, q.w));
    let f0 = mix(vec3f(0.04), q.albedo, q.metal);
    let surface_fresnel = f0 + (vec3f(1.0) - f0) * pow(1.0 - nv, 5.0);
    let polish = pow(1.0 - q.rough, 2.0);
    c += env * surface_fresnel * polish * 0.65 * mix(0.60, 1.0, q.ao);
  }

  return c + diffuse_albedo * lamp_diff + lamp_spec + fire_rim + q.glow;
}
/// A sky in three tones: the blue, the cloud, its lit side. By night it stays the game's own.
fn look_sky(c: vec3f, d: vec3f) -> vec3f {
  let blue = saturate((c.b - c.r) / max(max(c.r, max(c.g, c.b)), 1e-4)); let cloud = 1.0 - ink_cut(blue, 0.34, 0.02); let deep = mix(vec3f(0.55, 0.80, 0.95), vec3f(0.10, 0.36, 0.76), saturate(d.y * 1.5));
  let puff = mix(vec3f(0.58, 0.68, 0.84), vec3f(1.0, 0.99, 0.95), ink_cut(ink_grey(c), 0.50, 0.02)); let day = ink_day(); return mix(c, mix(deep, puff, cloud) * day, smoothstep(0.35, 0.6, day));
}
fn look_air(c: vec3f, w: vec3f, haze: vec4f) -> vec3f {
  // Keep near and mid-ground stone crisp while letting far night mist read cleanly.
  let far = saturate(haze.a * LOOK_AIR * 0.82);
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
fn look_page(q: Page) -> vec3f {
  var c = q.c;
  let ink_mask = max(q.line, look_fold(q));
  // Halo-free Contrast-Adaptive Sharpening on scene textures (skipped on ink lines,
  // sky, and fire/smoke effects so outlines stay silky and flames never ring).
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
    let sharp = -sqrt(headroom) * 0.20 * contrast_gate;
    c = clamp((c + (n + s + e + w) * sharp) / (1.0 + 4.0 * sharp), vec3f(0.0), vec3f(1.0));
  }
  return mix(c, LOOK_INK, ink_mask);
}
