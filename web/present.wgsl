// Real WebGPU postprocess: source texture is cel-style CPU geometry, not a 3D mesh.
// Triangular full-screen pass; local contrast and warm/cool grading.
struct VOut {
  @builtin(position) position: vec4f,
  @location(0) uv: vec2f,
}
@vertex fn vs(@builtin(vertex_index) i: u32) -> VOut {
  let xy = array<vec2f, 3>(vec2f(-1.0,-1.0),vec2f(3.0,-1.0),vec2f(-1.0,3.0));
  let p = xy[i];
  var o: VOut;
  o.position = vec4f(p,0.0,1.0);
  o.uv = vec2f(p.x*0.5+0.5,0.5-p.y*0.5);
  return o;
}
@group(0) @binding(0) var src: texture_2d<f32>;
@group(0) @binding(1) var smp: sampler;
fn luminance(c: vec3f) -> f32 {return dot(c,vec3f(0.2126,0.7152,0.0722));}
@fragment fn fs(v: VOut) -> @location(0) vec4f {
  let c = textureSample(src,smp,v.uv).rgb;
  let step = 1.0/vec2f(textureDimensions(src));
  let lo = textureSample(src,smp,v.uv-vec2f(step.x,0.0)).rgb;
  let hi = textureSample(src,smp,v.uv+vec2f(step.x,0.0)).rgb;
  let up = textureSample(src,smp,v.uv-vec2f(0.0,step.y)).rgb;
  let down = textureSample(src,smp,v.uv+vec2f(0.0,step.y)).rgb;
  let edge = clamp((abs(luminance(hi)-luminance(lo))+abs(luminance(up)-luminance(down)))*0.22,0.0,0.13);
  let lum = luminance(c);
  let grade = mix(vec3f(0.95,1.035,1.06),vec3f(1.07,1.015,0.96),smoothstep(0.15,0.85,lum));
  let color = clamp(c*grade-edge,vec3f(0.0),vec3f(1.0));
  return vec4f(color,1.0);
}
