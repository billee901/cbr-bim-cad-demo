import{U as en,N as nn,K as ie,v as rn,Q as oe,Z as an,V as on,L as ln,D as sn,X as cn}from"./three-renderer-CgPFtTnb.js";import{_ as dn,f as un,o as fn,a2 as Ct,y,E as ut,a3 as j,a4 as mn,a5 as V,a6 as gn,a7 as hn,B as pn,q as wn,z as yn,M as bn,a8 as Xt,v as vn,a9 as xn,aa as An,ab as kn,ac as Mn,ad as Cn,ae as Yt,af as Ln,ag as Sn,ah as zn,ai as Pn,aj as In,ak as jn,al as $n,am as Bn,an as Un,ao as Hn,ap as Tn,aq as Dn,ar as Vn,as as Fn,at as Rn,au as _n,av as On,m as F,aw as wt,ax as ze,ay as En,az as yt,aA as Nn,aB as Zn,aC as Xn,aD as Yn}from"./cad-simple-viewer-CkS-TA2t.js";const Pe="HtmlPlugin",Ie=["-chtml","chtml"];function Wa(t){t.registerLazyPlugin({name:Pe,triggers:[...Ie],loader:async()=>{const{createHtmlPlugin:e}=await dn(async()=>{const{createHtmlPlugin:n}=await Promise.resolve().then(()=>Xa);return{createHtmlPlugin:n}},void 0,import.meta.url);return e()}})}const ot=2;var P=Uint8Array,z=Uint16Array,Gt=Int32Array,Wt=new P([0,0,0,0,0,0,0,0,1,1,1,1,2,2,2,2,3,3,3,3,4,4,4,4,5,5,5,5,0,0,0,0]),Kt=new P([0,0,0,0,1,1,2,2,3,3,4,4,5,5,6,6,7,7,8,8,9,9,10,10,11,11,12,12,13,13,0,0]),le=new P([16,17,18,0,8,7,9,6,10,5,11,4,12,3,13,2,14,1,15]),je=function(t,e){for(var n=new z(31),r=0;r<31;++r)n[r]=e+=1<<t[r-1];for(var a=new Gt(n[30]),r=1;r<30;++r)for(var i=n[r];i<n[r+1];++i)a[i]=i-n[r]<<5|r;return{b:n,r:a}},$e=je(Wt,2),Gn=$e.b,$t=$e.r;Gn[28]=258,$t[258]=28;var Wn=je(Kt,0),se=Wn.r,Bt=new z(32768);for(var b=0;b<32768;++b){var G=(b&43690)>>1|(b&21845)<<1;G=(G&52428)>>2|(G&13107)<<2,G=(G&61680)>>4|(G&3855)<<4,Bt[b]=((G&65280)>>8|(G&255)<<8)>>1}var ft=(function(t,e,n){for(var r=t.length,a=0,i=new z(e);a<r;++a)t[a]&&++i[t[a]-1];var o=new z(e);for(a=1;a<e;++a)o[a]=o[a-1]+i[a-1]<<1;var l;if(n){l=new z(1<<e);var s=15-e;for(a=0;a<r;++a)if(t[a])for(var c=a<<4|t[a],d=e-t[a],u=o[t[a]-1]++<<d,f=u|(1<<d)-1;u<=f;++u)l[Bt[u]>>s]=c}else for(l=new z(r),a=0;a<r;++a)t[a]&&(l[a]=Bt[o[t[a]-1]++]>>15-t[a]);return l}),J=new P(288);for(var b=0;b<144;++b)J[b]=8;for(var b=144;b<256;++b)J[b]=9;for(var b=256;b<280;++b)J[b]=7;for(var b=280;b<288;++b)J[b]=8;var mt=new P(32);for(var b=0;b<32;++b)mt[b]=5;var Kn=ft(J,9,0),qn=ft(mt,5,0),Be=function(t){return(t+7)/8|0},Ue=function(t,e,n){return(n==null||n>t.length)&&(n=t.length),new P(t.subarray(e,n))},Z=function(t,e,n){n<<=e&7;var r=e/8|0;t[r]|=n,t[r+1]|=n>>8},ct=function(t,e,n){n<<=e&7;var r=e/8|0;t[r]|=n,t[r+1]|=n>>8,t[r+2]|=n>>16},Lt=function(t,e){for(var n=[],r=0;r<t.length;++r)t[r]&&n.push({s:r,f:t[r]});var a=n.length,i=n.slice();if(!a)return{t:Te,l:0};if(a==1){var o=new P(n[0].s+1);return o[n[0].s]=1,{t:o,l:1}}n.sort(function(I,U){return I.f-U.f}),n.push({s:-1,f:25001});var l=n[0],s=n[1],c=0,d=1,u=2;for(n[0]={s:-1,f:l.f+s.f,l,r:s};d!=a-1;)l=n[n[c].f<n[u].f?c++:u++],s=n[c!=d&&n[c].f<n[u].f?c++:u++],n[d++]={s:-1,f:l.f+s.f,l,r:s};for(var f=i[0].s,r=1;r<a;++r)i[r].s>f&&(f=i[r].s);var g=new z(f+1),p=Ut(n[d-1],g,0);if(p>e){var r=0,m=0,x=p-e,R=1<<x;for(i.sort(function(U,C){return g[C.s]-g[U.s]||U.f-C.f});r<a;++r){var N=i[r].s;if(g[N]>e)m+=R-(1<<p-g[N]),g[N]=e;else break}for(m>>=x;m>0;){var W=i[r].s;g[W]<e?m-=1<<e-g[W]++-1:++r}for(;r>=0&&m;--r){var B=i[r].s;g[B]==e&&(--g[B],++m)}p=e}return{t:new P(g),l:p}},Ut=function(t,e,n){return t.s==-1?Math.max(Ut(t.l,e,n+1),Ut(t.r,e,n+1)):e[t.s]=n},ce=function(t){for(var e=t.length;e&&!t[--e];);for(var n=new z(++e),r=0,a=t[0],i=1,o=function(s){n[r++]=s},l=1;l<=e;++l)if(t[l]==a&&l!=e)++i;else{if(!a&&i>2){for(;i>138;i-=138)o(32754);i>2&&(o(i>10?i-11<<5|28690:i-3<<5|12305),i=0)}else if(i>3){for(o(a),--i;i>6;i-=6)o(8304);i>2&&(o(i-3<<5|8208),i=0)}for(;i--;)o(a);i=1,a=t[l]}return{c:n.subarray(0,r),n:e}},dt=function(t,e){for(var n=0,r=0;r<e.length;++r)n+=t[r]*e[r];return n},He=function(t,e,n){var r=n.length,a=Be(e+2);t[a]=r&255,t[a+1]=r>>8,t[a+2]=t[a]^255,t[a+3]=t[a+1]^255;for(var i=0;i<r;++i)t[a+i+4]=n[i];return(a+4+r)*8},de=function(t,e,n,r,a,i,o,l,s,c,d){Z(e,d++,n),++a[256];for(var u=Lt(a,15),f=u.t,g=u.l,p=Lt(i,15),m=p.t,x=p.l,R=ce(f),N=R.c,W=R.n,B=ce(m),I=B.c,U=B.n,C=new z(19),w=0;w<N.length;++w)++C[N[w]&31];for(var w=0;w<I.length;++w)++C[I[w]&31];for(var h=Lt(C,7),L=h.t,Q=h.l,S=19;S>4&&!L[le[S-1]];--S);var tt=c+5<<3,H=dt(a,J)+dt(i,mt)+o,T=dt(a,f)+dt(i,m)+o+14+3*S+dt(C,L)+2*C[16]+3*C[17]+7*C[18];if(s>=0&&tt<=H&&tt<=T)return He(e,d,t.subarray(s,s+c));var _,A,D,Y;if(Z(e,d,1+(T<H)),d+=2,T<H){_=ft(f,g,0),A=f,D=ft(m,x,0),Y=m;var xt=ft(L,Q,0);Z(e,d,W-257),Z(e,d+5,U-1),Z(e,d+10,S-4),d+=14;for(var w=0;w<S;++w)Z(e,d+3*w,L[le[w]]);d+=3*S;for(var O=[N,I],st=0;st<2;++st)for(var et=O[st],w=0;w<et.length;++w){var E=et[w]&31;Z(e,d,xt[E]),d+=L[E],E>15&&(Z(e,d,et[w]>>5&127),d+=et[w]>>12)}}else _=Kn,A=J,D=qn,Y=mt;for(var w=0;w<l;++w){var k=r[w];if(k>255){var E=k>>18&31;ct(e,d,_[E+257]),d+=A[E+257],E>7&&(Z(e,d,k>>23&31),d+=Wt[E]);var nt=k&31;ct(e,d,D[nt]),d+=Y[nt],nt>3&&(ct(e,d,k>>5&8191),d+=Kt[nt])}else ct(e,d,_[k]),d+=A[k]}return ct(e,d,_[256]),d+A[256]},Jn=new Gt([65540,131080,131088,131104,262176,1048704,1048832,2114560,2117632]),Te=new P(0),Qn=function(t,e,n,r,a,i){var o=i.z||t.length,l=new P(r+o+5*(1+Math.ceil(o/7e3))+a),s=l.subarray(r,l.length-a),c=i.l,d=(i.r||0)&7;if(e){d&&(s[0]=i.r>>3);for(var u=Jn[e-1],f=u>>13,g=u&8191,p=(1<<n)-1,m=i.p||new z(32768),x=i.h||new z(p+1),R=Math.ceil(n/3),N=2*R,W=function(Mt){return(t[Mt]^t[Mt+1]<<R^t[Mt+2]<<N)&p},B=new Gt(25e3),I=new z(288),U=new z(32),C=0,w=0,h=i.i||0,L=0,Q=i.w||0,S=0;h+2<o;++h){var tt=W(h),H=h&32767,T=x[tt];if(m[H]=T,x[tt]=H,Q<=h){var _=o-h;if((C>7e3||L>24576)&&(_>423||!c)){d=de(t,s,0,B,I,U,w,L,S,h-S,d),L=C=w=0,S=h;for(var A=0;A<286;++A)I[A]=0;for(var A=0;A<30;++A)U[A]=0}var D=2,Y=0,xt=g,O=H-T&32767;if(_>2&&tt==W(h-O))for(var st=Math.min(f,_)-1,et=Math.min(32767,h),E=Math.min(258,_);O<=et&&--xt&&H!=T;){if(t[h+D]==t[h+D-O]){for(var k=0;k<E&&t[h+k]==t[h+k-O];++k);if(k>D){if(D=k,Y=O,k>st)break;for(var nt=Math.min(O,k-2),ee=0,A=0;A<nt;++A){var At=h-O+A&32767,tn=m[At],ne=At-tn&32767;ne>ee&&(ee=ne,T=At)}}}H=T,T=m[H],O+=H-T&32767}if(Y){B[L++]=268435456|$t[D]<<18|se[Y];var re=$t[D]&31,ae=se[Y]&31;w+=Wt[re]+Kt[ae],++I[257+re],++U[ae],Q=h+D,++C}else B[L++]=t[h],++I[t[h]]}}for(h=Math.max(h,Q);h<o;++h)B[L++]=t[h],++I[t[h]];d=de(t,s,c,B,I,U,w,L,S,h-S,d),c||(i.r=d&7|s[d/8|0]<<3,d-=7,i.h=x,i.p=m,i.i=h,i.w=Q)}else{for(var h=i.w||0;h<o+c;h+=65535){var kt=h+65535;kt>=o&&(s[d/8|0]=c,kt=o),d=He(s,d+1,t.subarray(h,kt))}i.i=o}return Ue(l,0,r+Be(d)+a)},tr=(function(){for(var t=new Int32Array(256),e=0;e<256;++e){for(var n=e,r=9;--r;)n=(n&1&&-306674912)^n>>>1;t[e]=n}return t})(),er=function(){var t=-1;return{p:function(e){for(var n=t,r=0;r<e.length;++r)n=tr[n&255^e[r]]^n>>>8;t=n},d:function(){return~t}}},nr=function(t,e,n,r,a){if(!a&&(a={l:1},e.dictionary)){var i=e.dictionary.subarray(-32768),o=new P(i.length+t.length);o.set(i),o.set(t,i.length),t=o,a.w=i.length}return Qn(t,e.level==null?6:e.level,e.mem==null?a.l?Math.ceil(Math.max(8,Math.min(13,Math.log(t.length)))*1.5):20:12+e.mem,n,r,a)},Ht=function(t,e,n){for(;n;++e)t[e]=n,n>>>=8},rr=function(t,e){var n=e.filename;if(t[0]=31,t[1]=139,t[2]=8,t[8]=e.level<2?4:e.level==9?2:0,t[9]=3,e.mtime!=0&&Ht(t,4,Math.floor(new Date(e.mtime||Date.now())/1e3)),n){t[3]=8;for(var r=0;r<=n.length;++r)t[r+10]=n.charCodeAt(r)}},ar=function(t){return 10+(t.filename?t.filename.length+1:0)};function ir(t,e){e||(e={});var n=er(),r=t.length;n.p(t);var a=nr(t,e,ar(e),8),i=a.length;return rr(a,e),Ht(a,i-8,n.d()),Ht(a,i-4,r),a}var ue=typeof TextEncoder<"u"&&new TextEncoder,or=typeof TextDecoder<"u"&&new TextDecoder,lr=0;try{or.decode(Te,{stream:!0}),lr=1}catch{}function sr(t,e){var n;if(ue)return ue.encode(t);for(var r=t.length,a=new P(t.length+(t.length>>1)),i=0,o=function(d){a[i++]=d},n=0;n<r;++n){if(i+5>a.length){var l=new P(i+8+(r-n<<1));l.set(a),a=l}var s=t.charCodeAt(n);s<128||e?o(s):s<2048?(o(192|s>>6),o(128|s&63)):s>55295&&s<57344?(s=65536+(s&1047552)|t.charCodeAt(++n)&1023,o(240|s>>18),o(128|s>>12&63),o(128|s>>6&63),o(128|s&63)):(o(224|s>>12),o(128|s>>6&63),o(128|s&63))}return Ue(a,0,i)}const De="gzip";function Ve(t){return{bytes:ir(t),compression:De}}const cr=1480934209,fe=1,me=2,ge=4,he=8,pe=1,we=2,ye=4,be=8,ve=16,dr=32;function Fe(t){if(t.version!==ot)throw new Error(`Unsupported snapshot version: ${t.version}`);const e=new gr;e.writeU32(cr),e.writeU8(ot),e.writeU8(0),e.writeU8(0),e.writeU8(0),e.writeJson(t.meta),e.writeJson(t.layers),e.writeString(t.activeLayoutBtrId),e.writeU32(t.layouts.length);for(const n of t.layouts)ur(e,n);return e.toUint8Array()}function ur(t,e){t.writeString(e.btrId),t.writeString(e.name),t.writeU8(e.isModelSpace?1:0),t.writeJson(e.osnap??null),t.writeU32(e.lineBatches.length);for(const n of e.lineBatches)fr(t,n);t.writeU32(e.meshBatches.length);for(const n of e.meshBatches)mr(t,n)}function fr(t,e){t.writeString(e.layer),t.writeU32(e.color>>>0),t.writeF64(e.offset[0]),t.writeF64(e.offset[1]),t.writeF64(e.offset[2]),t.writeFloat32Array(e.positions);let n=0;e.indices&&e.indices.length>0&&(n|=fe),e.linePattern&&(n|=me),e.lineDistances&&e.lineDistances.length>0&&(n|=ge),e.lineWidth!=null&&e.lineWidth>0&&(n|=he),t.writeU8(n),n&fe&&t.writeUint32Array(e.indices),n&me&&t.writeJson(e.linePattern),n&ge&&t.writeFloat32Array(e.lineDistances),n&he&&t.writeF32(e.lineWidth)}function mr(t,e){t.writeString(e.layer),t.writeU32(e.color>>>0),t.writeF64(e.offset[0]),t.writeF64(e.offset[1]),t.writeF64(e.offset[2]),t.writeFloat32Array(e.positions);let n=0;e.indices&&e.indices.length>0&&(n|=pe),e.hatchPattern&&(n|=we),e.gradientFill&&(n|=ye),e.gradientPositions&&e.gradientPositions.length>0&&(n|=be),e.side!=null&&(n|=ve),e.points&&(n|=dr),t.writeU8(n),n&pe&&t.writeUint32Array(e.indices),n&we&&t.writeJson(e.hatchPattern),n&ye&&t.writeJson(e.gradientFill),n&be&&t.writeFloat32Array(e.gradientPositions),n&ve&&t.writeU8(e.side)}class gr{constructor(){this.chunks=[],this.length=0}writeU8(e){const n=new Uint8Array(1);n[0]=e&255,this.chunks.push(n),this.length+=1}writeU32(e){const n=new Uint8Array(4);new DataView(n.buffer).setUint32(0,e>>>0,!0),this.chunks.push(n),this.length+=4}writeF32(e){const n=new Uint8Array(4);new DataView(n.buffer).setFloat32(0,e,!0),this.chunks.push(n),this.length+=4}writeF64(e){const n=new Uint8Array(8);new DataView(n.buffer).setFloat64(0,e,!0),this.chunks.push(n),this.length+=8}writeBytes(e){this.chunks.push(e),this.length+=e.length}writeString(e){const n=sr(e);this.writeU32(n.length),this.writeBytes(n)}writeJson(e){this.writeString(JSON.stringify(e))}writeFloat32Array(e){this.alignTo(4);const n=new Uint8Array(e.buffer,e.byteOffset,e.byteLength);this.writeU32(n.length),this.writeBytes(n)}writeUint32Array(e){this.alignTo(4);const n=new Uint8Array(e.buffer,e.byteOffset,e.byteLength);this.writeU32(n.length),this.writeBytes(n)}alignTo(e){const n=this.length%e;if(n===0)return;const r=e-n;for(let a=0;a<r;a++)this.writeU8(0)}toUint8Array(){const e=new Uint8Array(this.length);let n=0;for(const r of this.chunks)e.set(r,n),n+=r.length;return e}}const hr="application/vnd.mlightcad.acex-snapshot+binary";function Re(t){if(t.version!==ot)throw new Error(`Unsupported snapshot version: ${t.version}`);const e=Fe(t),n=Ve(e);return{payload:pr(n.bytes),compression:n.compression}}function _e(){return hr}function pr(t){let e="";for(let n=0;n<t.length;n++)e+=String.fromCharCode(t[n]);return btoa(e)}function lt(t,e,n){if(n<=0)return new Float32Array(0);const r=new Float32Array(n);for(let a=0;a<n;a++)r[a]=t[e+a];return r}function wr(t,e,n){if(n<=0)return new Uint32Array(0);const r=new Uint32Array(n);for(let a=0;a<n;a++)r[a]=t[e+a];return r}function Oe(t,e){if(e.length===0)return{positions:t,indices:e};let n=0;for(let a=0;a<e.length;a++){const i=e[a];i>n&&(n=i)}const r=(n+1)*3;return r>=t.length?{positions:t,indices:e}:{positions:lt(t,0,r),indices:e}}function xe(t,e){return t+e}const rt={x:0,y:0,z:0};function yr(t){t.updateMatrixWorld(!0);const e=t.matrixWorld.elements;return rt.x=e[12],rt.y=e[13],rt.z=e[14],[rt.x,rt.y,rt.z]}function br(t,e){const n=e.elements,r=t.positions;if(r.length===0)return{positions:new Float32Array(0),indices:t.indices};const a=new Float32Array(r.length);for(let i=0;i<r.length;i+=3){const o=r[i],l=r[i+1],s=r[i+2];a[i]=n[0]*o+n[4]*l+n[8]*s+n[12],a[i+1]=n[1]*o+n[5]*l+n[9]*s+n[13],a[i+2]=n[2]*o+n[6]*l+n[10]*s+n[14]}return{positions:a,indices:t.indices?new Uint32Array(t.indices):void 0}}function vr(t){const e=t.positions;if(e.length<3)return{slice:t,offset:[0,0,0]};let n=1/0,r=1/0,a=1/0,i=-1/0,o=-1/0,l=-1/0;for(let d=0;d<e.length;d+=3){const u=e[d],f=e[d+1],g=e[d+2];n=Math.min(n,u),r=Math.min(r,f),a=Math.min(a,g),i=Math.max(i,u),o=Math.max(o,f),l=Math.max(l,g)}const s=[(n+i)/2,(r+o)/2,(a+l)/2],c=new Float32Array(e.length);for(let d=0;d<e.length;d+=3)c[d]=e[d]-s[0],c[d+1]=e[d+1]-s[1],c[d+2]=e[d+2]-s[2];return{slice:{positions:c,indices:t.indices?new Uint32Array(t.indices):void 0},offset:s}}function xr(t,e,n={}){t.updateMatrixWorld(!0);const r=br(e,t.matrixWorld);return n.preserveWorldSpaceForPatternFill?{slice:r,offset:[0,0,0]}:vr(r)}function qt(t){const e=t;if(e.isShaderMaterial===!0||t.type==="ShaderMaterial")return e}function Ar(t){var e;const n=qt(t);if(!n)return;const r=n.uniforms.pattern,a=n.uniforms.patternLength;if(!r||!a)return;const i=r.value;if(!(!Array.isArray(i)||i.length===0))return{pattern:[...i],patternLength:Number(a.value),viewportScale:Number(((e=n.uniforms.u_viewportScale)==null?void 0:e.value)??1)}}function kr(t){var e;const n=qt(t);if(!n)return;const r=n.uniforms.u_patternLines;if(!r)return;const a=r.value;if(!(!Array.isArray(a)||a.length===0))return{patternAngle:Number(((e=n.uniforms.u_patternAngle)==null?void 0:e.value)??0),patternLines:a.map(Cr)}}function Mr(t){var e,n,r,a,i;const o=qt(t);if(!o||o.uniforms.u_patternLines)return;const l=(e=o.uniforms.u_startColor)==null?void 0:e.value,s=(n=o.uniforms.u_endColor)==null?void 0:n.value,c=o.uniforms.u_gradientType;if(!(!(l!=null&&l.getHex)||c==null))return{startColor:l.getHex(),endColor:((r=s==null?void 0:s.getHex)==null?void 0:r.call(s))??l.getHex(),angle:Number(((a=o.uniforms.u_angle)==null?void 0:a.value)??0),shift:Number(((i=o.uniforms.u_shift)==null?void 0:i.value)??0),gradientType:Number(c.value)}}function Cr(t){return{angle:t.angle,base:[t.base.x,t.base.y],offset:[t.offset.x,t.offset.y],dashLengths:[...t.dashLengths],patternLength:t.patternLength}}function Ee(t){const e=t.length/3;if(e<2)return new Float32Array(0);const n=new Float32Array(e);for(let r=0;r<e;r+=2){r===0?n[r]=0:n[r]=n[r-1];const a=t[r*3],i=t[r*3+1],o=t[r*3+2]??0,l=t[(r+1)*3],s=t[(r+1)*3+1],c=t[(r+1)*3+2]??0,d=l-a,u=s-i,f=c-o;n[r+1]=n[r]+Math.sqrt(d*d+u*u+f*f)}return n}function Lr(t,e){const n=t.getAttribute(e);if(!n||n.count===0)return;const r=n.itemSize;if(t.getIndex()){const d=n.array;return lt(d,0,n.count*r)}const a=t.drawRange,i=n.count,o=Math.max(0,Math.min(Math.floor(a.start),i)),l=Math.max(0,i-o),s=!Number.isFinite(a.count)||a.count<=0?l:Math.min(Math.floor(a.count),l);if(s<=0)return;const c=n.array;return lt(c,o*r,s*r)}function Sr(t,e){const n=Math.atan2(e[1],e[0]),r=(i,o)=>[e[0]*i+e[4]*o+e[12],e[1]*i+e[5]*o+e[13]],a=(i,o)=>[e[0]*i+e[4]*o,e[1]*i+e[5]*o];return{patternAngle:t.patternAngle+n,patternLines:t.patternLines.map(i=>({angle:i.angle+n,base:r(i.base[0],i.base[1]),offset:a(i.offset[0],i.offset[1]),dashLengths:[...i.dashLengths],patternLength:i.patternLength}))}}function Tt(t,e){return!Number.isFinite(t)||t<0?0:Math.min(Math.floor(t),e)}function Dt(t,e,n){const r=Math.max(0,e-n);return!Number.isFinite(t)||t<=0?r:Math.min(Math.floor(t),r)}function Vt(t){const e=t.getAttribute("position");if(!e)return{positions:new Float32Array(0)};const n=t.drawRange,r=e.array,a=e.itemSize,i=t.getIndex();if(i){const s=lt(r,0,e.count*a),c=i.array,d=Tt(n.start,i.count),u=Dt(n.count,i.count,d),f=wr(c,d,u);return Oe(s,f)}const o=Tt(n.start,e.count),l=Dt(n.count,e.count,o);return{positions:lt(r,o*a,l*a)}}function Ft(t){return sn(t.flags)&&cn(t.flags)}function bt(t,e){const n=e.getAttribute("position");if(!n)return{positions:new Float32Array(0)};const r=n.itemSize,a=n.array,i=e.getIndex(),{count:o}=t.mappingStats;if(i){const s=lt(a,0,n.count*r),c=i.array,d=[];for(let u=0;u<o;u++){let f;try{f=t.getGeometryRangeAt(u)}catch{continue}const g=f.indexStart??0,p=f.indexCount??0;if(!(!Ft(f)||p<=0))for(let m=0;m<p;m++)d.push(c[g+m])}return d.length===0?{positions:new Float32Array(0)}:Oe(s,new Uint32Array(d))}const l=[];for(let s=0;s<o;s++){let c;try{c=t.getGeometryRangeAt(s)}catch{continue}if(!Ft(c)||c.vertexCount<=0)continue;const d=c.vertexStart*r,u=c.vertexCount*r;for(let f=0;f<u;f++)l.push(a[d+f])}return{positions:new Float32Array(l)}}function gt(t,e,n){t.push(e.getX(n),e.getY(n),e.getZ(n))}function Ne(t,e){const n=e.getAttribute("instanceStart"),r=e.getAttribute("instanceEnd");if(!n||!r)return{positions:new Float32Array(0)};const{count:a}=t.mappingStats,i=[];for(let o=0;o<a;o++){let l;try{l=t.getGeometryRangeAt(o)}catch{continue}if(!Ft(l)||l.vertexCount<=0)continue;const s=l.vertexStart,c=s+l.vertexCount;for(let d=s;d<c;d++)gt(i,n,d),gt(i,r,d)}return{positions:new Float32Array(i)}}function zr(t,e){const n=t.instanceCount;if(Number.isFinite(n)&&n>=0)return Math.min(Math.floor(n),e);const r=t.drawRange,a=Tt(r.start,e);return Dt(r.count,e,a)}function Pr(t){const e=t.getAttribute("instanceStart"),n=t.getAttribute("instanceEnd");if(!e||!n||e.count===0)return{positions:new Float32Array(0)};const r=zr(t,e.count);if(r<=0)return{positions:new Float32Array(0)};const a=[];for(let i=0;i<r;i++)gt(a,e,i),gt(a,n,i);return{positions:new Float32Array(a)}}function St(t){return on(t)}function Ze(t){if(t instanceof xn)return t.linewidth}function zt(t){if("material"in t){const e=t.userData.originalMaterial??t.material;return Array.isArray(e)?e[0]:e}return t.material}function it(t){var e;const n=ln(t),r=n.layer??"0",a=t;let i=a.color!=null?a.color.getHex():n.color??16777215;const o=Ar(t),l=kr(t),s=Mr(t);if(t instanceof vn||t.type==="ShaderMaterial"){const c=(e=t.uniforms.u_color)==null?void 0:e.value;c!=null&&c.getHex?i=c.getHex():s&&(i=s.startColor)}return{color:i,layer:r,linePattern:o,hatchPattern:l,gradientFill:s,side:l||s?t.side:void 0}}function Ir(t,e){if(!e)return;const n=t.userData.bakedWorldMatrix;return!n||n.length<16?e:Sr(e,n)}function vt(t){return yr(t)}function Pt(t,e,n={}){const r=xr(t,e,n);return{...r.slice,offset:r.offset}}function Jt(t,e,n,r,a){const i=it(e),o=Ir(n,i.hatchPattern),l=i.gradientFill?Lr(t,"gradientPosition"):void 0;return{layer:i.layer,color:i.color,offset:a,hatchPattern:o,gradientFill:i.gradientFill,gradientPositions:l,side:i.side,...r}}function jr(t){const e=Ne(t,t.geometry);if(e.positions.length===0)return;const{color:n,layer:r}=it(t.material),a=Ze(t.material);return{layer:r,color:n,offset:vt(t),lineWidth:a,...e}}function $r(t){const e=bt(t,t.geometry);if(e.positions.length===0)return;const{color:n,layer:r,linePattern:a}=it(t.material),i=a?Ee(e.positions):void 0;return{layer:r,color:n,offset:vt(t),linePattern:a,lineDistances:i,...e}}function Br(t){const e=bt(t,t.geometry);if(e.positions.length!==0)return Jt(t.geometry,t.material,t,e,vt(t))}function Ur(t){const e=bt(t,t.geometry);if(e.positions.length!==0)return{points:!0,...Jt(t.geometry,t.material,t,e,vt(t))}}function Rt(t){const e=[],n=[];return t.traverse(r=>{if(!(en(r)||nn(r))){if(r instanceof ie){const a=$r(r);a&&e.push(a);return}if(r instanceof rn){const a=jr(r);a&&e.push(a);return}if(r instanceof oe){const a=Br(r);a&&n.push(a);return}if(r instanceof an){const a=Ur(r);a&&n.push(a);return}if(r instanceof wn){if(!St(r))return;const a=Pr(r.geometry);if(a.positions.length===0)return;const i=zt(r),{color:o,layer:l}=it(i),{offset:s,...c}=Pt(r,a);e.push({layer:l,color:o,offset:s,lineWidth:Ze(i),...c})}else if(r instanceof yn&&!(r instanceof ie)){if(!St(r))return;const a=Vt(r.geometry);if(a.positions.length===0)return;const i=zt(r),{color:o,layer:l,linePattern:s}=it(i),{offset:c,...d}=Pt(r,a),u=s?Ee(d.positions):void 0;e.push({layer:l,color:o,offset:c,linePattern:s,lineDistances:u,...d})}else if(r instanceof bn&&!(r instanceof oe)){if(!St(r))return;const a=Vt(r.geometry);if(a.positions.length===0)return;const i=zt(r),o=it(i),{offset:l,...s}=Pt(r,a,{preserveWorldSpaceForPatternFill:!!o.hatchPattern});n.push(Jt(r.geometry,i,r,s,l))}}}),{lineBatches:e,meshBatches:n}}function _t(t,e){const n=t.extmin,r=t.extmax;return{title:e==null?void 0:e.title,extents:{minX:n.x,minY:n.y,maxX:r.x,maxY:r.y},units:{insunits:t.insunits,lunits:t.lunits,luprec:t.luprec,aunits:t.aunits,auprec:t.auprec,measurement:t.measurement,ltscale:t.ltscale,angbase:t.angbase,angdir:t.angdir},background:(e==null?void 0:e.background)??0}}function Qt(t){return t.z>=0?1:-1}const Hr=1e6;function v(t,e){const n=new F(e.x,e.y,e.z??0).applyMatrix4(t);return{x:n.x,y:n.y}}function Tr(t){const e=t.elements;return new Xt(e[0],e[4],e[8],e[12],e[1],e[5],e[9],e[13],e[2],e[6],e[10],e[14],e[3],e[7],e[11],e[15])}function ht(t,e){return new Xt().multiplyMatrices(t,Tr(e))}function te(t,e){const n=new F(e.x,e.y,e.z??0).transformDirection(t).normalize();return{x:n.x,y:n.y}}function Ot(t){const e=new F(t.elements[0],t.elements[1],t.elements[2]).length(),n=new F(t.elements[4],t.elements[5],t.elements[6]).length();return wt.equal(e,n,ze*Math.max(e,n,1))}function Dr(t,e){const n=t.tables.blockTable.getIdAt(e);if(n)return n;for(const a of t.tables.blockTable.newIterator())if(a.objectId===e)return a;const r=t.tables.blockTable.modelSpace;if(r.objectId===e)return r}function Vr(t){if(t instanceof On)return!0;const e=t;return(e.type==="LINE"||e.type==="Line")&&e.startPoint!=null&&e.endPoint!=null}function Fr(t,e,n,r){X(t,e,n,r.startPoint,r.endPoint)}function Xe(t,e){return t.blockTableRecord??(t.blockName?e.tables.blockTable.getAt(t.blockName):void 0)}function Rr(t,e){const n=t.dimBlockId;return n?e.tables.blockTable.getAt(n):void 0}function _r(t,e){const n=Xe(t,e);if(n)return n;const r=t.owningBlockRecordId;return r?e.tables.blockTable.getAt(r):void 0}function Ye(t){return t.getFullInsertionTransform()}function Or(t){for(const e of t.newIterator())return!0;return!1}function Er(t){return typeof t.getFullInsertionTransform=="function"&&"blockTableRecord"in t}function X(t,e,n,r,a){const i=v(n,r),o=v(n,a),l={kind:"line",layer:e,x0:i.x,y0:i.y,x1:o.x,y1:o.y};t.push(l)}function Ae(t,e,n,r,a,i){const o=v(n,r),l=te(n,a),s=Math.hypot(l.x,l.y)||1,c=l.x/s,d=l.y/s,u=Hr,f=i?o.x-c*u:o.x,g=i?o.y-d*u:o.y,p=o.x+c*u,m=o.y+d*u;t.push({kind:"line",layer:e,x0:f,y0:g,x1:p,y1:m})}function K(t,e,n,r,a){if(r.length<2)return;const i=a?r.length:r.length-1;for(let o=0;o<i;o++)X(t,e,n,r[o],r[(o+1)%r.length])}function Nr(t,e,n,r){const a=[r.startPosition];for(const i of r.segments)a.push(i.position);K(t,e,n,a,r.closed)}function Zr(t,e,n){if(n.vertices.length>=2)return n.vertices;if(n.vertices.length===0)return[];const r=n.vertices[0],a=e.lastLeaderLinePoint??e.landingPoint??t.landingPoint??t.contentBasePosition;if(!a)return n.vertices;const i=r.x-a.x,o=r.y-a.y,l=(r.z??0)-(a.z??0);return Math.hypot(i,o,l)<=ze?n.vertices:[r,a]}function Xr(t,e,n,r){var a,i;for(const l of r.leaders)for(const s of l.leaderLines){const c=Zr(r,l,s);K(t,e,n,c,!1)}const o=l=>{if(!l)return;const s=v(n,l);t.push({kind:"point",layer:e,x:s.x,y:s.y})};o(r.contentBasePosition),o((a=r.mtextContent)==null?void 0:a.anchorPoint),o((i=r.blockContent)==null?void 0:i.position)}function Yr(t,e,n,r){const a=r.numberOfVertices;if(a<2)return;const i=r.elevation,o=r.closed?a:a-1;for(let l=0;l<o;l++){const s=r.getPointAt(l),c=r.getPointAt((l+1)%a),d=r.getBulgeAt(l),u={x:s.x,y:s.y,z:i},f={x:c.x,y:c.y,z:i};if(wt.isPositive(Math.abs(d))){const g=v(n,u),p=v(n,f),m=new yt(g,p,d),x=m.center;t.push({kind:"arc",layer:e,cx:x.x,cy:x.y,r:m.radius,startAngle:m.startAngle,endAngle:m.endAngle,normalSign:m.clockwise?-1:1})}else X(t,e,n,u,f)}}function Gr(t,e,n,r,a,i){const o=v(n,r),l=new F(n.elements[0],n.elements[1],n.elements[2]).length(),s={kind:"circle",layer:e,cx:o.x,cy:o.y,r:a*l,normalSign:Qt(i)};t.push(s)}function Wr(t,e,n,r){const a=v(n,r.center),i=new F(n.elements[0],n.elements[1],n.elements[2]).length(),o={kind:"arc",layer:e,cx:a.x,cy:a.y,r:r.radius*i,startAngle:r.startAngle,endAngle:r.endAngle,normalSign:Qt(r.normal)};t.push(o)}function It(t,e,n,r){const a=v(n,r.center),i=r._geo,o=(i==null?void 0:i.majorAxis)??{x:1,y:0,z:0},l=te(n,o),s=Math.hypot(l.x,l.y)||1,c=new F(n.elements[0],n.elements[1],n.elements[2]).length(),d=new F(n.elements[4],n.elements[5],n.elements[6]).length(),u={kind:"ellipse",layer:e,cx:a.x,cy:a.y,majorX:l.x/s,majorY:l.y/s,majorR:r.majorAxisRadius*c,minorR:r.minorAxisRadius*d,startAngle:r.startAngle,endAngle:r.endAngle,closed:r.closed,normalSign:Qt(r.normal)};t.push(u)}function Kr(t,e,n,r){var a,i;const o=r._geo;if(!((a=o==null?void 0:o.controlPoints)!=null&&a.length))return;const l=[];for(const c of o.controlPoints){const d=v(n,c);l.push(d.x,d.y)}const s={kind:"spline",layer:e,controlPoints:l,degree:o.degree??3,knots:[...o.knots??[]],weights:[...o.weights??[]],closed:o.closed??!1};if((i=o.fitPoints)!=null&&i.length){s.fitPoints=[];for(const c of o.fitPoints){const d=v(n,c);s.fitPoints.push(d.x,d.y)}}t.push(s)}function qr(t,e,n,r){var a;const i=(a=r._geo)==null?void 0:a.vertices,o=i&&i.length>1?i.map(c=>({x:c.x,y:c.y,bulge:c.bulge})):Array.from({length:r.numberOfVertices},(c,d)=>{const u=r.getPoint2dAt(d);return{x:u.x,y:u.y,bulge:0}}),l=o.length;if(l<2)return;const s=r.closed?l:l-1;for(let c=0;c<s;c++){const d=o[c],u=o[(c+1)%l],f=d.bulge??0;if(wt.isPositive(Math.abs(f))){const g=v(n,{x:d.x,y:d.y,z:0}),p=v(n,{x:u.x,y:u.y,z:0}),m=new yt(g,p,f),x=m.center;t.push({kind:"arc",layer:e,cx:x.x,cy:x.y,r:m.radius,startAngle:m.startAngle,endAngle:m.endAngle,normalSign:m.clockwise?-1:1})}else X(t,e,n,{x:d.x,y:d.y,z:0},{x:u.x,y:u.y,z:0})}}function Jr(t,e,n,r,a){if(Ot(n)){const i=v(n,{x:r.center.x,y:r.center.y,z:a}),o=new F(n.elements[0],n.elements[1],n.elements[2]).length();t.push({kind:"arc",layer:e,cx:i.x,cy:i.y,r:r.radius*o,startAngle:r.startAngle,endAngle:r.endAngle,normalSign:r.clockwise?-1:1});return}X(t,e,n,{x:r.startPoint.x,y:r.startPoint.y,z:a},{x:r.endPoint.x,y:r.endPoint.y,z:a})}function Qr(t,e,n,r,a){const i=v(n,{x:r.center.x,y:r.center.y,z:a}),o=te(n,{x:Math.cos(r.rotation),y:Math.sin(r.rotation),z:0}),l=Math.hypot(o.x,o.y)||1,s=new F(n.elements[0],n.elements[1],n.elements[2]).length(),c=new F(n.elements[4],n.elements[5],n.elements[6]).length();t.push({kind:"ellipse",layer:e,cx:i.x,cy:i.y,majorX:o.x/l,majorY:o.y/l,majorR:r.majorAxisRadius*s,minorR:r.minorAxisRadius*c,startAngle:r.startAngle,endAngle:r.endAngle,closed:!1,normalSign:r.clockwise?-1:1})}function ta(t,e,n,r,a){var i;const o=r.numberOfVertices;if(o<2)return;const l=r.closed?o:o-1;for(let s=0;s<l;s++){const c=r.getPointAt(s),d=r.getPointAt((s+1)%o),u=((i=r.vertices[s])==null?void 0:i.bulge)??0,f={x:c.x,y:c.y,z:a},g={x:d.x,y:d.y,z:a};if(wt.isPositive(Math.abs(u))){const p=v(n,f),m=v(n,g),x=new yt(p,m,u),R=x.center;t.push({kind:"arc",layer:e,cx:R.x,cy:R.y,r:x.radius,startAngle:x.startAngle,endAngle:x.endAngle,normalSign:x.clockwise?-1:1})}else X(t,e,n,f,g)}}function ea(t,e,n,r,a){if(r instanceof Nn){ta(t,e,n,r,a);return}if(r instanceof Zn)for(const i of r.curves)i instanceof Xn?X(t,e,n,{x:i.startPoint.x,y:i.startPoint.y,z:a},{x:i.endPoint.x,y:i.endPoint.y,z:a}):i instanceof yt?Jr(t,e,n,i,a):i instanceof Yn&&Qr(t,e,n,i,a)}function na(t,e,n,r){var a;const i=(a=r._geo)==null?void 0:a.loops;if(!(i!=null&&i.length))return;const o=r.elevation;for(const l of i)ea(t,e,n,l,o)}function ra(t,e,n,r){const a=ht(n,Ye(r)),i=[0];for(let c=0;c<r.numColumns;c++)i.push(i[c]+r.columnWidth(c));const o=[0];for(let c=0;c<r.numRows;c++)o.push(o[c]-r.rowHeight(c));const l=i[i.length-1],s=o[o.length-1];for(const c of o)X(t,e,a,{x:0,y:c,z:0},{x:l,y:c,z:0});for(const c of i)X(t,e,a,{x:c,y:0,z:0},{x:c,y:s,z:0})}function aa(t,e,n,r,a,i,o){const l=Et(t.layer,n);if(o&&!o(l))return;const s=_r(t,i);if(s&&!a.has(s.objectId)&&Or(s)){a.add(s.objectId);const d=ht(e,Ye(t));pt(s,d,l,r,a,i,o),a.delete(s.objectId);return}ra(r,l,e,t);const c=v(e,t.position);r.push({kind:"point",layer:l,x:c.x,y:c.y})}function ia(t,e,n,r){let a=r.boundaryPath();if(a.length>1){const o=a[0],l=a[a.length-1];o.x===l.x&&o.y===l.y&&(o.z??0)===(l.z??0)&&(a=a.slice(0,-1))}a.length>=2&&K(t,e,n,a,!0);const i=v(n,r.position);t.push({kind:"point",layer:e,x:i.x,y:i.y})}function Et(t,e){return t==="0"?e:t}function oa(t,e,n,r,a,i,o){if(!t.visibility)return;const l=Et(t.layer,n);if(!(o&&!o(l))){if(t instanceof An){aa(t,e,n,r,a,i,o);return}if(Er(t)){const s=Xe(t,i);if(!s||a.has(s.objectId))return;a.add(s.objectId);const c=ht(e,t.getFullInsertionTransform()),d=Et(t.layer,n);pt(s,c,d,r,a,i,o),a.delete(s.objectId);return}if(t instanceof kn){const s=t,c=Rr(s,i);if(!c||a.has(c.objectId))return;a.add(c.objectId);const d=ht(e,s.getFullDimBlockTransform());pt(c,d,l,r,a,i,o),a.delete(c.objectId);return}if(Vr(t)){Fr(r,l,e,t);return}if(t instanceof Mn){Ot(e)?Gr(r,l,e,t.center,t.radius,t.normal):It(r,l,e,la(t));return}if(t instanceof Cn){Ot(e)?Wr(r,l,e,t):It(r,l,e,sa(t));return}if(t instanceof Yt){It(r,l,e,t);return}if(t instanceof Ln){Kr(r,l,e,t);return}if(t instanceof Sn){qr(r,l,e,t);return}if(t instanceof zn){Yr(r,l,e,t);return}if(t instanceof Pn){const s=[];for(let c=0;c<t.numberOfVertices;c++)s.push(t.getPointAt(c));K(r,l,e,s,t.closed);return}if(t instanceof In){na(r,l,e,t);return}if(t instanceof jn){Ae(r,l,e,t.basePoint,t.unitDir,!1);return}if(t instanceof $n){Ae(r,l,e,t.basePoint,t.unitDir,!0);return}if(t instanceof Bn){const s=[t.getPointAt(0),t.getPointAt(1),t.getPointAt(2),t.getPointAt(3)];K(r,l,e,s,!0);return}if(t instanceof Un){const s=t.subGetGripPoints();s.length>=2&&K(r,l,e,s,s.length>=3);return}if(t instanceof Hn){const s=t.vertices;s.length>=2&&K(r,l,e,s,!1);return}if(t instanceof Tn){Nr(r,l,e,t);return}if(t instanceof Dn){Xr(r,l,e,t);return}if(t instanceof Vn){const s=v(e,t.position);r.push({kind:"point",layer:l,x:s.x,y:s.y});return}if(t instanceof Fn){const s=v(e,t.location);r.push({kind:"point",layer:l,x:s.x,y:s.y});return}if(t instanceof Rn){ia(r,l,e,t);return}if(t instanceof _n){const s=v(e,t.position);r.push({kind:"point",layer:l,x:s.x,y:s.y})}}}function pt(t,e,n,r,a,i,o){for(const l of t.newIterator())oa(l,e,n,r,a,i,o)}function la(t){return new Yt(t.center,t.normal,{x:1,y:0,z:0},t.radius,t.radius,0,En)}function sa(t){return new Yt(t.center,t.normal,{x:1,y:0,z:0},t.radius,t.radius,t.startAngle,t.endAngle)}function Nt(t,e,n={}){const r=Dr(t,e);if(!r)return{primitives:[]};const a=[],i=new Xt;return pt(r,i,"0",a,new Set,t,n.includeLayer),{primitives:a}}const ca=["en","zh","cs","tr"];function Ge(t){if(t==null||t==="")return null;const e=t.toLowerCase().replace("_","-");for(const n of ca)if(e===n||e.startsWith(`${n}-`))return n;return null}const da='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M9.3333 14.125 5.875 10.6667V14.125H9.3333Zm4.7917-3.4583-3.4583 3.4583H14.125V10.6667ZM10.6667 5.875 14.125 9.3333V5.875H10.6667ZM5.875 9.3333 9.3333 5.875H5.875V9.3333Zm9.2083 5.475c1.2333-1.3 1.9083-3.0333 1.9083-4.825-.0083-3.325-2.35-6.1833-5.6083-6.8417C8.125 2.4833 4.85 4.2 3.55 7.2583c-1.3 3.0583-.275 6.6083 2.4583 8.5 2.725 1.8917 6.4167 1.6 8.8167-.6917.0917-.0833.175-.175.2583-.2583Zm1.2583.5917 2.575 2.575c-.3167.3167-.625.625-.9417.9417-.8583-.8583-1.7167-1.7167-2.575-2.575-3.4083 2.9-8.4917 2.5917-11.525-.6917S.9417 7.275 4.1083 4.1083C7.2667.9417 12.3667.8417 15.65 3.875s3.5917 8.1167.6917 11.525Z"/></svg>',ua='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M3.75 9.25h12.5v1.5H3.75v-1.5ZM2.25 6.5h1.5v7h-1.5v-7ZM16.25 6.5h1.5v7h-1.5v-7Z"/></svg>',fa='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><polygon fill="currentColor" points="5.74 7.13 7 9.5 4.15 7.72 3.2 7.12 3 7 7 4.5 6.17 6.05 5.67 7 5.74 7.13"/><polygon fill="currentColor" points="16 12.5 13.5 16.5 12.66 15.15 11.92 13.97 11 12.5 12 13.03 12.98 13.55 13.5 13.83 16 12.5"/><rect fill="currentColor" x="2" y="2.5" width="1" height="15"/><rect fill="currentColor" x="3" y="16.5" width="15" height="1"/><path fill="currentColor" d="M14,13c0,.18,0,.37,0,.55v0a6.82,6.82,0,0,1-.32,1.57l-.74-1.18L13,13.5c0-.14,0-.31,0-.47v0a6,6,0,0,0-6-6,6.74,6.74,0,0,0-1.26.13l-.29.07a5.61,5.61,0,0,0-1.3.52l-1-.6a7.07,7.07,0,0,1,2-.88,6.78,6.78,0,0,1,1-.19A7.7,7.7,0,0,1,7,6a7,7,0,0,1,7,7Z"/></svg>',ma='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><rect fill="currentColor" x="2" y="16" width="2" height="2"/><rect fill="currentColor" x="16" y="2" width="2" height="2"/><rect fill="currentColor" x="6.1" y="6.11" width="2" height="2"/><path fill="currentColor" d="M4.99,9.11c-1.15,1.74-1.94,3.74-2.24,5.89h.81c.32-2.18,1.16-4.18,2.39-5.89h-.96Z"/><path fill="currentColor" d="M9.1,5v.96c1.71-1.23,3.72-2.07,5.9-2.4v-.81c-2.16,.3-4.16,1.09-5.9,2.24Z"/></svg>',ga='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M4 4h12v12H4V4Zm1.5 1.5v9h9v-9h-9Z"/><circle fill="currentColor" cx="4" cy="4" r="1.5"/><circle fill="currentColor" cx="16" cy="4" r="1.5"/><circle fill="currentColor" cx="4" cy="16" r="1.5"/><circle fill="currentColor" cx="16" cy="16" r="1.5"/></svg>',ha='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M9.25 2h1.5v5.25H16v1.5h-5.25V16h-1.5v-7.25H4v-1.5h5.25V2Z"/><circle fill="currentColor" cx="10" cy="10" r="1.75"/></svg>',pa='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 01-2 2H8a2 2 0 01-2-2L5 6"/><path d="M10 11v6M14 11v6"/><path d="M9 6V4a1 1 0 011-1h4a1 1 0 011 1v2"/></svg>',wa='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 512 512" aria-hidden="true"><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="m434.8 137.65-149.36-68.1c-16.19-7.4-42.69-7.4-58.88 0L77.3 137.65c-17.6 8-17.6 21.09 0 29.09l148 67.5c16.89 7.7 44.69 7.7 61.58 0l148-67.5c17.52-8 17.52-21.1-.08-29.09M160 308.52l-82.7 37.11c-17.6 8-17.6 21.1 0 29.1l148 67.5c16.89 7.69 44.69 7.69 61.58 0l148-67.5c17.6-8 17.6-21.1 0-29.1l-79.94-38.47"/><path fill="none" stroke="currentColor" stroke-linecap="round" stroke-linejoin="round" stroke-width="32" d="m160 204.48-82.8 37.16c-17.6 8-17.6 21.1 0 29.1l148 67.49c16.89 7.7 44.69 7.7 61.58 0l148-67.49c17.7-8 17.7-21.1.1-29.1L352 204.48"/></svg>',ya='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M10.09 3.53 16.09 6.97 10.09 10.29 4.18 7 10.09 3.56M10.09 2.4 2.17 7 3.31 7.65 10.09 11.45 17 7.62 18.17 7 10.08 2.37 10.09 2.4Z"/><path fill="currentColor" d="M10.25 14.83 18.17 10.22 17 9.57 10.22 13.57 3.32 9.59 2.17 10.22 10.25 14.83Z"/><path fill="currentColor" d="M10.25 17.63 18.17 13 17 12.37 10.22 16.37 3.32 12.38 2.17 13 10.25 17.63Z"/></svg>',ba='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M10.09 5.15 16.09 8.59 10.09 11.91 4.18 8.59 10.09 5.15ZM10.09 4 2.17 8.61 3.31 9.25 10.09 13.06 17 9.24 18.16 8.61 10.08 4 10.09 4Z"/><path fill="currentColor" d="M10.25 16.46 18.17 11.85 17 11.2 10.22 15.2 3.32 11.21 2.17 11.85 10.25 16.46Z"/><path fill="currentColor" d="M3.5 3.5 16.5 16.5" stroke="currentColor" stroke-width="1.25" stroke-linecap="round"/></svg>',va='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" aria-hidden="true"><path fill="currentColor" d="m18.5 10 4.4 11h-2.155l-1.201-3h-4.09l-1.199 3h-2.154L16.5 10h2zM10 2v2h6v2h-1.968a18.222 18.222 0 0 1-3.62 6.301 14.864 14.864 0 0 0 2.336 1.707l-.751 1.878A17.015 17.015 0 0 1 9 13.725 16.676 16.676 0 0 1 3.524 17.273l-.536-1.929a14.7 14.7 0 0 0 5.327-3.042A18.078 18.078 0 0 1 4.767 8h2.24A16.032 16.032 0 0 0 9 10.877 16.165 16.165 0 0 0 11.91 6.001L2 6V4h6V2h2zm7.5 10.885L16.253 16h2.492L17.5 12.885z"/></svg>',xa='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1024 1024" aria-hidden="true"><path fill="currentColor" d="M600.704 64a32 32 0 0 1 30.464 22.208l35.2 109.376c14.784 7.232 28.928 15.36 42.432 24.512l112.384-24.192a32 32 0 0 1 34.432 15.36L944.32 364.8a32 32 0 0 1-4.032 37.504l-77.12 85.12a357 357 0 0 1 0 49.024l77.12 85.248a32 32 0 0 1 4.032 37.504l-88.704 153.6a32 32 0 0 1-34.432 15.296L708.8 803.904c-13.44 9.088-27.648 17.28-42.368 24.512l-35.264 109.376A32 32 0 0 1 600.704 960H423.296a32 32 0 0 1-30.464-22.208L357.696 828.48a352 352 0 0 1-42.56-24.64l-112.32 24.256a32 32 0 0 1-34.432-15.36L79.68 659.2a32 32 0 0 1 4.032-37.504l77.12-85.248a357 357 0 0 1 0-48.896l-77.12-85.248A32 32 0 0 1 79.68 364.8l88.704-153.6a32 32 0 0 1 34.432-15.296l112.32 24.256c13.568-9.152 27.776-17.408 42.56-24.64l35.2-109.312A32 32 0 0 1 423.232 64H600.64zm-23.424 64H446.72l-36.352 113.088l-24.512 11.968a294 294 0 0 0-34.816 20.096l-22.656 15.36l-116.224-25.088l-65.28 113.152l79.68 88.192l-1.92 27.136a293 293 0 0 0 0 40.192l1.92 27.136l-79.808 88.192l65.344 113.152l116.224-25.024l22.656 15.296a294 294 0 0 0 34.816 20.096l24.512 11.968L446.72 896h130.688l36.48-113.152l24.448-11.904a288 288 0 0 0 34.752-20.096l22.592-15.296l116.288 25.024l65.28-113.152l-79.744-88.192l1.92-27.136a293 293 0 0 0 0-40.256l-1.92-27.136l79.808-88.128l-65.344-113.152l-116.288 24.96l-22.592-15.232a288 288 0 0 0-34.752-20.096l-24.448-11.904L577.344 128zM512 320a192 192 0 1 1 0 384a192 192 0 0 1 0-384m0 64a128 128 0 1 0 0 256a128 128 0 0 0 0-256"/></svg>',Aa='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M3 2H2v16h16v-1H8v-5H3V2zm0 11v4h4v-4H3z"/></svg>',ka='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" fill-rule="evenodd" d="M16.98 11L18.5 11L18.5 10L16.98 10C16.86 8.13 16.05 6.44 14.8 5.2L16.88 2.83L16.12 2.17L14.05 4.54C12.79 3.57 11.21 3 9.5 3C5.36 3 2 6.36 2 10.5C2 14.64 5.36 18 9.5 18C13.47 18 16.73 14.91 16.98 11ZM15.98 10C15.86 8.43 15.18 7.01 14.14 5.95L10.6 10L15.98 10ZM13.39 5.29L8.4 11L15.98 11C15.73 14.36 12.92 17 9.5 17C5.91 17 3 14.09 3 10.5C3 6.91 5.91 4 9.5 4C10.96 4 12.31 4.48 13.39 5.29Z"/></svg>',Ma='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24" aria-hidden="true"><path fill="#e75958" d="M22 12H12l5 8.66A10 10 0 0 0 22 12Z"/><path fill="#814dff" d="M17 20.66 12 12 7 20.66A10 10 0 0 0 17 20.66Z"/><path fill="#13b0ce" d="M7 20.66 12 12H2A10 10 0 0 0 7 20.66Z"/><path fill="#4ecd83" d="M2 12H12L7 3.34A10 10 0 0 0 2 12Z"/><path fill="#ffc33f" d="M7 3.34 12 12l5-8.66A10 10 0 0 0 7 3.34Z"/><path fill="#ff9543" d="M17 3.34 12 12H22A10 10 0 0 0 17 3.34Z"/></svg>',Ca='<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 20 20" aria-hidden="true"><path fill="currentColor" d="M10 6.5 5.5 11h9L10 6.5Z"/></svg>',M={zoomExtent:da,measureDistance:ua,measureAngle:fa,measureArc:ma,measureArea:ga,measureCoordinate:ha,clearMeasurements:pa,layer:wa,layerOn:ya,layerOff:ba,language:va,setting:xa,orthoMode:Aa,polarTracking:ka,color:Ma,chevronUp:Ca};function $(t,e,n){const r=Object.entries(n).map(([a,i])=>`${a}="${jt(i)}"`).join(" ");return`<button type="button" class="mlcad-tool-btn" title="${jt(e)}" aria-label="${jt(e)}" ${r}>${t}</button>`}function jt(t){return t.replace(/&/g,"&amp;").replace(/"/g,"&quot;").replace(/</g,"&lt;")}const La=583902,Sa=[90,45,30,23,18,10,5];function za(t){return`#${t.toString(16).padStart(6,"0")}`}function We(){return`<button type="button" class="mlcad-tool-btn mlcad-lang-btn" id="mlcad-lang-btn" data-i18n-key="toolbar.languageSwitch" data-i18n-attr="title aria-label" title="Switch language" aria-label="Switch language">
            ${M.language}
            <span class="mlcad-lang-badge" id="mlcad-lang-badge">EN</span>
          </button>`}function Pa(){const t=Sa.map(e=>`<button type="button" class="mlcad-tool-btn mlcad-settings-option-btn mlcad-polar-angle-btn" data-polar-ang="${e}" title="${e}°" aria-label="${e}°"><span class="mlcad-settings-option-indicator" aria-hidden="true"></span><span class="mlcad-settings-option-text">${e}°</span></button>`).join("");return`
      <div id="mlcad-settings-wrap" hidden>
        <div id="mlcad-settings-strip" role="toolbar" data-i18n-attr="aria-label" data-i18n-key="settings.toolbar" aria-label="Measure settings">
          <button type="button" class="mlcad-tool-btn mlcad-color-btn" id="mlcad-measure-color-btn" data-i18n-key="settings.measureColor" data-i18n-attr="title aria-label" title="Measure color" aria-label="Measure color">
            ${M.color}
          </button>
          <input type="color" id="mlcad-measure-color-input" class="mlcad-color-input" value="${za(La)}" tabindex="-1" aria-hidden="true" />
          ${$(M.orthoMode,"Orthogonal mode",{id:"mlcad-ortho-btn","data-toggle":"ortho","data-i18n-key":"settings.ortho","data-i18n-attr":"title aria-label"})}
          ${$(M.polarTracking,"Polar tracking",{id:"mlcad-polar-btn","data-toggle":"polar","data-i18n-key":"settings.polar","data-i18n-attr":"title aria-label"})}
          ${We()}
        </div>
        <div id="mlcad-polar-angles" role="group" data-i18n-attr="aria-label" data-i18n-key="settings.polarAngles" aria-label="Polar tracking angles" hidden>
          ${t}
        </div>
      </div>`}const Ia=`
  :root {
    --mlcad-ui-bg: rgba(24, 26, 30, 0.94);
    --mlcad-ui-bg-elevated: rgba(32, 35, 40, 0.98);
    --mlcad-ui-border: rgba(255, 255, 255, 0.1);
    --mlcad-ui-text: #e8eaed;
    --mlcad-ui-muted: #9aa0a6;
    --mlcad-accent: #08e8de;
    --mlcad-accent-active: #1a8cff;
    --mlcad-measure-accent: #08e8de;
    --mlcad-measure-accent-border: rgba(8, 232, 222, 0.45);
    --mlcad-measure-accent-fill: rgba(8, 232, 222, 0.2);
    --mlcad-shadow: 0 8px 28px rgba(0, 0, 0, 0.45);
    --mlcad-toolbar-width: 44px;
    --mlcad-drawer-width: 220px;
    --mlcad-drawer-gap: 8px;
    --mlcad-ui-inset: 12px;
    --mlcad-z-chrome: 7;
    --mlcad-z-measure: 5;
  }
  html, body {
    margin: 0; height: 100%; overflow: hidden;
    background: #121418;
    font-family: "Segoe UI", system-ui, -apple-system, sans-serif;
    color: var(--mlcad-ui-text);
  }
  #mlcad-root { position: relative; width: 100%; height: 100%; }
  #mlcad-root canvas {
    display: block;
    width: 100%;
    height: 100%;
    touch-action: none;
  }

  #mlcad-sidebar {
    position: absolute;
    left: var(--mlcad-ui-inset);
    top: 50%;
    z-index: var(--mlcad-z-chrome);
    transform: translateY(-50%);
    display: flex;
    align-items: flex-start;
    gap: var(--mlcad-drawer-gap);
    max-width: calc(100% - 2 * var(--mlcad-ui-inset));
    box-sizing: border-box;
    pointer-events: none;
  }
  #mlcad-sidebar > * { pointer-events: auto; }

  #mlcad-toolbar {
    flex-shrink: 0;
    display: flex; flex-direction: column; gap: 4px;
    padding: 6px;
    background: var(--mlcad-ui-bg);
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 8px;
    box-shadow: var(--mlcad-shadow);
    backdrop-filter: blur(12px);
  }
  .mlcad-tool-btn {
    display: flex; align-items: center; justify-content: center;
    width: var(--mlcad-toolbar-width); height: var(--mlcad-toolbar-width);
    margin: 0; padding: 0;
    border: 1px solid transparent;
    border-radius: 6px;
    background: transparent;
    color: var(--mlcad-ui-text);
    cursor: pointer;
    transition: background 0.15s ease, border-color 0.15s ease, color 0.15s ease;
  }
  .mlcad-tool-btn:hover {
    background: rgba(255, 255, 255, 0.08);
    border-color: var(--mlcad-ui-border);
  }
  .mlcad-tool-btn.active {
    background: rgba(26, 140, 255, 0.22);
    border-color: rgba(26, 140, 255, 0.55);
    color: #fff;
  }
  .mlcad-tool-btn svg {
    width: 20px; height: 20px; display: block; flex-shrink: 0;
  }
  #mlcad-toolbar-toggle {
    height: calc(var(--mlcad-toolbar-width) / 2);
    margin-top: -4px;
    margin-bottom: -4px;
    border-radius: 4px;
  }
  #mlcad-toolbar-toggle svg {
    width: calc(var(--mlcad-toolbar-width) / 2);
    height: calc(var(--mlcad-toolbar-width) / 2);
  }
  .mlcad-tool-separator {
    height: 1px;
    margin: 4px 8px;
    background: var(--mlcad-ui-border);
  }
  .mlcad-lang-btn { position: relative; }
  .mlcad-lang-badge {
    position: absolute; right: 3px; bottom: 3px;
    min-width: 14px; height: 14px; padding: 0 3px;
    border-radius: 3px;
    background: rgba(8, 232, 222, 0.2);
    border: 1px solid rgba(8, 232, 222, 0.45);
    color: var(--mlcad-accent);
    font-size: 9px; font-weight: 700; line-height: 12px;
    letter-spacing: -0.02em;
    pointer-events: none;
  }

  #mlcad-layer-drawer {
    flex-shrink: 1;
    min-width: 0;
    width: var(--mlcad-drawer-width);
    max-height: min(420px, calc(100vh - 48px));
    display: flex; flex-direction: column;
    background: var(--mlcad-ui-bg-elevated);
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 8px;
    box-shadow: var(--mlcad-shadow);
    backdrop-filter: blur(12px);
    overflow: hidden;
  }
  #mlcad-layer-drawer[hidden] { display: none; }

  .mlcad-drawer-header {
    display: flex; align-items: center; justify-content: space-between;
    gap: 6px; padding: 8px 10px;
    border-bottom: 1px solid var(--mlcad-ui-border);
    font-size: 13px; font-weight: 600;
  }
  .mlcad-drawer-close {
    width: 28px; height: 28px; padding: 0;
    border: none; border-radius: 4px;
    background: transparent; color: var(--mlcad-ui-muted);
    cursor: pointer; font-size: 18px; line-height: 1;
  }
  .mlcad-drawer-close:hover {
    background: rgba(255, 255, 255, 0.08); color: var(--mlcad-ui-text);
  }

  .mlcad-layer-actions {
    display: flex; gap: 4px; padding: 6px 8px;
    border-bottom: 1px solid var(--mlcad-ui-border);
  }
  .mlcad-layer-action-btn {
    flex: 1; display: inline-flex; align-items: center; justify-content: center; gap: 6px;
    min-height: 30px; padding: 4px 8px;
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 5px;
    background: rgba(255, 255, 255, 0.04);
    color: var(--mlcad-ui-text);
    font-size: 12px; cursor: pointer;
  }
  .mlcad-layer-action-btn:hover { background: rgba(255, 255, 255, 0.1); }
  .mlcad-layer-action-btn svg { width: 14px; height: 14px; flex-shrink: 0; }

  #mlcad-layer-list {
    flex: 1; overflow: auto; padding: 4px 0;
  }
  .mlcad-layer-item {
    display: grid;
    grid-template-columns: auto auto 1fr auto;
    align-items: center; gap: 6px;
    padding: 5px 8px;
    font-size: 12px; cursor: pointer;
  }
  .mlcad-layer-item:hover { background: rgba(255, 255, 255, 0.05); }
  .mlcad-layer-item input { margin: 0; cursor: pointer; }
  .mlcad-layer-swatch {
    width: 12px; height: 12px; border-radius: 2px;
    border: 1px solid rgba(255, 255, 255, 0.28);
  }
  .mlcad-layer-name {
    overflow: hidden; text-overflow: ellipsis; white-space: nowrap;
  }
  .mlcad-layer-zoom {
    display: flex; align-items: center; justify-content: center;
    width: 22px; height: 22px; padding: 0;
    border: 1px solid transparent; border-radius: 4px;
    background: transparent; color: var(--mlcad-ui-muted);
    cursor: pointer;
  }
  .mlcad-layer-zoom svg {
    width: 14px; height: 14px; display: block;
  }
  .mlcad-layer-zoom:hover:not(:disabled) {
    color: var(--mlcad-accent);
    border-color: var(--mlcad-ui-border);
    background: rgba(255, 255, 255, 0.06);
  }
  .mlcad-layer-zoom:disabled { opacity: 0.35; cursor: not-allowed; }

  #mlcad-status-bar {
    position: absolute; left: 12px; right: 12px; bottom: 10px; z-index: var(--mlcad-z-chrome);
    display: flex; align-items: center; min-height: 28px; padding: 0 12px;
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 6px;
    background: var(--mlcad-ui-bg);
    color: var(--mlcad-ui-muted);
    font-size: 12px;
    box-shadow: 0 2px 12px rgba(0, 0, 0, 0.35);
    backdrop-filter: blur(10px);
    pointer-events: none;
  }

  #mlcad-sidebar.mlcad-sidebar--collapsed #mlcad-settings-wrap,
  #mlcad-sidebar.mlcad-sidebar--collapsed #mlcad-layer-drawer {
    display: none !important;
  }
  #mlcad-sidebar.mlcad-sidebar--collapsed #mlcad-toolbar .mlcad-tool-btn:not(#mlcad-toolbar-toggle) {
    display: none;
  }
  #mlcad-sidebar.mlcad-sidebar--collapsed #mlcad-toolbar .mlcad-tool-separator {
    display: none;
  }

  #mlcad-settings-wrap {
    flex-shrink: 0;
    min-width: 0;
    display: flex;
    flex-direction: row;
    align-items: flex-start;
    gap: var(--mlcad-drawer-gap);
  }
  #mlcad-settings-wrap[hidden] { display: none; }

  #mlcad-settings-strip {
    flex-shrink: 0;
    display: flex;
    flex-direction: column;
    align-items: stretch;
    gap: 4px;
    padding: 6px;
    background: var(--mlcad-ui-bg);
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 8px;
    box-shadow: var(--mlcad-shadow);
    backdrop-filter: blur(12px);
  }

  #mlcad-polar-angles {
    flex-shrink: 0;
    display: inline-flex;
    flex-direction: column;
    align-items: stretch;
    gap: 4px;
    padding: 6px;
    max-width: min(280px, calc(100vw - 2 * var(--mlcad-ui-inset) - 3 * var(--mlcad-toolbar-width) - 3 * var(--mlcad-drawer-gap)));
    background: var(--mlcad-ui-bg);
    border: 1px solid var(--mlcad-ui-border);
    border-radius: 8px;
    box-shadow: var(--mlcad-shadow);
    backdrop-filter: blur(12px);
  }
  #mlcad-polar-angles[hidden] { display: none; }

  .mlcad-color-input {
    position: absolute;
    width: 0;
    height: 0;
    opacity: 0;
    pointer-events: none;
  }
  .mlcad-settings-option-btn {
    width: 100%;
    box-sizing: border-box;
    height: var(--mlcad-toolbar-width);
    justify-content: flex-start;
    gap: 8px;
    padding: 0 10px;
    font-size: 11px;
    font-weight: 500;
  }
  .mlcad-settings-option-indicator {
    flex-shrink: 0;
    width: 10px;
    height: 10px;
    border: 1px solid var(--mlcad-ui-muted);
    border-radius: 2px;
    box-sizing: border-box;
    transition: background 0.15s ease, border-color 0.15s ease;
  }
  .mlcad-settings-option-btn.active .mlcad-settings-option-indicator {
    background: var(--mlcad-accent);
    border-color: var(--mlcad-accent);
  }
  .mlcad-settings-option-text {
    overflow: hidden;
    text-overflow: ellipsis;
    white-space: nowrap;
    pointer-events: none;
    line-height: 1.2;
  }

  #mlcad-measure-overlays {
    position: absolute;
    inset: 0;
    pointer-events: none;
    z-index: var(--mlcad-z-measure);
    overflow: hidden;
  }
  .mlcad-measure-canvas {
    position: absolute;
    left: 0;
    top: 0;
    pointer-events: none;
  }
  .mlcad-measure-dot {
    position: absolute;
    width: 10px;
    height: 10px;
    border-radius: 50%;
    background: var(--mlcad-measure-accent);
    border: 2px solid rgba(255, 255, 255, 0.9);
    box-sizing: border-box;
    transform: translate(-50%, -50%);
    pointer-events: none;
  }
  .mlcad-measure-badge {
    position: absolute;
    padding: 3px 10px;
    border-radius: 14px;
    background: var(--mlcad-ui-bg-elevated);
    border: 1px solid var(--mlcad-measure-accent-border);
    color: var(--mlcad-measure-accent);
    font-size: 12px;
    font-weight: 600;
    white-space: nowrap;
    transform: translate(-50%, -50%);
    box-shadow: 0 2px 8px rgba(0, 0, 0, 0.35);
    pointer-events: none;
  }
  .mlcad-measure-badge--coordinate {
    transform: translate(-50%, calc(-50% - 16px));
  }
  .mlcad-measure-dot.mlcad-measure-selected {
    border-color: #ffd54f;
    box-shadow: 0 0 0 2px rgba(255, 213, 79, 0.55);
  }
  .mlcad-measure-badge.mlcad-measure-selected {
    border-color: rgba(255, 213, 79, 0.75);
    color: #ffd54f;
  }
  .mlcad-measure-canvas.mlcad-measure-selected {
    filter: drop-shadow(0 0 3px #ffd54f);
  }
  .mlcad-measure-live-label {
    position: absolute;
    pointer-events: none;
    color: var(--mlcad-measure-accent);
    font-size: 12px;
    font-weight: 600;
    text-shadow: 0 0 4px #000, 0 1px 3px #000;
    transform: translate(-50%, -120%);
    display: none;
  }
  #mlcad-loading {
    position: fixed; inset: 0; z-index: 100;
    display: flex; align-items: center; justify-content: center;
    background: #121418;
    transition: opacity 0.35s ease, visibility 0.35s ease;
  }
  #mlcad-loading.mlcad-loading--done {
    opacity: 0; visibility: hidden; pointer-events: none;
  }
  .mlcad-loading-spinner {
    width: 48px; height: 48px; box-sizing: border-box;
    border: 3px solid rgba(255, 255, 255, 0.12);
    border-top-color: var(--mlcad-accent);
    border-radius: 50%;
    animation: mlcad-spin 0.85s linear infinite;
  }
  @keyframes mlcad-spin { to { transform: rotate(360deg); } }

  @media (max-width: ${pn}px) {
    :root {
      --mlcad-drawer-width: min(200px, calc(100vw - 2 * var(--mlcad-ui-inset) - var(--mlcad-toolbar-width) - var(--mlcad-drawer-gap)));
      --mlcad-ui-inset: 8px;
    }
    #mlcad-sidebar {
      left: var(--mlcad-ui-inset);
      right: var(--mlcad-ui-inset);
      width: auto;
    }
    #mlcad-layer-drawer {
      margin-left: auto;
      max-width: calc(100vw - 2 * var(--mlcad-ui-inset) - var(--mlcad-toolbar-width) - var(--mlcad-drawer-gap));
    }
    .mlcad-layer-action-btn {
      min-height: 28px;
      padding: 3px 6px;
      font-size: 11px;
      gap: 4px;
    }
    .mlcad-layer-action-btn svg { width: 12px; height: 12px; }
    .mlcad-layer-zoom {
      width: 20px;
      height: 20px;
    }
    .mlcad-layer-zoom svg {
      width: 12px;
      height: 12px;
    }
  }
