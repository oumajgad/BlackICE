shader_type canvas_item;
// The sign of one of the original's keys lifted off its key: the light sign kept in the colour it is drawn with, the key's
// face and rim dropped, so that a scene draws the sign the player knows on a key of its own. Shared by the interface's
// scenes (interface/openhoi/scenes/common/).
uniform float rim_x = 0.12;
uniform float rim_y = 0.12;
uniform float rim_bottom = 0.22;
uniform float low = 0.72;
uniform float high = 0.88;

void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float l = dot(c.rgb, vec3(0.3, 0.59, 0.11));
	float inside = step(rim_x, UV.x) * step(UV.x, 1.0 - rim_x) * step(rim_y, UV.y) * step(UV.y, 1.0 - rim_bottom);
	COLOR = vec4(COLOR.rgb, COLOR.a * c.a * inside * smoothstep(low, high, l));
}
