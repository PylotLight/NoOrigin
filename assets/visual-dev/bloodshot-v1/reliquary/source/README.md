# No Origin: Ember Reliquary

Original native Bloodshot 3D material and object study; a procedural gothic lantern with a faceted ruby, carved metallic frame, ornamental trim and stone altar. No downloaded art assets, image-generation output, or audio. Two looks are included: studio and sanctuary. These are physical material studies, **not** a toon renderer or polished anime animation.

## Reproduce

Pin Bloodshot v0.1.2 (commit 51d990d40acee1a1f05b49c5e3b9806cad23548a). Its installer pins Blood 0.0.23, and Linux additionally needs the documented development headers and wgpu-native. On supported macOS use the official setup and MetalRT path. Tested on Linux using software Vulkan for the host and native CPU path tracing for the 3D scene; macOS performance and visual parity are unverified.

```sh
git clone --depth 1 --branch v0.1.2 https://github.com/anomalyco/bloodshot
cd bloodshot
./scripts/bloodshot setup
mkdir -p src/examples/studies
# Copy the chosen source (reliquary-shrine.blood or reliquary-studio.blood)
# into src/examples/studies/reliquary.blood. Both declare the same film name;
# use exactly one at a time.
./scripts/bloodshot build reliquary
./target/reliquary --size 640x360 --scale 1 --still target/reliquary.png --at 1000
BLOODSHOT_SPP=24 ./target/reliquary --size 384x216 --scale 1 --fps 12 --shutter-samples 1 --no-audio --from 0s --to 3s --render target/reliquary.mp4
```

The two stills use 96 samples per pixel, 5 spatial denoise passes, a fixed sampling seed, warm/cool area keys and cinematic grade. The shrine uses a closed 6-sided gemstone mesh with correctly oriented flat face normals, dielectric IOR 1.76, tinted absorption and emission; the studio version uses opaque metallic/coated ruby. The native CPU preview clip uses 24 spp, 384×216, 12 fps for 3 seconds, H.264 video only, render time 20.386 seconds (36 frames, 1.7 fps; compile excluded). The low sample clip is visibly noisier than the stills.

## Art direction and lessons

- Geometry is authored once in Blood, not approximated by 2D triangles. Separate metal components support proper shading, silhouettes, real bounce/shadow and gem refraction.
- Model craftsmanship matters: silhouettes/ornament/rim bevels, curvature, flat gemstone facets and controlled background separation define the object. More samples alone do not add detail.
- Path tracing produces physical shadows and speculars; anime cel shading needs a controlled luminance ramp, palette, edge/line art or authored textures/painted layers. No toon shader is claimed here.
- Start with 2-3 low-res stills, validate layout and values before animating, use soft area lights rather than undersampled point sparkles; dial roughness, reduce fireflies and keep fixed sampling seed/denoise. Final frames need tests on actual intended rendering hardware.
