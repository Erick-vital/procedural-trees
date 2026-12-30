shader_type spatial;
render_mode cull_disabled;
#define LEAVES
#include "res://wind/motion.gdshaderinc"

uniform bool hide_leaves = false;

void fragment() {
	if (hide_leaves) { discard; }
	vec4 paint = texture(atlas, UV);
	ALBEDO = paint.rgb * COLOR.rgb;
	ALPHA = paint.a;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
	ROUGHNESS = 0.95;
}
