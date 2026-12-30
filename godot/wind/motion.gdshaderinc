// Un ciclo de 100 s. Las frecuencias enteras permiten envolver el reloj sin saltos.
uniform float seconds = 0.0;
uniform vec2 direction = vec2(1.0, 0.0);
uniform float strength : hint_range(0, 1.5) = 0.0;
uniform float turbulence : hint_range(0, 1) = 0.55;
uniform vec4 layers = vec4(1.0);
uniform sampler2D atlas : source_color, filter_linear_mipmap_anisotropic, repeat_enable;

float response(vec3 weights, float angle) {
	return dot(weights.yz, vec2(sin(angle), cos(angle)));
}

void vertex() {
#ifdef LOD_IMPOSTOR
	if (is_impostor) {
		billboard(VERTEX, UV, MODEL_MATRIX, INV_VIEW_MATRIX, direction, seconds, strength, turbulence);
	} else {
#endif
	// El frente de viento se desplaza entre árboles. Un mismo origen para todo
	// el ejemplar mantiene la interpolación de los tallos y el pase de sombras.
	vec2 origin = MODEL_MATRIX[3].xz;
	float along = dot(origin, direction);
	float t = seconds * (TAU / 100.0);
	float gust = smoothstep(-0.55, 0.92, sin(9.0*t - 0.19*along) +
		0.42*sin(17.0*t - 0.32*along + 1.3));
	float eddy = sin(53.0*t + dot(origin, vec2(0.28, -0.23)));
	float power = strength * (0.56 + 0.55*gust + 0.12*turbulence*eddy);
	float trunk = CUSTOM0.x * layers.x * (0.65 + 0.44*sin(24.0*t - 0.13*along));
	vec3 main_branch = CUSTOM0.yzw * layers.y;
	vec3 twig = CUSTOM1.xyz * layers.z;
	float a = 43.0*t - 0.17*along + turbulence*eddy;
	float b = 83.0*t - 0.27*along + turbulence*sin(37.0*t);
	float slow = response(main_branch, a);
	float fast = response(twig, b);
	float push = trunk + 0.60*main_branch.x + 0.54*slow + 0.54*twig.x + 0.68*fast;
	// La ráfaga inclina la copa en conjunto sin amplificar la vibración.
	push += gust * (0.32*main_branch.x + 0.42*twig.x);
	float side = 0.36*response(main_branch, a+1.57) + 0.47*response(twig, b+1.57);
	vec2 flow = direction*push + vec2(-direction.y, direction.x)*side*(0.34+0.75*turbulence);
	vec3 offset = vec3(flow.x, 0.36*slow + 0.47*fast, flow.y);
	// Árboles verticales, con giro libre en Y y escala uniforme.
	mat3 local = transpose(mat3(MODEL_MATRIX)) / length(MODEL_MATRIX[0].xyz);
	VERTEX += local * offset * power;
#ifdef LEAVES
	// Rotación en torno al tallo más una onda longitudinal firmada.
	float phase = CUSTOM1.w;
	float flutter = sin(279.0*t + phase + turbulence*eddy);
	float wave = sin(161.0*t + 2.0*phase - 0.33*along);
	float amount = power * layers.w;
	float angle = amount * (0.038 + 0.044*wave + (0.015+0.029*turbulence)*flutter);
	vec3 axis = local * vec3(direction.y, 0.0, -direction.x);
	vec3 arm = CUSTOM2.xyz;
	float s = sin(angle);
	float c = cos(angle);
	VERTEX += s*cross(axis, arm) + (1.0-c)*(axis*dot(axis, arm)-arm);
	// El arrastre se anula en el tallo y alcanza la punta de la lámina.
	VERTEX += local * vec3(direction.x, 0.0, direction.y) * (0.085*gust*amount*CUSTOM2.w);
	VERTEX.y += amount * CUSTOM2.w * (0.046*wave + 0.024*flutter);
	NORMAL = c*NORMAL + s*cross(axis, NORMAL) + (1.0-c)*axis*dot(axis, NORMAL);
#endif
#ifdef LOD_IMPOSTOR
	}
#endif
}
