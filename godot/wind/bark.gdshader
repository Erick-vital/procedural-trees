shader_type spatial;
render_mode cull_disabled;
#include "motion.gdshaderinc"

void fragment() {
	ALBEDO = texture(atlas, UV).rgb * COLOR.rgb;
	ROUGHNESS = 0.95;
}
