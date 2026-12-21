shader_type canvas_item;
// A technology's photo in the tones of an old print: its colour drawn out, warmed a little, its contrast kept
// (interface/openhoi/scenes/tech_detail.tscn; written by tools/openhoi/ui/make_tech_scenes.py).
void fragment() {
	vec4 c = texture(TEXTURE, UV);
	float lum = dot(c.rgb, vec3(0.299, 0.587, 0.114));
	vec3 print = mix(vec3(0.05, 0.05, 0.06), vec3(0.93, 0.89, 0.8), smoothstep(0.04, 0.92, lum));
	COLOR = vec4(mix(print, c.rgb, 0.12), c.a * COLOR.a);
}
