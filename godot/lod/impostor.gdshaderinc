instance uniform bool is_impostor : instance_index(1) = false;
uniform sampler2D distant_atlas : source_color, filter_linear_mipmap, repeat_disable;

void billboard(inout vec3 point, inout vec2 uv, mat4 model, mat4 camera, vec2 flow,
		float clock, float wind, float noise_amount) {
	// La cámara de cada pase elige la vista del atlas en coordenadas del árbol.
	mat3 local = transpose(mat3(model)) / length(model[0].xyz);
	vec3 view_dir = local * camera[2].xyz;
	float yaw = atan(view_dir.x, view_dir.z);
	float index = mod(floor(yaw * 16.0 / TAU + 0.5), 16.0);
	vec2 cell = vec2(mod(index, 4.0), floor(index / 4.0));
	uv = (cell + uv)*0.25;
	point.xz = vec2(cos(yaw), -sin(yaw)) * point.x;
	float along = dot(model[3].xz, flow);
	float t = clock * (TAU / 100.0);
	float gust = smoothstep(-0.55, 0.92, sin(9.0*t - 0.19*along) +
		0.42*sin(17.0*t - 0.32*along + 1.3));
	float bend = wind * (0.09 + 0.31*gust + noise_amount*0.04*sin(53.0*t));
	point += local * vec3(flow.x, 0.0, flow.y) * (bend*point.y/11.0);
}
