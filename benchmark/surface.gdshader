shader_type spatial;
render_mode world_vertex_coords;
uniform vec3 pigment : source_color;
uniform float metal = 0.0;
uniform float gloss = 0.0;
uniform int surface = 0;
varying vec3 pos;
varying vec3 norm;
float hash(vec2 p) {
    vec3 a = fract(vec3(p.xyx)*vec3(.1031,.1030,.0973));
    a += dot(a,a.yzx+33.33);
    return fract((a.x+a.y)*a.z);
}
float noise(vec2 p) {
    vec2 i=floor(p), u=fract(p);
    u=u*u*(3.0-2.0*u);
    return mix(mix(hash(i),hash(i+vec2(1,0)),u.x),
               mix(hash(i+vec2(0,1)),hash(i+vec2(1,1)),u.x),u.y);
}
void vertex() { pos=VERTEX; norm=NORMAL; }
void fragment() {
    vec2 p=abs(norm.y)>.6 ? pos.xz : (abs(norm.x)>.6 ? pos.zy : pos.xy);
    float broad=noise(p*.51)+.38*noise(p*2.7);
    float grit=noise(p*47.);
    vec3 paint=pigment*(.68+.26*broad+.28*grit);
    float r=.84-gloss;
    float m=metal;
    if(surface==1){
        float lanes=1.-smoothstep(.15,.55,abs(abs(pos.x)-2.15));
        float wet=smoothstep(.71,.91,broad+.12*lanes);
        float repair=1.-smoothstep(.005,.026,abs(noise(p*.4+31.)+.04*noise(p*14.)-.52));
        paint*=1.-.39*wet-.31*repair-.09*lanes;
        r=mix(.78,.13,wet);
    } else if(surface==2){
        float drip=noise(p*vec2(8.,.29));
        float rust=smoothstep(.92,1.3,broad+.32*drip+.28*exp(-abs(pos.y)));
        paint=mix(paint,vec3(.28,.071,.022)*(.5+grit),rust);
        m*=1.-rust;
        r+=.24*rust;
    } else if(surface==3){
        float a=sin(p.y*8.+TIME*1.3+noise(p)*5.);
        float b=sin(p.x*3.+p.y*14.-TIME*1.7);
        NORMAL=normalize(NORMAL+mat3(VIEW_MATRIX)*vec3(.045*a,0.,.07*b+.02*a));
        paint*=.8+.14*a+.05*b;
        r=.14;
    } else if(surface==4){
        paint=mix(paint,vec3(.04,.05,.06),smoothstep(.69,.85,grit)*.62);
    }
    ALBEDO=paint;
    ROUGHNESS=clamp(r+.045*(grit-.5),.05,1.);
    METALLIC=m;
}
