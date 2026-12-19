shader_type canvas_item;
// BlackICE's iron for a slab standing beside the map: brushed vertical streaks, darker towards its outer edge and its foot,
// its inner edge turned towards the map - a narrow face of the plate's thickness lit warm by the fires out there, a red
// hairline on its corner - and the fire's light flickering faintly over the plate near it. Shared by the scenes that load
// it (interface/openhoi/scenes/common/); size is the rectangle's size in pixels, inner which edge faces the map.
uniform vec2 size = vec2(400.0, 1080.0);
uniform float inner = 1.0;          // 1: the inner edge is the right one, 0: the left one
uniform float face_px = 5.0;        // the thickness showing on the inner edge
uniform vec4 plate : source_color = vec4(0.062, 0.064, 0.072, 0.97);
uniform vec4 line : source_color = vec4(0.72, 0.09, 0.07, 1.0);
uniform vec4 fire : source_color = vec4(1.0, 0.36, 0.12, 1.0);

varying vec4 tint;

float hash(float n) { return fract(sin(n * 12.9898) * 43758.5453); }
float hash2(vec2 p) { return fract(sin(dot(p, vec2(127.1, 311.7))) * 43758.5453); }
float noise(vec2 p) {
	vec2 i = floor(p);
	vec2 f = fract(p);
	vec2 u = f * f * (3.0 - 2.0 * f);
	return mix(mix(hash2(i), hash2(i + vec2(1.0, 0.0)), u.x), mix(hash2(i + vec2(0.0, 1.0)), hash2(i + vec2(1.0, 1.0)), u.x), u.y);
}

void vertex() {
	// The fade the engine gives the scene, taken here: COLOR in fragment() already holds what is drawn.
	tint = COLOR;
}

void fragment() {
	vec2 px = UV * size;
	// Distance from the inner edge, whichever side it is.
	float d = mix(px.x, size.x - px.x, inner);
	float fine = hash(floor(px.x));
	float wide = hash(floor(px.x / 3.0) + 17.0);
	float broken = hash(floor(px.x) * 0.37 + floor(px.y / 41.0) * 91.0);
	float streak = 0.78 + 0.22 * fine + 0.2 * wide + 0.08 * (broken - 0.5);
	float outer = 1.0 - 0.28 * smoothstep(0.0, size.x, d);
	float foot = 1.0 - 0.22 * smoothstep(size.y * 0.35, size.y, px.y);
	float flicker = 0.75 + 0.25 * noise(vec2(px.y / 260.0, TIME * 0.8));
	vec3 c = plate.rgb * streak * outer * foot;
	// The fire's light over the plate near the map, faint.
	c += fire.rgb * 0.035 * flicker * (1.0 - smoothstep(0.0, 90.0, d));
	float a = plate.a;
	if (d < 1.0) {
		c = line.rgb * (0.75 + 0.25 * flicker);
		a = 0.9;
	} else if (d < face_px + 1.0) {
		// The thickness: lighter iron, lit warm from the map.
		c = vec3(0.13, 0.125, 0.13) * (0.85 + 0.15 * fine) + fire.rgb * 0.07 * flicker;
		a = 1.0;
	} else if (d < face_px + 3.0) {
		// The plate's corner over the face, in shadow.
		c *= 0.45;
	}
	COLOR = vec4(c, a) * tint;
}
