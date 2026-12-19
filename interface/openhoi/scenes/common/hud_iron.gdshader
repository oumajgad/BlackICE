shader_type canvas_item;
// BlackICE's iron for a plate of the in-game interface laid over the map: brushed vertical streaks, lighter towards the
// edges that face the map, which catch a little of the fires' light over a red hairline; a corner cut at 45 degrees; and
// the plate's shadow falling on the map beyond those edges. Shared by the interface's scenes
// (interface/openhoi/scenes/common/).
// size is the rectangle in pixels. open says which edges face the map - x left, y top, z right, w bottom, 1 where they
// do: the plate stops 'shadow' pixels short of each, its shadow falling there instead. The cut is at the corner 'corner'
// (0 upper left, 1 upper right, 2 lower right, 3 lower left), 'cut' pixels along each edge.
uniform vec2 size = vec2(1920.0, 84.0);
uniform vec4 open = vec4(0.0, 0.0, 0.0, 1.0);
uniform float shadow = 24.0;
uniform float cut = 0.0;
uniform float corner = 2.0;
uniform float lit = 0.0;            // a warm light over the plate, nought to one
uniform float face_px = 3.0;        // the plate's thickness, showing along the edges that face the map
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
	vec2 lo = vec2(open.x, open.y) * shadow;
	vec2 hi = size - vec2(open.z, open.w) * shadow;
	// Distances inside the plate from each edge; large for an edge that does not face the map.
	float far = 100000.0;
	float dl = px.x - lo.x;
	float dt = px.y - lo.y;
	float dr = hi.x - px.x;
	float db = hi.y - px.y;
	float m = min(min(mix(far, dl, open.x), mix(far, dt, open.y)), min(mix(far, dr, open.z), mix(far, db, open.w)));
	// The cut corner: how far inside its diagonal.
	vec2 at = corner < 0.5 ? lo : (corner < 1.5 ? vec2(hi.x, lo.y) : (corner < 2.5 ? hi : vec2(lo.x, hi.y)));
	vec2 into = corner < 0.5 ? px - at : (corner < 1.5 ? vec2(at.x - px.x, px.y - at.y) : (corner < 2.5 ? at - px : vec2(px.x - at.x, at.y - px.y)));
	float diag = (into.x + into.y - cut) * 0.7071;
	if (cut <= 0.0) {
		diag = far;
	}
	float inside = min(min(min(dl, dt), min(dr, db)), diag);
	// Beyond the plate, its shadow on the map, deepest under its edge.
	float s = 1.0 - smoothstep(0.0, shadow, -inside);
	vec4 shade = vec4(0.0, 0.0, 0.0, 0.62 * pow(s, 1.6));
	float fine = hash(floor(px.x));
	float wide = hash(floor(px.x / 3.0) + 17.0);
	float broken = hash(floor(px.x) * 0.37 + floor(px.y / 41.0) * 91.0);
	float streak = 0.8 + 0.2 * fine + 0.18 * wide + 0.07 * (broken - 0.5);
	float edge = min(m, diag);
	// Darker away from the map, as the light comes off it.
	float away = 1.0 - 0.28 * smoothstep(0.0, 56.0, edge);
	vec3 c = plate.rgb * streak * away;
	float flicker = 0.7 + 0.3 * noise(vec2((px.x + px.y) / 240.0, TIME * 0.7));
	c += fire.rgb * 0.035 * (1.0 - smoothstep(0.0, 16.0, edge)) * flicker;
	c += fire.rgb * 0.05 * lit;
	// The edge, as a plate of some thickness seen from above: the top's lip catching the light, then the plate's narrow
	// face below it, darker and warmed by the fires out on the map, and the red hairline on its corner.
	float lip = (1.0 - smoothstep(0.0, 1.2, abs(edge - face_px - 0.6)));
	c += vec3(0.075, 0.068, 0.062) * lip;
	vec3 side = plate.rgb * (0.5 + 0.15 * fine) + fire.rgb * 0.07 * flicker;
	c = mix(c, side, (1.0 - smoothstep(face_px - 0.5, face_px + 0.3, edge)) * step(1.0, edge));
	c = mix(c, line.rgb, 1.0 - smoothstep(0.0, 1.1, edge));
	COLOR = (inside < 0.0 ? shade : vec4(c, plate.a)) * tint;
}
