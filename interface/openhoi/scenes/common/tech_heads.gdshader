shader_type canvas_item;
// A technology folder's picture, enlarged on the tree's canvas: its headings' thin light letters made bolder and
// brighter so that they read, its frames and arrows left as they are
// (interface/openhoi/scenes/tech_page.tscn; written by tools/openhoi/ui/make_tech_scenes.py).
varying vec4 tint;
void vertex() {
	tint = COLOR;
}
float light_of(vec4 c) {
	return smoothstep(0.5, 0.78, dot(c.rgb, vec3(0.299, 0.587, 0.114))) * c.a;
}
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float head = 0.0;
	for (int x = -1; x <= 1; x++) {
		for (int y = -1; y <= 1; y++) {
			vec2 at = UV + vec2(float(x), float(y)) * TEXTURE_PIXEL_SIZE * 0.6;
			head = max(head, light_of(texture(TEXTURE, at)));
		}
	}
	vec3 col = mix(c.rgb, vec3(0.97, 0.95, 0.9), head);
	COLOR = vec4(col, max(c.a, head)) * tint;
}
