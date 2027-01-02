// Baku 0.7.5: edit existing named cloth material (no scene rebuilding).
// The user chooses the material and roughness explicitly, so Ash and other NPCs
// are never implicitly changed. Execute only on a disposable authoring session.
const m = D.materials.get(params.material);
if (!m || !m.use_nodes) throw new Error("No node material: " + params.material);
const shader = m.node_tree.nodes.get("Principled BSDF");
if (!shader) throw new Error("Missing Principled BSDF: " + params.material);
const rough = params.roughness;
if (typeof rough !== "number" || !Number.isFinite(rough) || rough < 0 || rough > 1)
  throw new Error("roughness must be a finite number in [0,1]");
const socket = shader.inputs.get("Roughness");
if (!socket || socket.is_linked) throw new Error("Roughness not a direct input: " + params.material);
const before = socket.default_value;
socket.default_value = rough;
m.roughness = rough;
return { material: m.name, before, after: socket.default_value };
