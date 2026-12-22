// Shader for the sculpted characters (tools/sculpt): baked albedo, normal, occlusion /
// roughness / metal and glow maps, plus the states the unit view drives. Uniform names match
// character.gdshader, so UnitView treats both alike.
//   albedo      a tint over the whole body (white = as painted; variants and the Turned darken it)
//   team_color  repaints the texels whose albedo alpha marks them as the player's colour
//   glow map    r = the player's light, g = the Bloom (teal), b = lamps and heat (amber)
//   infection   teal veins that spread over the surface as the value rises (0..1)
//   flash       hit / heal flash
shader_type spatial;

uniform vec3 albedo : source_color = vec3(1.0);
uniform vec3 team_color : source_color = vec3(0.34, 0.39, 0.23);
uniform vec3 emission_color : source_color = vec3(0.66, 0.77, 0.43);   // the player's light
uniform vec3 bloom_color : source_color = vec3(0.12, 0.95, 0.76);
uniform vec3 lamp_color : source_color = vec3(1.0, 0.52, 0.14);
uniform float emission_energy = 1.7;
uniform float bloom_energy = 2.6;
uniform float lamp_energy = 3.0;
uniform float pulse = 0.18;
uniform float rim = 0.3;
uniform vec3 rim_color : source_color = vec3(0.45, 0.62, 0.68);
uniform float infection = 0.0;
uniform vec3 vein_color : source_color = vec3(0.18, 0.95, 0.78);
uniform float vein_energy = 2.4;
uniform float flash = 0.0;
uniform vec3 flash_color : source_color = vec3(1.0);
uniform sampler2D albedo_tex : source_color, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D normal_tex : hint_normal, filter_linear_mipmap_anisotropic, repeat_disable;
uniform sampler2D orm_tex : filter_linear_mipmap, repeat_disable;
uniform sampler2D glow_tex : filter_linear_mipmap, repeat_disable;

varying vec3 rest_pos;

float hash3(vec3 p) {
	p = fract(p * 0.3183099 + 0.1);
	p *= 17.0;
	return fract(p.x * p.y * p.z * (p.x + p.y + p.z));
}

float noise3(vec3 x) {
	vec3 i = floor(x);
	vec3 f = fract(x);
	f = f * f * (3.0 - 2.0 * f);
	return mix(mix(mix(hash3(i), hash3(i + vec3(1, 0, 0)), f.x),
				mix(hash3(i + vec3(0, 1, 0)), hash3(i + vec3(1, 1, 0)), f.x), f.y),
			mix(mix(hash3(i + vec3(0, 0, 1)), hash3(i + vec3(1, 0, 1)), f.x),
				mix(hash3(i + vec3(0, 1, 1)), hash3(i + vec3(1, 1, 1)), f.x), f.y), f.z);
}

void vertex() {
	rest_pos = (COLOR.rgb - vec3(0.5, 0.5, 0.0)) * vec3(2.0, 2.0, 2.5);
}

void fragment() {
	vec4 a = texture(albedo_tex, UV);
	vec3 orm = texture(orm_tex, UV).rgb;
	vec3 glow = texture(glow_tex, UV).rgb;
	float team = clamp((a.a - 0.15) / 0.85, 0.0, 1.0);
	// team texels are painted in greys around 0.5: that shading multiplies the player's colour
	vec3 col = mix(a.rgb * albedo, a.rgb * team_color * 2.3, team);
	float beat = 1.0 + pulse * sin(TIME * 2.6 + rest_pos.z * 5.0);
	vec3 emit = emission_color * emission_color * emission_energy * glow.r   // squared: keeps its hue when bright
		+ bloom_color * bloom_energy * glow.g * beat
		+ lamp_color * lamp_energy * glow.b;
	if (infection > 0.0) {
		vec3 p = rest_pos;
		float spread = noise3(p * 2.6 + 11.0) * 0.6 + noise3(p * 5.5 + 3.0) * 0.4;
		float mask = smoothstep(spread - 0.1, spread + 0.05, infection * 1.1 - 0.2);
		float n = noise3(p * 13.0) * 0.7 + noise3(p * 27.0) * 0.3;
		float vein = pow(1.0 - abs(n * 2.0 - 1.0), 26.0) * mask;
		col = mix(col, col * vec3(0.55, 0.78, 0.72), mask * 0.35);
		emit += vein_color * vein * vein_energy * (0.8 + 0.2 * sin(TIME * 2.4 + p.z * 9.0));
	}
	ALBEDO = col;
	NORMAL_MAP = texture(normal_tex, UV).rgb;
	AO = orm.r;
	AO_LIGHT_AFFECT = 0.35;
	ROUGHNESS = orm.g;
	METALLIC = orm.b;
	float fres = pow(1.0 - clamp(dot(NORMAL, VIEW), 0.0, 1.0), 3.0);
	emit += rim_color * fres * rim * orm.r;
	emit += flash_color * flash;
	EMISSION = emit;
}