`;function ja(t,e="measure"){const n=e==="measure"?$a():"",r=e==="measure"?Ba():"",a=e==="view"?We():"";return`
  <div id="mlcad-loading" aria-hidden="true" style="background:${t}">
    <div class="mlcad-loading-spinner"></div>
  </div>
  <div id="mlcad-root">
    <aside id="mlcad-sidebar">
      <nav id="mlcad-toolbar" data-i18n-attr="aria-label" data-i18n-key="toolbar.viewerTools" aria-label="Viewer tools">
        ${$(M.zoomExtent,"Zoom extents",{"data-action":"fit","data-i18n-key":"toolbar.zoomExtents","data-i18n-attr":"title aria-label"})}
        ${e==="measure"?ke():""}
        ${n}
        ${e==="measure"?ke():""}
        ${$(M.layer,"Layers",{id:"mlcad-layers-btn","aria-haspopup":"dialog","aria-expanded":"false","data-i18n-key":"toolbar.layers","data-i18n-attr":"title aria-label"})}
        ${r}
        ${a}
        ${$(M.chevronUp,"Collapse toolbar",{id:"mlcad-toolbar-toggle","aria-expanded":"true","data-i18n-key":"toolbar.collapse","data-i18n-attr":"title aria-label"})}
      </nav>
      ${e==="measure"?Pa():""}
      <div id="mlcad-layer-drawer" role="dialog" data-i18n-attr="aria-label" data-i18n-key="layers.title" aria-label="Layers" hidden>
        <div class="mlcad-drawer-header">
          <span data-i18n-key="layers.title" data-i18n-text>Layers</span>
          <button type="button" class="mlcad-drawer-close" id="mlcad-layer-close" data-i18n-key="layers.close" data-i18n-attr="aria-label" aria-label="Close layers">×</button>
        </div>
        <div class="mlcad-layer-actions">
          <button type="button" class="mlcad-layer-action-btn" id="mlcad-layer-show-all">
            ${M.layerOn}<span data-i18n-key="layers.showAll" data-i18n-text>Show all</span>
          </button>
          <button type="button" class="mlcad-layer-action-btn" id="mlcad-layer-hide-all">
            ${M.layerOff}<span data-i18n-key="layers.hideAll" data-i18n-text>Hide all</span>
          </button>
        </div>
        <div id="mlcad-layer-list"></div>
      </div>
    </aside>
    ${e==="measure"?'<footer id="mlcad-status-bar" aria-live="polite"></footer>':""}
  </div>`}function ke(){return'<div class="mlcad-tool-separator" aria-hidden="true"></div>'}function $a(){return`
        ${$(M.measureDistance,"Measure distance",{"data-action":"measure","data-measure-mode":"distance","data-i18n-key":"toolbar.measureDistance","data-i18n-attr":"title aria-label"})}
        ${$(M.measureAngle,"Measure angle",{"data-action":"measure","data-measure-mode":"angle","data-i18n-key":"toolbar.measureAngle","data-i18n-attr":"title aria-label"})}
        ${$(M.measureArc,"Measure arc length",{"data-action":"measure","data-measure-mode":"arc","data-i18n-key":"toolbar.measureArc","data-i18n-attr":"title aria-label"})}
        ${$(M.measureArea,"Measure area",{"data-action":"measure","data-measure-mode":"area","data-i18n-key":"toolbar.measureArea","data-i18n-attr":"title aria-label"})}
        ${$(M.measureCoordinate,"Measure coordinates",{"data-action":"measure","data-measure-mode":"coordinate","data-i18n-key":"toolbar.measureCoordinate","data-i18n-attr":"title aria-label"})}
        ${$(M.clearMeasurements,"Clear measurements",{"data-action":"clear-measurements","data-i18n-key":"toolbar.clearMeasurements","data-i18n-attr":"title aria-label"})}`}function Ba(){return $(M.setting,"Measure settings",{id:"mlcad-settings-btn","aria-haspopup":"true","aria-expanded":"false","data-i18n-key":"toolbar.settings","data-i18n-attr":"title aria-label"})}function Zt(t,e){const n=e.title??t.meta.title??"CAD Drawing",r=Re(t),a=e.viewerRuntime,i=_e(),o=r.compression,l=`#${t.meta.background.toString(16).padStart(6,"0")}`,s=Ge(t.meta.locale)??"en",c=t.meta.viewerMode??"measure";return`<!DOCTYPE html>
