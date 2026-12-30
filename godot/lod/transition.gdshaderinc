// Mismo patrón en ambas mallas, incluso en el pase de sombras.
instance uniform vec2 lod_range : instance_index(0) = vec2(0.0, 1.0);

bool visible_pixel(vec2 pixel) {
	float rank = fract(52.982 * fract(dot(floor(pixel), vec2(0.06711, 0.00584))));
	return rank >= lod_range.x && rank < lod_range.y;
}
