shader_type canvas_item;
// One of the original's coloured pictures toned into BlackICE's iron: its dark ground into iron, its light sign into warm
// white, so that the sign stays the one the player knows. Shared by the interface's scenes (interface/openhoi/scenes/common/).
uniform float lit = 0.0;
varying vec4 tint;

void vertex() {
	tint = COLOR;
}

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	vec3 dark = vec3(0.055, 0.055, 0.065);
	vec3 light = mix(vec3(0.92, 0.78, 0.58), vec3(1.0, 0.95, 0.88), lit);
	COLOR = vec4(mix(dark, light, smoothstep(0.26, 0.72, l)), c.a) * tint;
}
