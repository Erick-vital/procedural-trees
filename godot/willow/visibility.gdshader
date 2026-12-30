shader_type spatial;
render_mode unshaded, cull_disabled;
// Pase de medida en reposo. Rojo en el tronco bajo, verde en el follaje,
// azul en el resto de la madera. El fondo y el suelo conservan su color.
uniform bool foliage = false;
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_enable;
varying vec3 local_position;

void vertex() {
	local_position = VERTEX;
}

void fragment() {
	bool low = local_position.y > 0.6 && local_position.y < 4.0 && length(local_position.xz) < 1.65;
	ALBEDO = low ? vec3(1.,0.,0.) : vec3(0.,0.,1.);
	if (foliage) {
		ALBEDO = vec3(0.,1.,0.);
	}
	ALPHA = foliage ? texture(atlas, UV).a : 1.0;
	ALPHA_SCISSOR_THRESHOLD = 0.5;
}
