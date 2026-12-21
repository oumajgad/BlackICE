// BlackICE's interface tilting with the map's camera (make_hud_scenes.py): a scene's panels, gathered in a canvas group,
// drawn as one plane through the screen's middle turned by `pitch` (about the screen's horizontal line: positive, the top
// coming nearer) and `yaw` (about its vertical line: positive, the right going away), seen from a little over the screen's
// height, and pushed nearer by `push` (a share of its size). Every scene's group uses the same figures, so the whole
// interface turns as one; at nought it is drawn as it is. OpenHOI3 carries the minimap by the same sum (CSession).
shader_type canvas_item;
render_mode unshaded;

uniform sampler2D screen_tex : hint_screen_texture, repeat_disable, filter_linear;
uniform float pitch = 0.0;
uniform float yaw = 0.0;
uniform float push = 0.0;

void fragment() {
	vec2 res = 1.0 / SCREEN_PIXEL_SIZE;
	vec2 q = (SCREEN_UV - 0.5) * res;
	float f = res.y * 1.6;
	// The yaw undone, then the pitch, then the push: the point of the flat panels that shows here.
	float sy = sin(yaw);
	float cy = cos(yaw);
	float x = q.x * f / (f * cy - q.x * sy);
	float y = q.y * (f + x * sy) / f;
	float sp = sin(pitch);
	float cp = cos(pitch);
	float y2 = y * f / (f * cp - y * sp);
	float x2 = x * (f + y2 * sp) / f;
	vec2 p = vec2(x2, y2) / (1.0 + push);
	vec2 uv = p / res + 0.5;
	vec4 c = textureLod(screen_tex, uv, 0.0);
	// Past the copy's edges there is nothing: none of it shown, not its last pixels drawn out. The scenes push the plane
	// near enough that it is never asked for (make_hud_scenes.py, _cover).
	if (uv.x < 0.0 || uv.x > 1.0 || uv.y < 0.0 || uv.y > 1.0) {
		c = vec4(0.0);
	}
	if (c.a > 0.0001) {
		c.rgb /= c.a;
	}
	COLOR *= c;
}
