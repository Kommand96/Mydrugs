// tempi di un passo del Brain in WebAssembly SIMD (f32): previsione dell'ingresso + aggiornamento NLMS + richiamo KV + modello di sé
#include <wasm_simd128.h>
#define E __attribute__((export_name("passo"))) 
extern unsigned char __heap_base;
__attribute__((export_name("base"))) int base(void){return (int)&__heap_base;}
static inline float dot(const float*a,const float*b,int n){v128_t s=wasm_f32x4_splat(0),t=s,u=s,w=s;for(int i=0;i<n;i+=16){s=wasm_f32x4_add(s,wasm_f32x4_mul(wasm_v128_load(a+i),wasm_v128_load(b+i)));t=wasm_f32x4_add(t,wasm_f32x4_mul(wasm_v128_load(a+i+4),wasm_v128_load(b+i+4)));u=wasm_f32x4_add(u,wasm_f32x4_mul(wasm_v128_load(a+i+8),wasm_v128_load(b+i+8)));w=wasm_f32x4_add(w,wasm_f32x4_mul(wasm_v128_load(a+i+12),wasm_v128_load(b+i+12)));}s=wasm_f32x4_add(wasm_f32x4_add(s,t),wasm_f32x4_add(u,w));return wasm_f32x4_extract_lane(s,0)+wasm_f32x4_extract_lane(s,1)+wasm_f32x4_extract_lane(s,2)+wasm_f32x4_extract_lane(s,3);}
static inline void axpy(float*y,const float*x,float a,int n){v128_t q=wasm_f32x4_splat(a);for(int i=0;i<n;i+=8){wasm_v128_store(y+i,wasm_f32x4_add(wasm_v128_load(y+i),wasm_f32x4_mul(q,wasm_v128_load(x+i))));wasm_v128_store(y+i+4,wasm_f32x4_add(wasm_v128_load(y+i+4),wasm_f32x4_mul(q,wasm_v128_load(x+i+4))));}}
E float passo(float*P,float*K,float*H,float*s,float*o,int d,int m,int kv,int sto,int iter){float r=0;
 for(int i=0;i<m;i++){float p=dot(P+(long)i*d,s,d);axpy(P+(long)i*d,s,1e-6f*(p+.01f),d);r+=p;}
 for(int i=0;i<kv;i++){float p=dot(K+(long)i*d,s,d);axpy(o,K+(long)i*d,1e-4f*p,d);}
 for(int t=0;t<iter;t++)for(int i=0;i<sto;i++){float p=dot(H+(long)i*d,s,d);axpy(o,H+(long)i*d,1e-4f*p,d);} return r+o[3];}