<html lang="${s}">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1" />
  <meta name="generator" content="mlightcad-cad-html-plugin" />
  <title>${Ua(n)}</title>
  <style>${Ia}</style>
</head>
<body>
${ja(l,c)}
  <script id="mlcad-snapshot" type="${i}+${o};base64">${r.payload}<\/script>
  <script>${Ha(a)}<\/script>
</body>
</html>`}function Ua(t){return t.replace(/&/g,"&amp;").replace(/</g,"&lt;").replace(/>/g,"&gt;").replace(/"/g,"&quot;")}function Ha(t){return t.replace(/<\/script/gi,"<\\/script")}const Ta=400;function q(t={}){return{exportInvisibleLayers:t.exportInvisibleLayers!==!1,initialView:t.initialView??"fit",viewerMode:t.viewerMode??"measure"}}function Ke(t){const e=t.activeLayoutView,n=e.center,r=e.trCamera.zoom,a=Math.max(e.height,1),i=r*(2*Ta)/a;return{centerX:n.x,centerY:n.y,zoom:i}}function Da(){return{minX:0,minY:0,maxX:0,maxY:0,valid:!1}}function Va(t,e,n){if(e.length<3)return;const r=n[0],a=n[1];for(let i=0;i+2<e.length;i+=3){const o=xe(e[i],r),l=xe(e[i+1],a);t.valid?(o<t.minX&&(t.minX=o),o>t.maxX&&(t.maxX=o),l<t.minY&&(t.minY=l),l>t.maxY&&(t.maxY=l)):(t.minX=t.maxX=o,t.minY=t.maxY=l,t.valid=!0)}}function Me(t,e){Va(t,e.positions,e.offset)}function Fa(t){return t.valid?{minX:t.minX,minY:t.minY,maxX:t.maxX,maxY:t.maxY}:null}function Ra(t,e){const n=Da();for(const r of t)Me(n,r);for(const r of e)Me(n,r);return Fa(n)}class qe{build(e,n,r={}){return this.buildSync(e,n,r)}async buildAsync(e,n,r={}){await V();const a=r.exportInvisibleLayers!==!1,i=a?void 0:c=>at(e,c,a),o=_t(n,{title:r.title,background:r.background}),l=[];e.layers.forEach(c=>{at(e,c.name,a)&&l.push({name:c.name,color:c.color.RGB??16777215,visible:!c.isOff&&!c.isFrozen})});const s=[];for(const[c,d]of e.layouts){const u=[],f=[];for(const[,g]of d.layers){if(!at(e,g.name,a))continue;const p=Rt(g.internalObject);u.push(...p.lineBatches),f.push(...p.meshBatches),await V()}s.push({btrId:c,name:Se(n,c),isModelSpace:c===e.modelSpaceBtrId,lineBatches:u,meshBatches:f,osnap:Le(r)?Nt(n,c,{includeLayer:i}):void 0}),await V()}return{version:ot,meta:Ce(o,r,s,e.activeLayoutBtrId||e.modelSpaceBtrId),layers:l,layouts:s,activeLayoutBtrId:e.activeLayoutBtrId||e.modelSpaceBtrId}}buildSync(e,n,r){const a=r.exportInvisibleLayers!==!1,i=a?void 0:c=>at(e,c,a),o=_t(n,{title:r.title,background:r.background}),l=[];e.layers.forEach(c=>{at(e,c.name,a)&&l.push({name:c.name,color:c.color.RGB??16777215,visible:!c.isOff&&!c.isFrozen})});const s=[];return e.layouts.forEach((c,d)=>{const u=[],f=[];for(const[,g]of c.layers){if(!at(e,g.name,a))continue;const p=Rt(g.internalObject);u.push(...p.lineBatches),f.push(...p.meshBatches)}s.push({btrId:d,name:Se(n,d),isModelSpace:d===e.modelSpaceBtrId,lineBatches:u,meshBatches:f,osnap:Le(r)?Nt(n,d,{includeLayer:i}):void 0})}),{version:ot,meta:Ce(o,r,s,e.activeLayoutBtrId||e.modelSpaceBtrId),layers:l,layouts:s,activeLayoutBtrId:e.activeLayoutBtrId||e.modelSpaceBtrId}}}function Ce(t,e,n,r){const a=n.find(l=>l.btrId===r)??n[0],i=a?Ra(a.lineBatches,a.meshBatches):null,o=e.initialView??"fit";return{title:t.title,createdAt:new Date().toISOString(),extents:t.extents,viewExtents:i??void 0,units:t.units,background:t.background,locale:e.locale??y.currentLocale,initialView:o,viewState:o==="current"?e.viewState:void 0,viewerMode:e.viewerMode??"measure"}}function Le(t){return(t.viewerMode??"measure")==="measure"}function at(t,e,n){if(n)return!0;const r=t.layers.get(e);return r?!r.isOff&&!r.isFrozen:!0}function Se(t,e){for(const n of t.tables.blockTable.newIterator())if(n.objectId===e)return n.name;return e}const _a="./viewer-runtime.iife.js";class Je{constructor(){this._snapshotBuilder=new qe}async prepareAcTrView2dForHtmlExport(e,n={}){if(!e||!("cadScene"in e)||!e.cadScene)throw new Error("CAD scene is not available. Open a drawing before exporting to HTML.");if(!(e instanceof mn))throw new Error("HTML export requires a 2D CAD view. Open a drawing before exporting.");const r=q(n);return await e.ensureEntitiesConvertedForExport({includeInvisibleLayers:r.exportInvisibleLayers}),await V(),e}async convert(e,n={},r){const a=ut.instance,i=q(n);await a.withBusyIndicator(async()=>{await V();const o=a.curDocument,l=await this.prepareAcTrView2dForHtmlExport(r??a.curView,i),s=e||o.fileName||o.docTitle,c=await this._snapshotBuilder.buildAsync(l.cadScene,o.database,{title:gn(s),background:l.backgroundColor,exportInvisibleLayers:i.exportInvisibleLayers,initialView:i.initialView,viewerMode:i.viewerMode,viewState:i.initialView==="current"?Ke(l):void 0});await V();const d=await this.loadViewerRuntime(a.htmlViewerRuntimeUrl);await V();const u=Zt(c,{title:c.meta.title,viewerRuntime:d});await V(),this.downloadHtml(u,hn(s,"html"))})}async packSnapshot(e,n){const r=ut.instance;await r.withBusyIndicator(async()=>{await V();const a=await this.loadViewerRuntime(r.htmlViewerRuntimeUrl);await V();const i=Zt(e,{title:e.meta.title,viewerRuntime:a});await V(),this.downloadHtml(i,n)})}async loadViewerRuntime(e){const n=e!=null?String(e):_a,r=await fetch(n);if(!r.ok)throw new Error(`Failed to load HTML viewer runtime from "${n}" (${r.status}). Build @mlightcad/cad-html-plugin and copy viewer-runtime.iife.js to your app assets.`);return r.text()}downloadHtml(e,n){const r=new Blob([e],{type:"text/html;charset=utf-8"}),a=URL.createObjectURL(r),i=document.createElement("a");i.href=a,i.download=n,document.body.appendChild(i),i.click(),document.body.removeChild(i),window.setTimeout(()=>URL.revokeObjectURL(a),6e4)}}class Qe extends fn{async execute(e){const n=await this.promptOptions();n&&await new Je().convert(e.doc.fileName||e.doc.docTitle,n,e.view)}async promptOptions(){const e=await this.promptExportInvisibleLayers();if(e===void 0)return;const n=await this.promptInitialView();if(n===void 0)return;const r=await this.promptViewerMode();if(r!==void 0)return q({exportInvisibleLayers:e,initialView:n,viewerMode:r})}async promptExportInvisibleLayers(){const e=q(),n=e.exportInvisibleLayers?"Yes":"No",r=new Ct(`${y.t("jig.chtml.exportInvisibleLayers")} <${n}>`);r.allowNone=!0;const a=r.keywords.add(y.t("jig.chtml.keywords.yes.display"),y.t("jig.chtml.keywords.yes.global"),y.t("jig.chtml.keywords.yes.local")),i=r.keywords.add(y.t("jig.chtml.keywords.no.display"),y.t("jig.chtml.keywords.no.global"),y.t("jig.chtml.keywords.no.local"));r.keywords.default=e.exportInvisibleLayers?a:i;const o=await ut.instance.editor.getKeywords(r);if(o.status!==j.Cancel){if(o.status===j.None)return e.exportInvisibleLayers;if(o.status===j.OK||o.status===j.Keyword)return o.stringResult?o.stringResult==="Yes":e.exportInvisibleLayers}}async promptInitialView(){const e=q(),n=e.initialView==="current"?y.t("jig.chtml.keywords.current.global"):y.t("jig.chtml.keywords.extents.global"),r=new Ct(`${y.t("jig.chtml.initialView")} <${n}>`);r.allowNone=!0;const a=r.keywords.add(y.t("jig.chtml.keywords.extents.display"),y.t("jig.chtml.keywords.extents.global"),y.t("jig.chtml.keywords.extents.local")),i=r.keywords.add(y.t("jig.chtml.keywords.current.display"),y.t("jig.chtml.keywords.current.global"),y.t("jig.chtml.keywords.current.local"));r.keywords.default=e.initialView==="current"?i:a;const o=await ut.instance.editor.getKeywords(r);if(o.status!==j.Cancel){if(o.status===j.None)return e.initialView;if(o.status===j.OK||o.status===j.Keyword)return o.stringResult?o.stringResult==="Current"?"current":"fit":e.initialView}}async promptViewerMode(){const e=q(),n=e.viewerMode==="view"?y.t("jig.chtml.keywords.view.global"):y.t("jig.chtml.keywords.measure.global"),r=new Ct(`${y.t("jig.chtml.viewerMode")} <${n}>`);r.allowNone=!0;const a=r.keywords.add(y.t("jig.chtml.keywords.view.display"),y.t("jig.chtml.keywords.view.global"),y.t("jig.chtml.keywords.view.local")),i=r.keywords.add(y.t("jig.chtml.keywords.measure.display"),y.t("jig.chtml.keywords.measure.global"),y.t("jig.chtml.keywords.measure.local"));r.keywords.default=e.viewerMode==="view"?a:i;const o=await ut.instance.editor.getKeywords(r);if(o.status!==j.Cancel){if(o.status===j.None)return e.viewerMode;if(o.status===j.OK||o.status===j.Keyword)return o.stringResult?o.stringResult==="View"?"view":"measure":e.viewerMode}}}const Oa="1.5.8",Ea={version:Oa};class Na{constructor(){this.name="HtmlPlugin",this.version=Ea.version,this.description="HTML export (-chtml) command",this.registeredCommands=[]}onLoad(e,n){const r=un.SYSTEMT_COMMAND_GROUP_NAME,a=new Qe;n.addCommand(r,"-chtml","-chtml",a),this.registeredCommands.push({group:r,name:"-chtml"}),n.lookupGlobalCmd("chtml")||(n.addCommand(r,"chtml","chtml",a),this.registeredCommands.push({group:r,name:"chtml"}))}onUnload(e,n){for(const r of this.registeredCommands)n.removeCmd(r.group,r.name);this.registeredCommands=[]}}async function Za(){return new Na}const Xa=Object.freeze(Object.defineProperty({__proto__:null,ACEX_SNAPSHOT_COMPRESSION:De,ACEX_SNAPSHOT_VERSION:ot,AcApExportHtmlCmd:Qe,AcApHtmlConvertor:Je,AcApHtmlSnapshotBuilder:qe,HTML_PLUGIN_NAME:Pe,HTML_PLUGIN_TRIGGERS:Ie,buildOsnapCatalog:Nt,buildViewerMetadata:_t,captureAcApHtmlViewState:Ke,collectBatchesFromObject3D:Rt,compressSnapshotBinary:Ve,createHtmlPlugin:Za,encodeSnapshot:Re,encodeSnapshotBinary:Fe,exportActiveBatchedLine2Slice:Ne,exportActiveBatchedSlice:bt,exportBufferGeometrySlice:Vt,packHtml:Zt,resolveAcApHtmlExportOptions:q,resolveAcExHtmlLocale:Ge,snapshotMimeType:_e},Symbol.toStringTag,{value:"Module"}));export{Wa as i};
