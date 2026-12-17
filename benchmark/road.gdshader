shader_type spatial;
render_mode world_vertex_coords;
uniform sampler2D diffuse_map : source_color, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D normal_map : hint_normal, repeat_enable, filter_linear_mipmap_anisotropic;
uniform sampler2D arm_map : repeat_enable, filter_linear_mipmap_anisotropic;
varying vec2 road;
void vertex() {
    road = VERTEX.xz;
}
void fragment() {
    vec2 uv = road / 4.0;
    vec3 arm = texture(arm_map, uv).rgb;
    float tracks = 1.0 - smoothstep(0.13,0.47,abs(abs(road.x)-2.15));
    float pool = texture(arm_map, road.yx/19.0).g;
    float wet = smoothstep(0.25,0.55,1.0-pool+0.12*tracks);
    ALBEDO = texture(diffuse_map,uv).rgb * (1.0-0.38*wet);
    ROUGHNESS = mix(arm.g,0.16,wet);
    AO = arm.r;
    NORMAL_MAP = texture(normal_map,uv).rgb;
    NORMAL_MAP_DEPTH = mix(0.88,0.28,wet);
}
