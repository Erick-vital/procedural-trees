shader_type spatial;
render_mode cull_disabled;
#define LEAVES
#include "motion.gdshaderinc"

void fragment() {
	vec4 paint = texture(atlas, UV);
	ALBEDO = paint.rgb * COLOR.rgb * vec3(1.07, 1.065, 1.0);
	ALPHA = paint.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.95;
}
