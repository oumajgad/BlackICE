shader_type canvas_item;
// A flag on cloth, slow: waves running out from the staff at its left, growing towards its free end, the folds shaded,
// its colours a little dulled by the smoke but for 'lit'. Shared by the interface's scenes (interface/openhoi/scenes/common/).
uniform float seed = 0.0;
uniform float lit = 0.0;
uniform float flutter = 1.0;
uniform float pace = 1.2;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	float x = UV.x;
	float t = TIME * pace + seed;
	float wave = sin(x * 8.0 - t) * 0.5 + sin(x * 13.0 - t * 1.6 + 1.3) * 0.2;
	float amp = 0.045 * flutter * smoothstep(0.0, 0.9, x);
	vec2 uv = vec2(x, (UV.y - 0.5) * (1.0 + 0.1 * amp) + 0.5 + wave * amp);
	if (uv.y < 0.0 || uv.y > 1.0) {
		discard;
	}
	vec4 c = texture(TEXTURE, uv);
	float slope = cos(x * 8.0 - t) * 0.5 + cos(x * 13.0 - t * 1.6 + 1.3) * 0.3;
	c.rgb *= 1.0 + slope * 0.22 * flutter * smoothstep(0.0, 0.6, x);
	c.rgb *= 0.84 + 0.16 * smoothstep(0.0, 0.25, x);
	float grey = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	vec3 dull = mix(vec3(grey), c.rgb, 0.7) * vec3(0.8, 0.76, 0.72);
	c.rgb = mix(dull, c.rgb, lit);
	COLOR = c * tint;
}
