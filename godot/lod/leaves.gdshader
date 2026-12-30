shader_type spatial;
render_mode cull_disabled;
#define LEAVES
#define LOD_IMPOSTOR
#include "impostor.gdshaderinc"
#include "../wind/motion.gdshaderinc"
#include "transition.gdshaderinc"

void fragment() {
	vec4 paint;
	if (is_impostor) {
		paint = texture(distant_atlas, UV);
		ALBEDO = vec3(0.0);
		EMISSION = paint.rgb;
		SPECULAR = 0.0;
		ALPHA_SCISSOR_THRESHOLD = 0.42;
	} else {
		paint = texture(atlas, UV);
		ALBEDO = paint.rgb * COLOR.rgb * vec3(1.07, 1.065, 1.0);
		EMISSION = vec3(0.0);
		SPECULAR = 0.5;
		ALPHA_SCISSOR_THRESHOLD = 0.5;
	}
	if (!visible_pixel(FRAGCOORD.xy)) { discard; }
	ALPHA = paint.a;
	ROUGHNESS = 0.95;
}
