shader_type spatial;
render_mode cull_disabled;
#include "../wind/motion.gdshaderinc"
#include "transition.gdshaderinc"

void fragment() {
	if (!visible_pixel(FRAGCOORD.xy)) { discard; }
	ALBEDO = texture(atlas, UV).rgb * COLOR.rgb;
	ROUGHNESS = 0.95;
}
