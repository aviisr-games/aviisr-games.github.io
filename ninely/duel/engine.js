(function dartProgram(){function copyProperties(a,b){var t=Object.keys(a)
for(var s=0;s<t.length;s++){var r=t[s]
b[r]=a[r]}}function mixinPropertiesHard(a,b){var t=Object.keys(a)
for(var s=0;s<t.length;s++){var r=t[s]
if(!b.hasOwnProperty(r)){b[r]=a[r]}}}function mixinPropertiesEasy(a,b){Object.assign(b,a)}var z=function(){var t=function(){}
t.prototype={p:{}}
var s=new t()
if(!(Object.getPrototypeOf(s)&&Object.getPrototypeOf(s).p===t.prototype.p))return false
try{if(typeof navigator!="undefined"&&typeof navigator.userAgent=="string"&&navigator.userAgent.indexOf("Chrome/")>=0)return true
if(typeof version=="function"&&version.length==0){var r=version()
if(/^\d+\.\d+\.\d+\.\d+$/.test(r))return true}}catch(q){}return false}()
function inherit(a,b){a.prototype.constructor=a
a.prototype["$i"+a.name]=a
if(b!=null){if(z){Object.setPrototypeOf(a.prototype,b.prototype)
return}var t=Object.create(b.prototype)
copyProperties(a.prototype,t)
a.prototype=t}}function inheritMany(a,b){for(var t=0;t<b.length;t++){inherit(b[t],a)}}function mixinEasy(a,b){mixinPropertiesEasy(b.prototype,a.prototype)
a.prototype.constructor=a}function mixinHard(a,b){mixinPropertiesHard(b.prototype,a.prototype)
a.prototype.constructor=a}function lazy(a,b,c,d){var t=a
a[b]=t
a[c]=function(){if(a[b]===t){a[b]=d()}a[c]=function(){return this[b]}
return a[b]}}function lazyFinal(a,b,c,d){var t=a
a[b]=t
a[c]=function(){if(a[b]===t){var s=d()
if(a[b]!==t){A.ev(b)}a[b]=s}var r=a[b]
a[c]=function(){return r}
return r}}function makeConstList(a,b){if(b!=null)A.b(a,b)
a.$flags=7
return a}function convertToFastObject(a){function t(){}t.prototype=a
new t()
return a}function convertAllToFastObject(a){for(var t=0;t<a.length;++t){convertToFastObject(a[t])}}var y=0
function instanceTearOffGetter(a,b){var t=null
return a?function(c){if(t===null)t=A.bw(b)
return new t(c,this)}:function(){if(t===null)t=A.bw(b)
return new t(this,null)}}function staticTearOffGetter(a){var t=null
return function(){if(t===null)t=A.bw(a).prototype
return t}}var x=0
function tearOffParameters(a,b,c,d,e,f,g,h,i,j){if(typeof h=="number"){h+=x}return{co:a,iS:b,iI:c,rC:d,dV:e,cs:f,fs:g,fT:h,aI:i||0,nDA:j}}function installStaticTearOff(a,b,c,d,e,f,g,h){var t=tearOffParameters(a,true,false,c,d,e,f,g,h,false)
var s=staticTearOffGetter(t)
a[b]=s}function installInstanceTearOff(a,b,c,d,e,f,g,h,i,j){c=!!c
var t=tearOffParameters(a,false,c,d,e,f,g,h,i,!!j)
var s=instanceTearOffGetter(c,t)
a[b]=s}function setOrUpdateInterceptorsByTag(a){var t=v.interceptorsByTag
if(!t){v.interceptorsByTag=a
return}copyProperties(a,t)}function setOrUpdateLeafTags(a){var t=v.leafTags
if(!t){v.leafTags=a
return}copyProperties(a,t)}function updateTypes(a){var t=v.types
var s=t.length
t.push.apply(t,a)
return s}function updateHolder(a,b){copyProperties(b,a)
return a}var hunkHelpers=function(){var t=function(a,b,c,d,e){return function(f,g,h,i){return installInstanceTearOff(f,g,a,b,c,d,[h],i,e,false)}},s=function(a,b,c,d){return function(e,f,g,h){return installStaticTearOff(e,f,a,b,c,[g],h,d)}}
return{inherit:inherit,inheritMany:inheritMany,mixin:mixinEasy,mixinHard:mixinHard,installStaticTearOff:installStaticTearOff,installInstanceTearOff:installInstanceTearOff,_instance_0u:t(0,0,null,["$0"],0),_instance_1u:t(0,1,null,["$1"],0),_instance_2u:t(0,2,null,["$2"],0),_instance_0i:t(1,0,null,["$0"],0),_instance_1i:t(1,1,null,["$1"],0),_instance_2i:t(1,2,null,["$2"],0),_static_0:s(0,null,["$0"],0),_static_1:s(1,null,["$1"],0),_static_2:s(2,null,["$2"],0),makeConstList:makeConstList,lazy:lazy,lazyFinal:lazyFinal,updateHolder:updateHolder,convertToFastObject:convertToFastObject,updateTypes:updateTypes,setOrUpdateInterceptorsByTag:setOrUpdateInterceptorsByTag,setOrUpdateLeafTags:setOrUpdateLeafTags}}()
function initializeDeferredHunk(a){x=v.types.length
a(hunkHelpers,v,w,$)}var J={
aR(a,b){return A.b(new Array(a),b.q("h<0>"))},
bH(a){if(a<256)switch(a){case 9:case 10:case 11:case 12:case 13:case 32:case 133:case 160:return!0
default:return!1}switch(a){case 5760:case 8192:case 8193:case 8194:case 8195:case 8196:case 8197:case 8198:case 8199:case 8200:case 8201:case 8202:case 8232:case 8233:case 8239:case 8287:case 12288:case 65279:return!0
default:return!1}},
cU(a,b){var t,s
for(t=a.length;b<t;){s=a.charCodeAt(b)
if(s!==32&&s!==13&&!J.bH(s))break;++b}return b},
cV(a,b){var t,s,r
for(t=a.length;b>0;b=s){s=b-1
if(!(s<t))return A.a(a,s)
r=a.charCodeAt(s)
if(r!==32&&r!==13&&!J.bH(r))break}return b},
K(a){if(typeof a=="number"){if(Math.floor(a)==a)return J.a_.prototype
return J.av.prototype}if(typeof a=="string")return J.P.prototype
if(a==null)return J.a0.prototype
if(typeof a=="boolean")return J.au.prototype
if(Array.isArray(a))return J.h.prototype
if(typeof a=="function")return J.a2.prototype
if(typeof a=="object"){if(a instanceof A.d){return a}else{return J.Q.prototype}}if(!(a instanceof A.d))return J.S.prototype
return a},
en(a){if(typeof a=="string")return J.P.prototype
if(a==null)return a
if(Array.isArray(a))return J.h.prototype
if(!(a instanceof A.d))return J.S.prototype
return a},
by(a,b){if(a==null)return b==null
if(typeof a!="object")return b!=null&&a===b
return J.K(a).C(a,b)},
aM(a){return J.K(a).gn(a)},
bz(a){return J.en(a).gv(a)},
cF(a){return J.K(a).gu(a)},
Y(a){return J.K(a).j(a)},
as:function as(){},
au:function au(){},
a0:function a0(){},
Q:function Q(){},
D:function D(){},
b_:function b_(){},
S:function S(){},
a2:function a2(){},
h:function h(a){this.$ti=a},
at:function at(){},
aS:function aS(a){this.$ti=a},
al:function al(a,b,c){var _=this
_.a=a
_.b=b
_.c=0
_.d=null
_.$ti=c},
a1:function a1(){},
a_:function a_(){},
av:function av(){},
P:function P(){}},A={bl:function bl(){},
cX(a){return new A.R("Field '"+a+"' has not been initialized.")},
cW(a){return new A.R("Field '"+a+"' has already been initialized.")},
cn(a){var t,s
for(t=$.y.length,s=0;s<t;++s)if(a===$.y[s])return!0
return!1},
R:function R(a){this.a=a},
cq(a){var t=A.cp(a)
if(t!=null)return t
return"minified:"+a},
l(a){var t
if(typeof a=="string")return a
if(typeof a=="number"){if(a!==0)return""+a}else if(!0===a)return"true"
else if(!1===a)return"false"
else if(a==null)return"null"
t=J.Y(a)
return t},
ax(a){var t,s=$.bL
if(s==null)s=$.bL=Symbol("identityHashCode")
t=a[s]
if(t==null){t=Math.random()*0x3fffffff|0
a[s]=t}return t},
bM(a,b){var t,s=/^\s*[+-]?((0x[a-f0-9]+)|(\d+)|([a-z0-9]+))\s*$/i.exec(a)
if(s==null)return null
if(3>=s.length)return A.a(s,3)
t=s[3]
if(t!=null)return parseInt(a,10)
if(s[2]!=null)return parseInt(a,16)
return null},
ay(a){var t,s,r,q
if(a instanceof A.d)return A.n(A.aK(a),null)
t=J.K(a)
if(t===B.v||t===B.w||u.o.b(a)){s=B.h(a)
if(s!=="Object"&&s!=="")return s
r=a.constructor
if(typeof r=="function"){q=r.name
if(typeof q=="string"&&q!=="Object"&&q!=="")return q}}return A.n(A.aK(a),null)},
d_(a){var t,s,r
if(typeof a=="number"||A.bv(a))return J.Y(a)
if(typeof a=="string")return JSON.stringify(a)
if(a instanceof A.A)return a.j(0)
t=$.cD()
for(s=0;s<1;++s){r=t[s].ag(a)
if(r!=null)return r}return"Instance of '"+A.ay(a)+"'"},
bN(a){var t
if(0<=a){if(a<=65535)return String.fromCharCode(a)
if(a<=1114111){t=a-65536
return String.fromCharCode((B.b.U(t,10)|55296)>>>0,t&1023|56320)}}throw A.c(A.az(a,0,1114111,null,null))},
a(a,b){if(a==null)J.bz(a)
throw A.c(A.ck(a,b))},
ck(a,b){var t,s="index"
if(!A.ce(b))return new A.z(!0,b,s,null)
t=J.bz(a)
if(b<0||b>=t)return new A.ar(t,!0,b,s,"Index out of range")
return new A.a7(null,null,!0,b,s,"Value not in range")},
ek(a){return new A.z(!0,a,null,null)},
c(a){return A.i(a,new Error())},
i(a,b){var t
if(a==null)a=new A.ab()
b.dartException=a
t=A.ew
if("defineProperty" in Object){Object.defineProperty(b,"message",{get:t})
b.name=""}else b.toString=t
return b},
ew(){return J.Y(this.dartException)},
ai(a,b){throw A.i(a,b==null?new Error():b)},
bg(a,b,c){var t
if(b==null)b=0
if(c==null)c=0
t=Error()
A.ai(A.dV(a,b,c),t)},
dV(a,b,c){var t,s,r,q,p,o,n,m,l
if(typeof b=="string")t=b
else{s="[]=;add;removeWhere;retainWhere;removeRange;setRange;setInt8;setInt16;setInt32;setUint8;setUint16;setUint32;setFloat32;setFloat64".split(";")
r=s.length
q=b
if(q>r){c=q/r|0
q%=r}t=s[q]}p=typeof c=="string"?c:"modify;remove from;add to".split(";")[c]
o=u.j.b(a)?"list":"ByteData"
n=a.$flags|0
m="a "
if((n&4)!==0)l="constant "
else if((n&2)!==0){l="unmodifiable "
m="an "}else l=(n&1)!==0?"fixed-length ":""
return new A.ac("'"+t+"': Cannot "+p+" "+m+l+o)},
co(a){throw A.c(A.bi(a))},
x(a){var t,s,r,q,p,o
a=A.eu(a.replace(String({}),"$receiver$"))
t=a.match(/\\\$[a-zA-Z]+\\\$/g)
if(t==null)t=A.b([],u.s)
s=t.indexOf("\\$arguments\\$")
r=t.indexOf("\\$argumentsExpr\\$")
q=t.indexOf("\\$expr\\$")
p=t.indexOf("\\$method\\$")
o=t.indexOf("\\$receiver\\$")
return new A.b8(a.replace(new RegExp("\\\\\\$arguments\\\\\\$","g"),"((?:x|[^x])*)").replace(new RegExp("\\\\\\$argumentsExpr\\\\\\$","g"),"((?:x|[^x])*)").replace(new RegExp("\\\\\\$expr\\\\\\$","g"),"((?:x|[^x])*)").replace(new RegExp("\\\\\\$method\\\\\\$","g"),"((?:x|[^x])*)").replace(new RegExp("\\\\\\$receiver\\\\\\$","g"),"((?:x|[^x])*)"),s,r,q,p,o)},
b9(a){return function($expr$){var $argumentsExpr$="$arguments$"
try{$expr$.$method$($argumentsExpr$)}catch(t){return t.message}}(a)},
bW(a){return function($expr$){try{$expr$.$method$}catch(t){return t.message}}(a)},
bm(a,b){var t=b==null,s=t?null:b.method
return new A.aw(a,s,t?null:b.receiver)},
ex(a){if(a==null)return new A.aZ(a)
if(typeof a!=="object")return a
if("dartException" in a)return A.M(a,a.dartException)
return A.ej(a)},
M(a,b){if(u.C.b(b))if(b.$thrownJsError==null)b.$thrownJsError=a
return b},
ej(a){var t,s,r,q,p,o,n,m,l,k,j,i,h
if(!("message" in a))return a
t=a.message
if("number" in a&&typeof a.number=="number"){s=a.number
r=s&65535
if((B.b.U(s,16)&8191)===10)switch(r){case 438:return A.M(a,A.bm(A.l(t)+" (Error "+r+")",null))
case 445:case 5007:A.l(t)
return A.M(a,new A.a6())}}if(a instanceof TypeError){q=$.ct()
p=$.cu()
o=$.cv()
n=$.cw()
m=$.cz()
l=$.cA()
k=$.cy()
$.cx()
j=$.cC()
i=$.cB()
h=q.p(t)
if(h!=null)return A.M(a,A.bm(A.aI(t),h))
else{h=p.p(t)
if(h!=null){h.method="call"
return A.M(a,A.bm(A.aI(t),h))}else if(o.p(t)!=null||n.p(t)!=null||m.p(t)!=null||l.p(t)!=null||k.p(t)!=null||n.p(t)!=null||j.p(t)!=null||i.p(t)!=null){A.aI(t)
return A.M(a,new A.a6())}}return A.M(a,new A.aF(typeof t=="string"?t:""))}if(a instanceof RangeError){if(typeof t=="string"&&t.indexOf("call stack")!==-1)return new A.aa()
t=function(b){try{return String(b)}catch(g){}return null}(a)
return A.M(a,new A.z(!1,null,null,typeof t=="string"?t.replace(/^RangeError:\s*/,""):t))}if(typeof InternalError=="function"&&a instanceof InternalError)if(typeof t=="string"&&t==="too much recursion")return new A.aa()
return a},
et(a){if(a==null)return J.aM(a)
if(typeof a=="object")return A.ax(a)
return J.aM(a)},
cN(a1){var t,s,r,q,p,o,n,m,l,k,j=a1.co,i=a1.iS,h=a1.iI,g=a1.nDA,f=a1.aI,e=a1.fs,d=a1.cs,c=e[0],b=d[0],a=j[c],a0=a1.fT
a0.toString
t=i?Object.create(new A.aC().constructor.prototype):Object.create(new A.N(null,null).constructor.prototype)
t.$initialize=t.constructor
s=i?function static_tear_off(){this.$initialize()}:function tear_off(a2,a3){this.$initialize(a2,a3)}
t.constructor=s
s.prototype=t
t.$_name=c
t.$_target=a
r=!i
if(r)q=A.bE(c,a,h,g)
else{t.$static_name=c
q=a}t.$S=A.cJ(a0,i,h)
t[b]=q
for(p=q,o=1;o<e.length;++o){n=e[o]
if(typeof n=="string"){m=j[n]
l=n
n=m}else l=""
k=d[o]
if(k!=null){if(r)n=A.bE(l,n,h,g)
t[k]=n}if(o===f)p=n}t.$C=p
t.$R=a1.rC
t.$D=a1.dV
return s},
cJ(a,b,c){if(typeof a=="number")return a
if(typeof a=="string"){if(b)throw A.c("Cannot compute signature for static tearoff.")
return function(d,e){return function(){return e(this,d)}}(a,A.cG)}throw A.c("Error in functionType of tearoff")},
cK(a,b,c,d){var t=A.bD
switch(b?-1:a){case 0:return function(e,f){return function(){return f(this)[e]()}}(c,t)
case 1:return function(e,f){return function(g){return f(this)[e](g)}}(c,t)
case 2:return function(e,f){return function(g,h){return f(this)[e](g,h)}}(c,t)
case 3:return function(e,f){return function(g,h,i){return f(this)[e](g,h,i)}}(c,t)
case 4:return function(e,f){return function(g,h,i,j){return f(this)[e](g,h,i,j)}}(c,t)
case 5:return function(e,f){return function(g,h,i,j,k){return f(this)[e](g,h,i,j,k)}}(c,t)
default:return function(e,f){return function(){return e.apply(f(this),arguments)}}(d,t)}},
bE(a,b,c,d){if(c)return A.cM(a,b,d)
return A.cK(b.length,d,a,b)},
cL(a,b,c,d){var t=A.bD,s=A.cH
switch(b?-1:a){case 0:throw A.c(new A.aA("Intercepted function with no arguments."))
case 1:return function(e,f,g){return function(){return f(this)[e](g(this))}}(c,s,t)
case 2:return function(e,f,g){return function(h){return f(this)[e](g(this),h)}}(c,s,t)
case 3:return function(e,f,g){return function(h,i){return f(this)[e](g(this),h,i)}}(c,s,t)
case 4:return function(e,f,g){return function(h,i,j){return f(this)[e](g(this),h,i,j)}}(c,s,t)
case 5:return function(e,f,g){return function(h,i,j,k){return f(this)[e](g(this),h,i,j,k)}}(c,s,t)
case 6:return function(e,f,g){return function(h,i,j,k,l){return f(this)[e](g(this),h,i,j,k,l)}}(c,s,t)
default:return function(e,f,g){return function(){var r=[g(this)]
Array.prototype.push.apply(r,arguments)
return e.apply(f(this),r)}}(d,s,t)}},
cM(a,b,c){var t,s
if($.bB==null)$.bB=A.bA("interceptor")
if($.bC==null)$.bC=A.bA("receiver")
t=b.length
s=A.cL(t,c,a,b)
return s},
bw(a){return A.cN(a)},
cG(a,b){return A.bc(v.typeUniverse,A.aK(a.a),b)},
bD(a){return a.a},
cH(a){return a.b},
bA(a){var t,s,r,q=new A.N("receiver","interceptor"),p=Object.getOwnPropertyNames(q)
p.$flags=1
t=p
for(p=t.length,s=0;s<p;++s){r=t[s]
if(q[r]===a)return r}throw A.c(A.bh("Field name "+a+" not found."))},
cm(a){return v.getIsolateTag(a)},
em(a,b){var t=b.length,s=v.rttc[""+t+";"+a]
if(s==null)return null
if(t===0)return s
if(t===s.length)return s.apply(null,b)
return s(b)},
eu(a){if(/[[\]{}()*+?.\\^$|]/.test(a))return a.replace(/[[\]{}()*+?.\\^$|]/g,"\\$&")
return a},
a8:function a8(){},
b8:function b8(a,b,c,d,e,f){var _=this
_.a=a
_.b=b
_.c=c
_.d=d
_.e=e
_.f=f},
a6:function a6(){},
aw:function aw(a,b,c){this.a=a
this.b=b
this.c=c},
aF:function aF(a){this.a=a},
aZ:function aZ(a){this.a=a},
A:function A(){},
ao:function ao(){},
aE:function aE(){},
aC:function aC(){},
N:function N(a,b){this.a=a
this.b=b},
aA:function aA(a){this.a=a},
a3:function a3(a){var _=this
_.a=0
_.f=_.e=_.d=_.c=_.b=null
_.r=0
_.$ti=a},
aT:function aT(a,b){this.a=a
this.b=b
this.c=null},
bo(a,b){var t=b.c
return t==null?b.c=A.af(a,"bF",[b.x]):t},
bO(a){var t=a.w
if(t===6||t===7)return A.bO(a.x)
return t===11||t===12},
d1(a){return a.as},
aJ(a){return A.bt(v.typeUniverse,a,!1)},
J(a0,a1,a2,a3){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a=a1.w
switch(a){case 5:case 1:case 2:case 3:case 4:return a1
case 6:t=a1.x
s=A.J(a0,t,a2,a3)
if(s===t)return a1
return A.c3(a0,s,!0)
case 7:t=a1.x
s=A.J(a0,t,a2,a3)
if(s===t)return a1
return A.c2(a0,s,!0)
case 8:r=a1.y
q=A.T(a0,r,a2,a3)
if(q===r)return a1
return A.af(a0,a1.x,q)
case 9:p=a1.x
o=A.J(a0,p,a2,a3)
n=a1.y
m=A.T(a0,n,a2,a3)
if(o===p&&m===n)return a1
return A.br(a0,o,m)
case 10:l=a1.x
k=a1.y
j=A.T(a0,k,a2,a3)
if(j===k)return a1
return A.c4(a0,l,j)
case 11:i=a1.x
h=A.J(a0,i,a2,a3)
g=a1.y
f=A.eg(a0,g,a2,a3)
if(h===i&&f===g)return a1
return A.c1(a0,h,f)
case 12:e=a1.y
a3+=e.length
d=A.T(a0,e,a2,a3)
p=a1.x
o=A.J(a0,p,a2,a3)
if(d===e&&o===p)return a1
return A.bs(a0,o,d,!0)
case 13:c=a1.x
if(c<a3)return a1
b=a2[c-a3]
if(b==null)return a1
return b
default:throw A.c(A.an("Attempted to substitute unexpected RTI kind "+a))}},
T(a,b,c,d){var t,s,r,q,p=b.length,o=A.bd(p)
for(t=!1,s=0;s<p;++s){r=b[s]
q=A.J(a,r,c,d)
if(q!==r)t=!0
o[s]=q}return t?o:b},
eh(a,b,c,d){var t,s,r,q,p,o,n=b.length,m=A.bd(n)
for(t=!1,s=0;s<n;s+=3){r=b[s]
q=b[s+1]
p=b[s+2]
o=A.J(a,p,c,d)
if(o!==p)t=!0
m.splice(s,3,r,q,o)}return t?m:b},
eg(a,b,c,d){var t,s=b.a,r=A.T(a,s,c,d),q=b.b,p=A.T(a,q,c,d),o=b.c,n=A.eh(a,o,c,d)
if(r===s&&p===q&&n===o)return b
t=new A.aH()
t.a=r
t.b=p
t.c=n
return t},
b(a,b){a[v.arrayRti]=b
return a},
cj(a){var t=a.$S
if(t!=null){if(typeof t=="number")return A.ep(t)
return a.$S()}return null},
eq(a,b){var t
if(A.bO(b))if(a instanceof A.A){t=A.cj(a)
if(t!=null)return t}return A.aK(a)},
aK(a){if(a instanceof A.d)return A.cc(a)
if(Array.isArray(a))return A.ah(a)
return A.bu(J.K(a))},
ah(a){var t=a[v.arrayRti],s=u.b
if(t==null)return s
if(t.constructor!==s.constructor)return s
return t},
cc(a){var t=a.$ti
return t!=null?t:A.bu(a)},
bu(a){var t=a.constructor,s=t.$ccache
if(s!=null)return s
return A.e1(a,t)},
e1(a,b){var t=a instanceof A.A?Object.getPrototypeOf(Object.getPrototypeOf(a)).constructor:b,s=A.dH(v.typeUniverse,t.name)
b.$ccache=s
return s},
ep(a){var t,s=v.types,r=s[a]
if(typeof r=="string"){t=A.bt(v.typeUniverse,r,!1)
s[a]=t
return t}return r},
eo(a){return A.V(A.cc(a))},
ef(a){var t=a instanceof A.A?A.cj(a):null
if(t!=null)return t
if(u.R.b(a))return J.cF(a).a
if(Array.isArray(a))return A.ah(a)
return A.aK(a)},
V(a){var t=a.r
return t==null?a.r=new A.bb(a):t},
e0(a){var t=this
t.b=A.ee(t)
return t.b(a)},
ee(a){var t,s,r,q,p
if(a===u.K)return A.e7
if(A.L(a))return A.eb
t=a.w
if(t===6)return A.dZ
if(t===1)return A.cg
if(t===7)return A.e2
s=A.ed(a)
if(s!=null)return s
if(t===8){r=a.x
if(a.y.every(A.L)){a.f="$i"+r
if(r==="v")return A.e5
if(a===u.m)return A.e4
return A.ea}}else if(t===10){q=A.em(a.x,a.y)
p=q==null?A.cg:q
return p==null?A.c9(p):p}return A.dX},
ed(a){if(a.w===8){if(a===u.S)return A.ce
if(a===u.i||a===u.H)return A.e6
if(a===u.N)return A.e9
if(a===u.y)return A.bv}return null},
e_(a){var t=this,s=A.dW
if(A.L(t))s=A.dS
else if(t===u.K)s=A.c9
else if(A.W(t)){s=A.dY
if(t===u.A)s=A.dN
else if(t===u.w)s=A.dR
else if(t===u.u)s=A.dK
else if(t===u.n)s=A.c8
else if(t===u.I)s=A.dM
else if(t===u.z)s=A.dP}else if(t===u.S)s=A.F
else if(t===u.N)s=A.aI
else if(t===u.y)s=A.dJ
else if(t===u.H)s=A.dQ
else if(t===u.i)s=A.dL
else if(t===u.m)s=A.dO
t.a=s
return t.a(a)},
dX(a){var t=this
if(a==null)return A.W(t)
return A.er(v.typeUniverse,A.eq(a,t),t)},
dZ(a){if(a==null)return!0
return this.x.b(a)},
ea(a){var t,s=this
if(a==null)return A.W(s)
t=s.f
if(a instanceof A.d)return!!a[t]
return!!J.K(a)[t]},
e5(a){var t,s=this
if(a==null)return A.W(s)
if(typeof a!="object")return!1
if(Array.isArray(a))return!0
t=s.f
if(a instanceof A.d)return!!a[t]
return!!J.K(a)[t]},
e4(a){var t=this
if(a==null)return!1
if(typeof a=="object"){if(a instanceof A.d)return!!a[t.f]
return!0}if(typeof a=="function")return!0
return!1},
cf(a){if(typeof a=="object"){if(a instanceof A.d)return u.m.b(a)
return!0}if(typeof a=="function")return!0
return!1},
dW(a){var t=this
if(a==null){if(A.W(t))return a}else if(t.b(a))return a
throw A.i(A.ca(a,t),new Error())},
dY(a){var t=this
if(a==null||t.b(a))return a
throw A.i(A.ca(a,t),new Error())},
ca(a,b){return new A.ad("TypeError: "+A.bY(a,A.n(b,null)))},
bY(a,b){return A.aO(a)+": type '"+A.n(A.ef(a),null)+"' is not a subtype of type '"+b+"'"},
p(a,b){return new A.ad("TypeError: "+A.bY(a,b))},
e2(a){var t=this
return t.x.b(a)||A.bo(v.typeUniverse,t).b(a)},
e7(a){return a!=null},
c9(a){if(a!=null)return a
throw A.i(A.p(a,"Object"),new Error())},
eb(a){return!0},
dS(a){return a},
cg(a){return!1},
bv(a){return!0===a||!1===a},
dJ(a){if(!0===a)return!0
if(!1===a)return!1
throw A.i(A.p(a,"bool"),new Error())},
dK(a){if(!0===a)return!0
if(!1===a)return!1
if(a==null)return a
throw A.i(A.p(a,"bool?"),new Error())},
dL(a){if(typeof a=="number")return a
throw A.i(A.p(a,"double"),new Error())},
dM(a){if(typeof a=="number")return a
if(a==null)return a
throw A.i(A.p(a,"double?"),new Error())},
ce(a){return typeof a=="number"&&Math.floor(a)===a},
F(a){if(typeof a=="number"&&Math.floor(a)===a)return a
throw A.i(A.p(a,"int"),new Error())},
dN(a){if(typeof a=="number"&&Math.floor(a)===a)return a
if(a==null)return a
throw A.i(A.p(a,"int?"),new Error())},
e6(a){return typeof a=="number"},
dQ(a){if(typeof a=="number")return a
throw A.i(A.p(a,"num"),new Error())},
c8(a){if(typeof a=="number")return a
if(a==null)return a
throw A.i(A.p(a,"num?"),new Error())},
e9(a){return typeof a=="string"},
aI(a){if(typeof a=="string")return a
throw A.i(A.p(a,"String"),new Error())},
dR(a){if(typeof a=="string")return a
if(a==null)return a
throw A.i(A.p(a,"String?"),new Error())},
dO(a){if(A.cf(a))return a
throw A.i(A.p(a,"JSObject"),new Error())},
dP(a){if(a==null)return a
if(A.cf(a))return a
throw A.i(A.p(a,"JSObject?"),new Error())},
ci(a,b){var t,s,r
for(t="",s="",r=0;r<a.length;++r,s=", ")t+=s+A.n(a[r],b)
return t},
ec(a,b){var t,s,r,q,p,o,n=a.x,m=a.y
if(""===n)return"("+A.ci(m,b)+")"
t=m.length
s=n.split(",")
r=s.length-t
for(q="(",p="",o=0;o<t;++o,p=", "){q+=p
if(r===0)q+="{"
q+=A.n(m[o],b)
if(r>=0)q+=" "+s[r];++r}return q+"})"},
cb(a2,a3,a4){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0=", ",a1=null
if(a4!=null){t=a4.length
if(a3==null)a3=A.b([],u.s)
else a1=a3.length
s=a3.length
for(r=t;r>0;--r)B.a.i(a3,"T"+(s+r))
for(q=u.X,p="<",o="",r=0;r<t;++r,o=a0){n=a3.length
m=n-1-r
if(!(m>=0))return A.a(a3,m)
p=p+o+a3[m]
l=a4[r]
k=l.w
if(!(k===2||k===3||k===4||k===5||l===q))p+=" extends "+A.n(l,a3)}p+=">"}else p=""
q=a2.x
j=a2.y
i=j.a
h=i.length
g=j.b
f=g.length
e=j.c
d=e.length
c=A.n(q,a3)
for(b="",a="",r=0;r<h;++r,a=a0)b+=a+A.n(i[r],a3)
if(f>0){b+=a+"["
for(a="",r=0;r<f;++r,a=a0)b+=a+A.n(g[r],a3)
b+="]"}if(d>0){b+=a+"{"
for(a="",r=0;r<d;r+=3,a=a0){b+=a
if(e[r+1])b+="required "
b+=A.n(e[r+2],a3)+" "+e[r]}b+="}"}if(a1!=null){a3.toString
a3.length=a1}return p+"("+b+") => "+c},
n(a,b){var t,s,r,q,p,o,n,m=a.w
if(m===5)return"erased"
if(m===2)return"dynamic"
if(m===3)return"void"
if(m===1)return"Never"
if(m===4)return"any"
if(m===6){t=a.x
s=A.n(t,b)
r=t.w
return(r===11||r===12?"("+s+")":s)+"?"}if(m===7)return"FutureOr<"+A.n(a.x,b)+">"
if(m===8){q=A.ei(a.x)
p=a.y
return p.length>0?q+("<"+A.ci(p,b)+">"):q}if(m===10)return A.ec(a,b)
if(m===11)return A.cb(a,b,null)
if(m===12)return A.cb(a.x,b,a.y)
if(m===13){o=a.x
n=b.length
o=n-1-o
if(!(o>=0&&o<n))return A.a(b,o)
return b[o]}return"?"},
ei(a){var t=A.cp(a)
if(t!=null)return t
return"minified:"+a},
dI(a,b){var t=a.tR[b]
while(typeof t=="string")t=a.tR[t]
return t},
dH(a,b){var t,s,r,q,p,o=a.eT,n=o[b]
if(n==null)return A.bt(a,b,!1)
else if(typeof n=="number"){t=n
s=A.ag(a,5,"#")
r=A.bd(t)
for(q=0;q<t;++q)r[q]=s
p=A.af(a,b,r)
o[b]=p
return p}else return n},
dF(a,b){return A.c6(a.tR,b)},
eO(a,b){return A.c6(a.eT,b)},
bt(a,b,c){var t,s=a.eC,r=s.get(b)
if(r!=null)return r
t=A.c5(a,null,b,!1)
s.set(b,t)
return t},
bc(a,b,c){var t,s,r=b.z
if(r==null)r=b.z=new Map()
t=r.get(c)
if(t!=null)return t
s=A.c5(a,b,c,!0)
r.set(c,s)
return s},
dG(a,b,c){var t,s,r,q=b.Q
if(q==null)q=b.Q=new Map()
t=c.as
s=q.get(t)
if(s!=null)return s
r=A.br(a,b,c.w===9?c.y:[c])
q.set(t,r)
return r},
c5(a,b,c,d){return A.dy(A.ds(a,b,c,d))},
E(a,b){b.a=A.e_
b.b=A.e0
return b},
ag(a,b,c){var t,s,r=a.eC.get(c)
if(r!=null)return r
t=new A.r(null,null)
t.w=b
t.as=c
s=A.E(a,t)
a.eC.set(c,s)
return s},
c3(a,b,c){var t,s=b.as+"?",r=a.eC.get(s)
if(r!=null)return r
t=A.dD(a,b,s,c)
a.eC.set(s,t)
return t},
dD(a,b,c,d){var t,s,r
if(d){t=b.w
s=!0
if(!A.L(b))if(!(b===u.P||b===u.T))if(t!==6)s=t===7&&A.W(b.x)
if(s)return b
else if(t===1)return u.P}r=new A.r(null,null)
r.w=6
r.x=b
r.as=c
return A.E(a,r)},
c2(a,b,c){var t,s=b.as+"/",r=a.eC.get(s)
if(r!=null)return r
t=A.dB(a,b,s,c)
a.eC.set(s,t)
return t},
dB(a,b,c,d){var t,s
if(d){t=b.w
if(A.L(b)||b===u.K)return b
else if(t===1)return A.af(a,"bF",[b])
else if(b===u.P||b===u.T)return u.O}s=new A.r(null,null)
s.w=7
s.x=b
s.as=c
return A.E(a,s)},
dE(a,b){var t,s,r=""+b+"^",q=a.eC.get(r)
if(q!=null)return q
t=new A.r(null,null)
t.w=13
t.x=b
t.as=r
s=A.E(a,t)
a.eC.set(r,s)
return s},
ae(a){var t,s,r,q=a.length
for(t="",s="",r=0;r<q;++r,s=",")t+=s+a[r].as
return t},
dA(a){var t,s,r,q,p,o=a.length
for(t="",s="",r=0;r<o;r+=3,s=","){q=a[r]
p=a[r+1]?"!":":"
t+=s+q+p+a[r+2].as}return t},
af(a,b,c){var t,s,r,q=b
if(c.length>0)q+="<"+A.ae(c)+">"
t=a.eC.get(q)
if(t!=null)return t
s=new A.r(null,null)
s.w=8
s.x=b
s.y=c
if(c.length>0)s.c=c[0]
s.as=q
r=A.E(a,s)
a.eC.set(q,r)
return r},
br(a,b,c){var t,s,r,q,p,o
if(b.w===9){t=b.x
s=b.y.concat(c)}else{s=c
t=b}r=t.as+(";<"+A.ae(s)+">")
q=a.eC.get(r)
if(q!=null)return q
p=new A.r(null,null)
p.w=9
p.x=t
p.y=s
p.as=r
o=A.E(a,p)
a.eC.set(r,o)
return o},
c4(a,b,c){var t,s,r="+"+(b+"("+A.ae(c)+")"),q=a.eC.get(r)
if(q!=null)return q
t=new A.r(null,null)
t.w=10
t.x=b
t.y=c
t.as=r
s=A.E(a,t)
a.eC.set(r,s)
return s},
c1(a,b,c){var t,s,r,q,p,o=b.as,n=c.a,m=n.length,l=c.b,k=l.length,j=c.c,i=j.length,h="("+A.ae(n)
if(k>0){t=m>0?",":""
h+=t+"["+A.ae(l)+"]"}if(i>0){t=m>0?",":""
h+=t+"{"+A.dA(j)+"}"}s=o+(h+")")
r=a.eC.get(s)
if(r!=null)return r
q=new A.r(null,null)
q.w=11
q.x=b
q.y=c
q.as=s
p=A.E(a,q)
a.eC.set(s,p)
return p},
bs(a,b,c,d){var t,s=b.as+("<"+A.ae(c)+">"),r=a.eC.get(s)
if(r!=null)return r
t=A.dC(a,b,c,s,d)
a.eC.set(s,t)
return t},
dC(a,b,c,d,e){var t,s,r,q,p,o,n,m
if(e){t=c.length
s=A.bd(t)
for(r=0,q=0;q<t;++q){p=c[q]
if(p.w===1){s[q]=p;++r}}if(r>0){o=A.J(a,b,s,0)
n=A.T(a,c,s,0)
return A.bs(a,o,n,c!==n)}}m=new A.r(null,null)
m.w=12
m.x=b
m.y=c
m.as=d
return A.E(a,m)},
ds(a,b,c,d){return{u:a,e:b,r:c,s:[],p:0,n:d}},
dy(a){var t,s,r,q,p,o,n,m=a.r,l=a.s
for(t=m.length,s=0;s<t;){r=m.charCodeAt(s)
if(r>=48&&r<=57)s=A.du(s+1,r,m,l)
else if((((r|32)>>>0)-97&65535)<26||r===95||r===36||r===124)s=A.c_(a,s,m,l,!1)
else if(r===46)s=A.c_(a,s,m,l,!0)
else{++s
switch(r){case 44:break
case 58:l.push(!1)
break
case 33:l.push(!0)
break
case 59:l.push(A.I(a.u,a.e,l.pop()))
break
case 94:l.push(A.dE(a.u,l.pop()))
break
case 35:l.push(A.ag(a.u,5,"#"))
break
case 64:l.push(A.ag(a.u,2,"@"))
break
case 126:l.push(A.ag(a.u,3,"~"))
break
case 60:l.push(a.p)
a.p=l.length
break
case 62:A.dw(a,l)
break
case 38:A.dv(a,l)
break
case 63:q=a.u
l.push(A.c3(q,A.I(q,a.e,l.pop()),a.n))
break
case 47:q=a.u
l.push(A.c2(q,A.I(q,a.e,l.pop()),a.n))
break
case 40:l.push(-3)
l.push(a.p)
a.p=l.length
break
case 41:A.dt(a,l)
break
case 91:l.push(a.p)
a.p=l.length
break
case 93:p=l.splice(a.p)
A.c0(a.u,a.e,p)
a.p=l.pop()
l.push(p)
l.push(-1)
break
case 123:l.push(a.p)
a.p=l.length
break
case 125:p=l.splice(a.p)
A.dz(a.u,a.e,p)
a.p=l.pop()
l.push(p)
l.push(-2)
break
case 43:o=m.indexOf("(",s)
l.push(m.substring(s,o))
l.push(-4)
l.push(a.p)
a.p=l.length
s=o+1
break
default:throw"Bad character "+r}}}n=l.pop()
return A.I(a.u,a.e,n)},
du(a,b,c,d){var t,s,r=b-48
for(t=c.length;a<t;++a){s=c.charCodeAt(a)
if(!(s>=48&&s<=57))break
r=r*10+(s-48)}d.push(r)
return a},
c_(a,b,c,d,e){var t,s,r,q,p,o,n=b+1
for(t=c.length;n<t;++n){s=c.charCodeAt(n)
if(s===46){if(e)break
e=!0}else{if(!((((s|32)>>>0)-97&65535)<26||s===95||s===36||s===124))r=s>=48&&s<=57
else r=!0
if(!r)break}}q=c.substring(b,n)
if(e){t=a.u
p=a.e
if(p.w===9)p=p.x
o=A.dI(t,p.x)[q]
if(o==null)A.ai('No "'+q+'" in "'+A.d1(p)+'"')
d.push(A.bc(t,p,o))}else d.push(q)
return n},
dw(a,b){var t,s=a.u,r=A.bZ(a,b),q=b.pop()
if(typeof q=="string")b.push(A.af(s,q,r))
else{t=A.I(s,a.e,q)
switch(t.w){case 11:b.push(A.bs(s,t,r,a.n))
break
default:b.push(A.br(s,t,r))
break}}},
dt(a,b){var t,s,r,q=a.u,p=b.pop(),o=null,n=null
if(typeof p=="number")switch(p){case-1:o=b.pop()
break
case-2:n=b.pop()
break
default:b.push(p)
break}else b.push(p)
t=A.bZ(a,b)
p=b.pop()
switch(p){case-3:p=b.pop()
if(o==null)o=q.sEA
if(n==null)n=q.sEA
s=A.I(q,a.e,p)
r=new A.aH()
r.a=t
r.b=o
r.c=n
b.push(A.c1(q,s,r))
return
case-4:b.push(A.c4(q,b.pop(),t))
return
default:throw A.c(A.an("Unexpected state under `()`: "+A.l(p)))}},
dv(a,b){var t=b.pop()
if(0===t){b.push(A.ag(a.u,1,"0&"))
return}if(1===t){b.push(A.ag(a.u,4,"1&"))
return}throw A.c(A.an("Unexpected extended operation "+A.l(t)))},
bZ(a,b){var t=b.splice(a.p)
A.c0(a.u,a.e,t)
a.p=b.pop()
return t},
I(a,b,c){if(typeof c=="string")return A.af(a,c,a.sEA)
else if(typeof c=="number"){b.toString
return A.dx(a,b,c)}else return c},
c0(a,b,c){var t,s=c.length
for(t=0;t<s;++t)c[t]=A.I(a,b,c[t])},
dz(a,b,c){var t,s=c.length
for(t=2;t<s;t+=3)c[t]=A.I(a,b,c[t])},
dx(a,b,c){var t,s,r=b.w
if(r===9){if(c===0)return b.x
t=b.y
s=t.length
if(c<=s)return t[c-1]
c-=s
b=b.x
r=b.w}else if(c===0)return b
if(r!==8)throw A.c(A.an("Indexed base must be an interface type"))
t=b.y
if(c<=t.length)return t[c-1]
throw A.c(A.an("Bad index "+c+" for "+b.j(0)))},
er(a,b,c){var t,s=b.d
if(s==null)s=b.d=new Map()
t=s.get(c)
if(t==null){t=A.f(a,b,null,c,null)
s.set(c,t)}return t},
f(a,b,c,d,e){var t,s,r,q,p,o,n,m,l,k,j
if(b===d)return!0
if(A.L(d))return!0
t=b.w
if(t===4)return!0
if(A.L(b))return!1
if(b.w===1)return!0
s=t===13
if(s)if(A.f(a,c[b.x],c,d,e))return!0
r=d.w
q=u.P
if(b===q||b===u.T){if(r===7)return A.f(a,b,c,d.x,e)
return d===q||d===u.T||r===6}if(d===u.K){if(t===7)return A.f(a,b.x,c,d,e)
return t!==6}if(t===7){if(!A.f(a,b.x,c,d,e))return!1
return A.f(a,A.bo(a,b),c,d,e)}if(t===6)return A.f(a,q,c,d,e)&&A.f(a,b.x,c,d,e)
if(r===7){if(A.f(a,b,c,d.x,e))return!0
return A.f(a,b,c,A.bo(a,d),e)}if(r===6)return A.f(a,b,c,q,e)||A.f(a,b,c,d.x,e)
if(s)return!1
q=t!==11
if((!q||t===12)&&d===u.Z)return!0
p=t===10
if(p&&d===u.J)return!0
if(r===12){if(b===u.g)return!0
if(t!==12)return!1
o=b.y
n=d.y
m=o.length
if(m!==n.length)return!1
c=c==null?o:o.concat(c)
e=e==null?n:n.concat(e)
for(l=0;l<m;++l){k=o[l]
j=n[l]
if(!A.f(a,k,c,j,e)||!A.f(a,j,e,k,c))return!1}return A.cd(a,b.x,c,d.x,e)}if(r===11){if(b===u.g)return!0
if(q)return!1
return A.cd(a,b,c,d,e)}if(t===8){if(r!==8)return!1
return A.e3(a,b,c,d,e)}if(p&&r===10)return A.e8(a,b,c,d,e)
return!1},
cd(a2,a3,a4,a5,a6){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0,a1
if(!A.f(a2,a3.x,a4,a5.x,a6))return!1
t=a3.y
s=a5.y
r=t.a
q=s.a
p=r.length
o=q.length
if(p>o)return!1
n=o-p
m=t.b
l=s.b
k=m.length
j=l.length
if(p+k<o+j)return!1
for(i=0;i<p;++i){h=r[i]
if(!A.f(a2,q[i],a6,h,a4))return!1}for(i=0;i<n;++i){h=m[i]
if(!A.f(a2,q[p+i],a6,h,a4))return!1}for(i=0;i<j;++i){h=m[n+i]
if(!A.f(a2,l[i],a6,h,a4))return!1}g=t.c
f=s.c
e=g.length
d=f.length
for(c=0,b=0;b<d;b+=3){a=f[b]
for(;;){if(c>=e)return!1
a0=g[c]
c+=3
if(a<a0)return!1
a1=g[c-2]
if(a0<a){if(a1)return!1
continue}h=f[b+1]
if(a1&&!h)return!1
h=g[c-1]
if(!A.f(a2,f[b+2],a6,h,a4))return!1
break}}while(c<e){if(g[c+1])return!1
c+=3}return!0},
e3(a,b,c,d,e){var t,s,r,q,p,o=b.x,n=d.x
while(o!==n){t=a.tR[o]
if(t==null)return!1
if(typeof t=="string"){o=t
continue}s=t[n]
if(s==null)return!1
r=s.length
q=r>0?new Array(r):v.typeUniverse.sEA
for(p=0;p<r;++p)q[p]=A.bc(a,b,s[p])
return A.c7(a,q,null,c,d.y,e)}return A.c7(a,b.y,null,c,d.y,e)},
c7(a,b,c,d,e,f){var t,s=b.length
for(t=0;t<s;++t)if(!A.f(a,b[t],d,e[t],f))return!1
return!0},
e8(a,b,c,d,e){var t,s=b.y,r=d.y,q=s.length
if(q!==r.length)return!1
if(b.x!==d.x)return!1
for(t=0;t<q;++t)if(!A.f(a,s[t],c,r[t],e))return!1
return!0},
W(a){var t=a.w,s=!0
if(!(a===u.P||a===u.T))if(!A.L(a))if(t!==6)s=t===7&&A.W(a.x)
return s},
L(a){var t=a.w
return t===2||t===3||t===4||t===5||a===u.X},
c6(a,b){var t,s,r=Object.keys(b),q=r.length
for(t=0;t<q;++t){s=r[t]
a[s]=b[s]}},
bd(a){return a>0?new Array(a):v.typeUniverse.sEA},
r:function r(a,b){var _=this
_.a=a
_.b=b
_.r=_.f=_.d=_.c=null
_.w=0
_.as=_.Q=_.z=_.y=_.x=null},
aH:function aH(){this.c=this.b=this.a=null},
bb:function bb(a){this.a=a},
aG:function aG(){},
ad:function ad(a){this.a=a},
cY(a,b){return new A.a3(a.q("@<0>").a5(b).q("a3<1,2>"))},
bI(a){var t,s
if(A.cn(a))return"{...}"
t=new A.aD("")
try{s={}
B.a.i($.y,a)
t.a+="{"
s.a=!0
a.ab(0,new A.aW(s,t))
t.a+="}"}finally{if(0>=$.y.length)return A.a($.y,-1)
$.y.pop()}s=t.a
return s.charCodeAt(0)==0?s:s},
a4:function a4(){},
aW:function aW(a,b){this.a=a
this.b=b},
j(a,b,c){var t,s,r
if(a>4294967295)A.ai(A.az(a,0,4294967295,"length",null))
t=A.b(new Array(a),c.q("h<0>"))
t.$flags=1
s=t
if(a!==0&&b!=null)for(t=s.length,r=0;r<t;++r)s[r]=b
return s},
aU(a,b){var t,s,r=A.b([],b.q("h<0>"))
for(t=a.length,s=0;s<a.length;a.length===t||(0,A.co)(a),++s)B.a.i(r,b.a(a[s]))
return r},
dn(a){return A.bN(a)},
dm(a,b,c){var t,s=A.ah(b),r=new J.al(b,b.length,s.q("al<1>"))
if(!r.L())return a
if(c.length===0){s=s.c
do{t=r.d
a+=A.l(t==null?s.a(t):t)}while(r.L())}else{t=r.d
a+=A.l(t==null?s.c.a(t):t)
for(s=s.c;r.L();){t=r.d
a=a+c+A.l(t==null?s.a(t):t)}}return a},
aO(a){if(typeof a=="number"||A.bv(a)||a==null)return J.Y(a)
if(typeof a=="string")return JSON.stringify(a)
return A.d_(a)},
an(a){return new A.am(a)},
bh(a){return new A.z(!1,null,null,a)},
az(a,b,c,d,e){return new A.a7(b,c,!0,a,d,"Invalid value")},
d0(a,b,c){if(0>a||a>c)throw A.c(A.az(a,0,c,"start",null))
if(b!=null){if(a>b||b>c)throw A.c(A.az(b,a,c,"end",null))
return b}return c},
bX(a){return new A.ac(a)},
bi(a){return new A.ap(a)},
bj(a){return new A.t(a)},
cT(a,b,c){var t,s
if(A.cn(a))return b+"..."+c
t=new A.aD(b)
B.a.i($.y,a)
try{s=t
s.a=A.dm(s.a,a,", ")}finally{if(0>=$.y.length)return A.a($.y,-1)
$.y.pop()}t.a+=c
s=t.a
return s.charCodeAt(0)==0?s:s},
ba:function ba(){},
e:function e(){},
am:function am(a){this.a=a},
ab:function ab(){},
z:function z(a,b,c,d){var _=this
_.a=a
_.b=b
_.c=c
_.d=d},
a7:function a7(a,b,c,d,e,f){var _=this
_.e=a
_.f=b
_.a=c
_.b=d
_.c=e
_.d=f},
ar:function ar(a,b,c,d,e){var _=this
_.f=a
_.a=b
_.b=c
_.c=d
_.d=e},
ac:function ac(a){this.a=a},
aB:function aB(a){this.a=a},
ap:function ap(a){this.a=a},
aa:function aa(){},
t:function t(a){this.a=a},
a5:function a5(){},
d:function d(){},
aD:function aD(a){this.a=a},
bU(a){if(!(a>=0&&a<5))return A.a(B.f,a)
switch(B.f[a].a){case 0:return A.b([36,42],u.t)
case 1:return A.b([32,35],u.t)
case 2:return A.b([28,31],u.t)
case 3:return A.b([24,27],u.t)
case 4:return A.b([22,24],u.t)}},
dq(a,b){var t,s,r,q,p,o,n,m,l,k
if(!A.aq(a))return 0
t=u.S
s=A.aU(a,t)
r=A.j(9,0,t)
q=A.j(9,0,t)
p=A.j(9,0,t)
for(o=0;o<81;++o){if(!(o<s.length))return A.a(s,o)
n=s[o]
if(n===0)continue
m=B.b.A(1,n)
t=B.b.l(o,9)
if(!(t<9))return A.a(r,t)
B.a.h(r,t,(r[t]|m)>>>0)
l=B.b.m(o,9)
B.a.h(q,l,(q[l]|m)>>>0)
l=B.b.l(t,3)*3+B.b.l(l,3)
if(!(l<9))return A.a(p,l)
B.a.h(p,l,(p[l]|m)>>>0)}k=A.b([0],u.t)
A.bS(s,r,q,p,b,k)
return k[0]},
bS(a,b,c,d,e,f){var t,s,r,q,p,o,n=A.dp(a,b,c,d),m=n[0],l=n[1]
if(m<0){B.a.h(f,0,f[0]+1)
return}if(l===0)return
t=B.b.l(m,9)
s=B.b.m(m,9)
r=A.cR(m)
q=1
for(;;){if(!(q<=9&&f[0]<e))break
A:{p=B.b.k(1,q)
if((l&p)>>>0===0)break A
B.a.h(a,m,q)
if(!(t>=0&&t<9))return A.a(b,t)
B.a.h(b,t,(b[t]|p)>>>0)
B.a.h(c,s,(c[s]|p)>>>0)
if(!(r>=0&&r<9))return A.a(d,r)
B.a.h(d,r,(d[r]|p)>>>0)
A.bS(a,b,c,d,e,f)
B.a.h(a,m,0)
o=~p
B.a.h(b,t,(b[t]&o)>>>0)
B.a.h(c,s,(c[s]&o)>>>0)
B.a.h(d,r,(d[r]&o)>>>0)}++q}},
dp(a,b,c,d){var t,s,r,q,p,o,n,m,l,k,j
for(t=a.length,s=-1,r=10,q=0,p=0;p<81;++p){if(!(p<t))return A.a(a,p)
if(a[p]!==0)continue
o=B.b.l(p,9)
if(!(o<9))return A.a(b,o)
n=b[o]
m=B.b.m(p,9)
l=c[m]
m=B.b.l(o,3)*3+B.b.l(m,3)
if(!(m<9))return A.a(d,m)
k=~(n|l|d[m])&1022
j=A.C(k)
if(j<r){if(j<=1){q=k
s=p
break}q=k
r=j
s=p}}return A.b([s,q],u.t)},
bR(a,b,c){var t,s,r,q,p
if(b===81)return!0
t=A.cS(a,b)
s=A.b([],u.t)
for(r=1;r<=9;++r)if((t&B.b.k(1,r))!==0)B.a.i(s,r)
A.bT(s,c)
for(q=b+1,p=0;p<s.length;++p){B.a.h(a,b,s[p])
if(A.bR(a,q,c))return!0}B.a.h(a,b,0)
return!1},
bT(a,b){var t,s,r,q
for(t=a.length-1;t>0;--t){s=B.e.M(b.T()*4656612875245797e-25*(t+1))
r=a.length
if(!(t<r))return A.a(a,t)
q=a[t]
if(!(s>=0&&s<r))return A.a(a,s)
a[t]=a[s]
a[s]=q}},
el(a,b){var t,s,r
for(t=0;t<4;++t){s=b+t*7919
r=$.cE().ah(a,(s&2147483647)-((s&2147483648)>>>0),500)
if(r!=null)return r}return null},
b7:function b7(){},
cZ(a){var t,s,r,q,p,o,n,m=a.split(","),l=m.length
if(l<3||l>4)throw A.c(B.r)
if(0>=l)return A.a(m,0)
if(B.c.B(m[0]).toLowerCase()!=="master")throw A.c(B.p)
if(1>=l)return A.a(m,1)
t=B.c.B(m[1])
if(2>=l)return A.a(m,2)
s=B.c.B(m[2])
if(t.length!==81||s.length!==81)throw A.c(B.o)
r=A.aP(t)
q=A.aP(s)
if(A.bk(q)!==81||!A.aq(q))throw A.c(B.u)
if(!A.aq(r))throw A.c(B.n)
for(p=0;p<81;++p){l=r[p]
if(l!==0&&l!==q[p])throw A.c(B.t)}o=A.bk(r)
n=A.bU(4)
if(o<n[0]||o>n[1])throw A.c(A.bj(""+o+" clues is outside the Master window"))
return new A.H(A.Z(r),A.Z(q),4,null,o)},
aX:function aX(a){var _=this
_.a=a
_.f=_.e=_.d=_.c=_.b=$
_.y=0},
B:function B(a,b){this.a=a
this.b=b},
o:function o(a,b){this.a=a
this.b=b},
H:function H(a,b,c,d,e){var _=this
_.a=a
_.b=b
_.c=c
_.d=d
_.e=e},
bJ(a){var t=new A.aY(A.j(56,0,u.S))
t.a3(a)
return t},
aY:function aY(a){this.a=a
this.b=0
this.c=21},
cI(a){var t,s,r,q,p,o,n,m,l,k=a.length
if(k!==81)return null
for(t=0;t<81;++t){if(!(t<k))return A.a(a,t)
s=a[t]
if(s<0||s>9)return null}if(!A.aq(a))return null
k=u.S
r=A.aU(a,k)
q=A.j(81,0,k)
for(t=0;t<81;++t){k=a.length
if(!(t<k))return A.a(a,t)
if(a[t]!==0)continue
p=$.ak()[t]
for(o=p.length,n=0,m=0;m<o;++m){l=p[m]
if(!(l<k))return A.a(a,l)
n|=B.b.A(1,a[l])}B.a.h(q,t,~n&1022)}return new A.aN(r,q)},
bP(a){if(!(a<9))return A.a(B.d,a)
switch(B.d[a].a){case 0:return 0
case 2:return 1
case 1:return 2
case 3:return 3
case 6:return 4
case 4:return 5
case 7:return 6
case 5:return 7
case 8:return 8}},
d4(a){if(a==null)return 0
if(a>>>0!==a||a>=9)return A.a(B.d,a)
switch(B.d[a].a){case 0:case 2:return 0
case 1:return 1
case 3:case 6:return 2
case 4:case 7:return 3
default:return 4}},
dd(a){var t,s,r,q,p,o,n,m,l,k,j,i
for(t=a.a,s=a.b,r=0;r<27;++r){q=$.k()[r]
for(p=t.length,o=-1,n=0,m=0,l=0;l<9;++l){k=q[l]
if(!(k<p))return A.a(t,k)
j=t[k]
if(j===0){++n
o=k}else m|=B.b.A(1,j)}if(n!==1)continue
i=A.bG(~m&1022)
if(i!==0){if(!(o>=0&&o<81))return A.a(s,o)
p=(s[o]&B.b.k(1,i))===0}else p=!0
if(p)continue
t=A.b([],u.t)
for(l=0;l<9;++l){k=q[l]
if(k!==o)B.a.i(t,k)}return new A.a9(0,o,i,t)}return null},
df(a){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c=$.cs()
for(t=a.b,s=a.a,r=0;r<c.length;++r){q=c[r]
p=$.k()
if(!(q<27))return A.a(p,q)
o=p[q]
for(p=s.length,n=1;n<=9;++n){m=B.b.k(1,n)
k=-1
j=0
i=0
for(;;){if(!(i<9)){l=!1
break}h=o[i]
if(!(h<p))return A.a(s,h)
if(s[h]===n){l=!0
break}if(!(h<81))return A.a(t,h)
if((t[h]&m)!==0){++j
k=h}++i}if(!l)g=j!==1
else g=!0
if(g)continue
t=A.b([],u.t)
for(i=0;i<9;++i){h=o[i]
if(h!==k){if(!(h<s.length))return A.a(s,h)
p=s[h]!==0}else p=!0
if(p)continue
p=$.ak()
if(!(h<81))return A.a(p,h)
f=p[h]
for(e=0;e<f.length;++e){d=f[e]
if(!(d<s.length))return A.a(s,d)
if(s[d]===n&&!B.a.X(t,d))B.a.i(t,d)}}return new A.a9(2,k,n,t)}}return null},
dh(a){var t,s,r,q,p,o,n
for(t=a.a,s=t.length,r=a.b,q=0;q<81;++q){if(!(q<s))return A.a(t,q)
if(t[q]===0){p=A.C(r[q])
p=p!==1}else p=!0
if(p)continue
s=A.bG(r[q])
r=A.b([],u.t)
o=$.ak()[q]
for(n=0;n<o.length;++n){p=o[n]
if(!(p<t.length))return A.a(t,p)
if(t[p]!==0)B.a.i(r,p)}return new A.a9(1,q,s,r)}return null},
d3(a,b){var t,s,r,q,p,o,n,m=a.z
B.a.W(m)
for(t=a.r,s=b.b,r=a.c,q=u.t,p=~r,o=0;o<t.length;++o){n=t[o]
if(!(n<81))return A.a(s,n)
B.a.i(m,A.b([n,s[n]&r],q))
B.a.h(s,n,s[n]&p)}},
d7(a,a0){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b
for(t=a.a,s=a.b,r=u.t,q=u.p,p=0;p<27;++p){o=$.k()[p]
for(n=0;n<9;++n){m=o[n]
if(!(m<t.length))return A.a(t,m)
if(t[m]===0){if(!(m<81))return A.a(s,m)
l=A.C(s[m])!==2}else l=!0
if(l)continue
for(k=n+1;k<9;++k){j=o[k]
if(!(j<t.length))return A.a(t,j)
if(t[j]===0){if(!(j<81))return A.a(s,j)
l=s[j]
if(!(m<81))return A.a(s,m)
l=l!==s[m]}else l=!0
if(l)continue
if(!(m<81))return A.a(s,m)
l=s[m]
i=A.b([],r)
h=A.b([],r)
g=A.b([],r)
f=A.b([],r)
e=A.b([],q)
d=new A.q(3,l,i,h,g,f,e)
d.st(A.b([p],r))
B.a.i(i,m)
B.a.i(i,j)
for(c=0;c<9;++c){b=o[c]
l=!1
if(b!==m)if(b!==j){if(!(b<t.length))return A.a(t,b)
if(t[b]===0){if(!(b<81))return A.a(s,b)
l=(s[b]&s[m])!==0}}if(l)B.a.i(h,b)}if(h.length!==0)if(a0.$1(d))return}}}},
dg(a){var t={}
t.a=null
A.d7(a,new A.b2(t))
return t.a},
d9(a,b){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c
for(t=a.b,s=u.t,r=u.p,q=18;q<27;++q){p=$.k()[q]
for(o=1;o<=9;++o){n=B.b.k(1,o)
m=A.b([],s)
for(l=0;l<9;++l){k=p[l]
if(!(k<81))return A.a(t,k)
if((t[k]&n)!==0)B.a.i(m,k)}if(m.length<2)continue
j=A.d2(m)
if(j<0)continue
i=A.b([],s)
h=A.b([],s)
g=A.b([],s)
f=A.b([],s)
e=A.b([],r)
d=new A.q(4,n,i,h,g,f,e)
d.st(A.b([q],s))
d.sD(A.b([j],s))
B.a.V(i,m)
i=$.k()
if(!(j<27))return A.a(i,j)
c=i[j]
for(l=0;l<9;++l){k=c[l]
if(!A.bp(p,k)){if(!(k<81))return A.a(t,k)
i=(t[k]&n)!==0}else i=!1
if(i)B.a.i(h,k)}if(h.length!==0)if(b.$1(d))return}}},
dj(a){var t={}
t.a=null
A.d9(a,new A.b4(t))
return t.a},
d5(a2,a3){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0,a1
for(t=a2.b,s=u.t,r=u.p,q=0;q<2;++q){p=q===0
o=p?0:9
n=p?9:18
for(m=o;m<n;++m){l=$.k()[m]
for(k=1;k<=9;++k){j=B.b.k(1,k)
i=A.b([],s)
for(h=0;h<9;++h){g=l[h]
if(!(g<81))return A.a(t,g)
if((t[g]&j)!==0)B.a.i(i,g)}if(i.length<2)continue
p=i[0]
f=18+(B.b.l(B.b.l(p,9),3)*3+B.b.l(B.b.m(p,9),3))
p=$.k()
if(!(f<27))return A.a(p,f)
e=p[f]
h=0
for(;;){if(!(h<i.length)){d=!0
break}if(!A.bp(e,i[h])){d=!1
break}++h}if(!d)continue
p=A.b([],s)
c=A.b([],s)
b=A.b([],s)
a=A.b([],s)
a0=A.b([],r)
a1=new A.q(4,j,p,c,b,a,a0)
a1.st(A.b([m],s))
a1.sD(A.b([f],s))
B.a.V(p,i)
for(h=0;h<9;++h){g=e[h]
if(!A.bp(i,g)){if(!(g<81))return A.a(t,g)
p=(t[g]&j)!==0}else p=!1
if(p)B.a.i(c,g)}if(c.length!==0)if(a3.$1(a1))return}}}},
dc(a){var t={}
t.a=null
A.d5(a,new A.b0(t))
return t.a},
d6(a,a0){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b=A.j(10,0,u.S)
for(t=a.b,s=u.t,r=u.p,q=0;q<27;++q){p=$.k()[q]
for(o=0;o<10;++o)B.a.h(b,o,0)
for(n=0;n<9;++n){m=p[n]
if(!(m<81))return A.a(t,m)
l=t[m]
for(o=1;o<=9;++o)if((l&B.b.k(1,o))!==0)B.a.h(b,o,(b[o]|B.b.k(1,n))>>>0)}for(k=1;k<=9;++k){if(A.C(b[k])!==2)continue
for(j=k+1;j<=9;++j){if(b[j]!==b[k])continue
m=~(B.b.k(1,k)|B.b.k(1,j))
i=A.b([],s)
h=A.b([],s)
g=A.b([],s)
f=A.b([],s)
e=A.b([],r)
d=new A.q(6,m&1022,i,h,g,f,e)
d.st(A.b([q],s))
for(n=0;n<9;++n){if((b[k]&B.b.k(1,n))>>>0===0)continue
c=p[n]
B.a.i(i,c)
if(!(c<81))return A.a(t,c)
if((t[c]&m)!==0)B.a.i(h,c)}if(h.length!==0)if(a0.$1(d))return}}}},
de(a){var t={}
t.a=null
A.d6(a,new A.b1(t))
return t.a},
d8(a2,a3){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0=u.t,a1=A.b([],a0)
for(t=a2.a,s=a2.b,r=u.p,q=0;q<27;++q){p=$.k()[q]
B.a.W(a1)
for(o=0;o<9;++o){n=p[o]
if(!(n<81))return A.a(s,n)
m=A.C(s[n])
if(!(n<t.length))return A.a(t,n)
if(t[n]===0&&m>=2&&m<=3)B.a.i(a1,n)}for(l=0;k=a1.length,l<k;l=j)for(j=l+1,i=j;i<k;i=h)for(h=i+1,g=h;k=a1.length,g<k;++g){if(!(l<k))return A.a(a1,l)
f=a1[l]
if(!(f<81))return A.a(s,f)
f=s[f]
if(!(i<k))return A.a(a1,i)
k=a1[i]
if(!(k<81))return A.a(s,k)
k=s[k]
e=a1[g]
if(!(e<81))return A.a(s,e)
d=f|k|s[e]
if(A.C(d)!==3)continue
k=A.b([],a0)
f=A.b([],a0)
e=A.b([],a0)
c=A.b([],a0)
b=A.b([],r)
a=new A.q(7,d,k,f,e,c,b)
a.st(A.b([q],a0))
if(!(l<a1.length))return A.a(a1,l)
B.a.i(k,a1[l])
if(!(i<a1.length))return A.a(a1,i)
B.a.i(k,a1[i])
if(!(g<a1.length))return A.a(a1,g)
B.a.i(k,a1[g])
for(o=0;o<9;++o){n=p[o]
e=!1
if(!B.a.X(k,n)){if(!(n<t.length))return A.a(t,n)
if(t[n]===0){if(!(n<81))return A.a(s,n)
e=(s[n]&d)!==0}}if(e)B.a.i(f,n)}if(f.length!==0)if(a3.$1(a))return}}},
di(a){var t={}
t.a=null
A.d8(a,new A.b3(t))
return t.a},
db(a4,a5){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0,a1,a2,a3=A.j(9,0,u.S)
for(t=a4.b,s=u.t,r=u.p,q=0;q<=9;q+=9){p=9-q
for(o=1;o<=9;++o){n=B.b.k(1,o)
for(m=0;m<9;++m){l=$.k()[q+m]
for(k=0,j=0;j<9;++j){i=l[j]
if(!(i<81))return A.a(t,i)
if((t[i]&n)!==0)k=(k|B.b.k(1,j))>>>0}B.a.h(a3,m,k)}for(h=0;h<9;++h){if(A.C(a3[h])!==2)continue
for(g=h+1,i=q+h;g<9;++g){if(a3[g]!==a3[h])continue
f=A.b([],s)
e=A.b([],s)
d=A.b([],s)
c=A.b([],s)
b=A.b([],r)
a=new A.q(5,n,f,e,d,c,b)
d=q+g
a.st(A.b([i,d],s))
a0=A.b([],s)
for(j=0;j<9;++j)if((a3[h]&B.b.k(1,j))>>>0!==0)B.a.i(a0,p+j)
a.sD(a0)
for(j=0;j<9;++j){if((a3[h]&B.b.k(1,j))>>>0===0)continue
c=$.k()
B.a.i(f,c[i][j])
B.a.i(f,c[d][j])
for(c=p+j,a1=0;a1<9;++a1){if(a1===h||a1===g)continue
a2=$.k()[c][a1]
if(!(a2<81))return A.a(t,a2)
if((t[a2]&n)!==0)B.a.i(e,a2)}}if(e.length!==0)if(a5.$1(a))return}}}}},
dl(a){var t={}
t.a=null
A.db(a,new A.b6(t))
return t.a},
da(b2,b3){var t,s,r,q,p,o,n,m,l,k,j,i,h,g,f,e,d,c,b,a,a0,a1,a2,a3,a4,a5,a6,a7,a8,a9,b0,b1=A.j(9,0,u.S)
for(t=b2.b,s=u.t,r=u.p,q=0;q<=9;q+=9){p=9-q
for(o=1;o<=9;++o){n=B.b.k(1,o)
for(m=0;m<9;++m){l=$.k()[q+m]
for(k=0,j=0;j<9;++j){i=l[j]
if(!(i<81))return A.a(t,i)
if((t[i]&n)!==0)k=(k|B.b.k(1,j))>>>0}B.a.h(b1,m,k)}for(h=0;h<9;h=g)for(g=h+1,i=q+h,f=g;f<9;f=e)for(e=f+1,d=q+f,c=e;c<9;++c){a=0
for(;;){if(!(a<3)){b=!0
break}if(a===0)m=h
else m=a===1?f:c
a0=A.C(b1[m])
if(a0<2||a0>3){b=!1
break}++a}if(!b)continue
a1=(b1[h]|b1[f]|b1[c])>>>0
if(A.C(a1)!==3)continue
a2=A.b([],s)
a3=A.b([],s)
a4=A.b([],s)
a5=A.b([],s)
a6=A.b([],r)
a7=new A.q(8,n,a2,a3,a4,a5,a6)
a7.st(A.b([i,d,q+c],s))
a8=A.b([],s)
for(j=0;j<9;++j)if((a1&B.b.k(1,j))>>>0!==0)B.a.i(a8,p+j)
a7.sD(a8)
for(a=0;a<3;++a){if(a===0)m=h
else m=a===1?f:c
for(a4=q+m,j=0;j<9;++j)if((b1[m]&B.b.k(1,j))>>>0!==0)B.a.i(a2,$.k()[a4][j])}for(j=0;j<9;++j){if((a1&B.b.k(1,j))>>>0===0)continue
for(a2=p+j,a9=0;a9<9;++a9){if(a9===h||a9===f||a9===c)continue
b0=$.k()[a2][a9]
if(!(b0<81))return A.a(t,b0)
if((t[b0]&n)!==0)B.a.i(a3,b0)}}if(a3.length!==0)if(b3.$1(a7))return}}}},
dk(a){var t={}
t.a=null
A.da(a,new A.b5(t))
return t.a},
d2(a){var t,s,r,q,p,o,n=a.length
if(0>=n)return A.a(a,0)
t=a[0]
s=B.b.l(t,9)
q=1
for(;;){if(!(q<n)){r=!0
break}if(B.b.l(a[q],9)!==s){r=!1
break}++q}if(r)return s
p=B.b.m(t,9)
q=1
for(;;){if(!(q<n)){o=!0
break}if(B.b.m(a[q],9)!==p){o=!1
break}++q}if(o)return 9+p
return-1},
bp(a,b){var t,s
for(t=a.length,s=0;s<t;++s)if(a[s]===b)return!0
return!1},
bQ(a){var t,s,r,q,p=u.S,o=A.cY(p,p),n=new A.aV(A.j(81,0,p),o),m=A.cI(a)
if(m==null){n.sO(A.aU(a,p))
return n}while(!m.gZ()){p=A.dd(m)
t=p==null?A.df(m):p
if(t==null)t=A.dh(m)
if(t!=null){m.af(t.b,t.c)
s=t.a}else{p=A.dg(m)
if(p==null)p=A.de(m)
if(p==null)p=A.dj(m)
if(p==null)p=A.dc(m)
if(p==null)p=A.di(m)
r=p==null?A.dl(m):p
if(r==null)r=A.dk(m)
if(r==null)break
A.d3(r,m)
s=r.a}++n.e
p=o.a0(0,s)
o.h(0,s,(p==null?0:p)+1)
if(n.c!=null){p=A.bP(s)
q=n.c
q.toString
q=p>A.bP(q)
p=q}else p=!0
if(p)n.c=s}p=m.a
n.sO(p)
n.a=m.gZ()&&A.aq(p)
n.d=A.d4(n.c)
return n},
aV:function aV(a,b){var _=this
_.a=!1
_.b=a
_.c=null
_.e=_.d=0
_.f=b},
aN:function aN(a,b){this.a=a
this.b=b},
a9:function a9(a,b,c,d){var _=this
_.a=a
_.b=b
_.c=c
_.e=d},
q:function q(a,b,c,d,e,f,g){var _=this
_.a=a
_.c=b
_.f=c
_.r=d
_.w=e
_.x=f
_.z=g},
b2:function b2(a){this.a=a},
b4:function b4(a){this.a=a},
b0:function b0(a){this.a=a},
b1:function b1(a){this.a=a},
b3:function b3(a){this.a=a},
b6:function b6(a){this.a=a},
b5:function b5(a){this.a=a},
ch(a){return a==null?null:{givens:a.a,solution:a.b}},
es(){var t,s,r="Attempting to rewrap a JS function.",q=v.G,p=new A.be()
if(typeof p=="function")A.ai(A.bh(r))
t=function(a,b){return function(c,d){return a(b,c,d,arguments.length)}}(A.dT,p)
s=$.bx()
t[s]=p
q.ninelyBoard=t
p=new A.bf()
if(typeof p=="function")A.ai(A.bh(r))
t=function(a,b){return function(c,d,e){return a(b,c,d,e,arguments.length)}}(A.dU,p)
t[s]=p
q.ninelyMasterBoard=t},
be:function be(){},
bf:function bf(){},
cp(a){return v.mangledGlobalNames[a]},
ev(a){throw A.i(new A.R("Field '"+a+"' has been assigned during initialization."),new Error())},
aj(){throw A.i(A.cX(""),new Error())},
aL(){throw A.i(A.cW(""),new Error())},
dT(a,b,c,d){u.Z.a(a)
A.F(d)
if(d>=2)return a.$2(b,c)
if(d===1)return a.$1(b)
return a.$0()},
dU(a,b,c,d,e){u.Z.a(a)
A.F(e)
if(e>=3)return a.$3(b,c,d)
if(e===2)return a.$2(b,c)
if(e===1)return a.$1(b)
return a.$0()},
cR(a){return B.b.l(B.b.l(a,9),3)*3+B.b.l(B.b.m(a,9),3)},
C(a){var t
for(t=0;a!==0;){a=(a&a-1)>>>0;++t}return t},
bG(a){var t
for(t=1;t<=9;++t)if((a&B.b.k(1,t))!==0)return t
return 0},
cS(a,b){var t,s,r,q,p=$.ak()
if(!(b<81))return A.a(p,b)
t=p[b]
for(p=t.length,s=0,r=0;r<p;++r){q=t[r]
if(!(q<81))return A.a(a,q)
s|=B.b.k(1,a[q])}return~s&1022},
aq(a){var t,s,r,q,p,o,n
for(t=0;t<27;++t){s=$.k()[t]
for(r=a.length,q=0,p=0;p<9;++p){o=s[p]
if(!(o<r))return A.a(a,o)
n=a[o]
if(n===0)continue
o=B.b.A(1,n)
if((q&o)>>>0!==0)return!1
q|=o}}return!0},
bk(a){var t,s,r
for(t=a.length,s=0,r=0;r<81;++r){if(!(r<t))return A.a(a,r)
if(a[r]!==0)++s}return s},
aP(a){var t,s,r,q,p=A.j(81,0,u.S)
for(t=a.length,s=0,r=0;r<t;++r){q=a.charCodeAt(r)
if(q===32||q===10||q===13||q===9||q===11||q===12)continue
if(s>=81)throw A.c(B.q)
if(q>=49&&q<=57)B.a.h(p,s,q-48)
else if(q!==48&&q!==46)throw A.c(A.bj("Invalid grid character '"+A.dn(q)+"'."));++s}if(s!==81)throw A.c(A.bj("Grid has "+s+" cells, expected 81."))
return p},
Z(a){var t,s
for(t=0,s="";t<81;++t){if(!(t<a.length))return A.a(a,t)
s+=A.bN(48+a[t])}return s.charCodeAt(0)==0?s:s},
cQ(){var t,s,r,q,p,o,n=J.aR(27,u.L)
for(t=u.S,s=0;s<27;++s)n[s]=A.j(9,0,t)
for(r=0;r<9;++r)for(t=r*9,q=9+r,p=18+r,o=0;o<9;++o){B.a.h(n[r],o,t+o)
B.a.h(n[q],o,o*9+r)
B.a.h(n[p],o,(B.b.l(r,3)*3+B.b.l(o,3))*9+(B.b.m(r,3)*3+B.b.m(o,3)))}return n},
cP(){var t,s,r,q,p,o,n,m,l=J.aR(81,u.L)
for(t=u.t,s=0;s<81;++s)l[s]=A.b([],t)
for(r=0;r<81;++r){q=B.b.l(r,9)
p=B.b.m(r,9)
o=B.b.l(q,3)*3+B.b.l(p,3)
for(n=0;n<81;++n){if(n===r)continue
t=B.b.l(n,9)
if(t!==q){m=B.b.m(n,9)
t=m===p||B.b.l(t,3)*3+B.b.l(m,3)===o}else t=!0
if(t)B.a.i(l[r],n)}}return l},
cO(){var t,s=A.b([],u.t)
for(t=18;t<27;++t)B.a.i(s,t)
for(t=0;t<9;++t)B.a.i(s,t)
for(t=9;t<18;++t)B.a.i(s,t)
return s},
dr(a,b){var t,s,r,q,p,o,n,m,l=A.bJ(b),k=A.aP(a.a),j=A.aP(a.b),i=A.bq(9,l),h=A.bV(l),g=A.bV(l),f=l.ae(2)===1,e=u.S,d=A.j(81,0,e),c=A.j(81,0,e)
for(t=0;t<9;++t)for(e=t*9,s=0;s<9;++s){r=h[t]
q=g[s]
if(f){p=q
q=r
r=p}o=r*9+q
n=e+s
if(!(o<81))return A.a(k,o)
m=k[o]
if(m===0)m=0
else{--m
if(!(m>=0&&m<i.length))return A.a(i,m)
m=i[m]+1}B.a.h(d,n,m)
m=j[o]-1
if(!(m>=0&&m<i.length))return A.a(i,m)
B.a.h(c,n,i[m]+1)}return new A.H(A.Z(d),A.Z(c),a.c,a.d,a.e)},
bV(a){var t,s,r,q,p,o=A.bq(3,a),n=A.j(9,0,u.S)
for(t=0;t<3;++t){s=A.bq(3,a)
for(r=t*3,q=0;q<3;++q){if(!(t<o.length))return A.a(o,t)
p=o[t]
if(!(q<s.length))return A.a(s,q)
B.a.h(n,r+q,p*3+s[q])}}return n},
bq(a,b){var t,s,r,q,p=J.aR(a,u.S)
for(t=0;t<a;++t)p[t]=t
for(t=a-1;t>0;--t){s=B.e.M(b.T()*4656612875245797e-25*(t+1))
r=p.length
if(!(t<r))return A.a(p,t)
q=p[t]
if(!(s>=0&&s<r))return A.a(p,s)
p[t]=p[s]
p[s]=q}return p}},B={}
var w=[A,J,B]
var $={}
A.bl.prototype={}
J.as.prototype={
C(a,b){return a===b},
gn(a){return A.ax(a)},
j(a){return"Instance of '"+A.ay(a)+"'"},
gu(a){return A.V(A.bu(this))}}
J.au.prototype={
j(a){return String(a)},
gn(a){return a?519018:218159},
gu(a){return A.V(u.y)},
$iw:1,
$iU:1}
J.a0.prototype={
C(a,b){return null==b},
j(a){return"null"},
gn(a){return 0},
$iw:1}
J.Q.prototype={$iu:1}
J.D.prototype={
gn(a){return 0},
j(a){return String(a)}}
J.b_.prototype={}
J.S.prototype={}
J.a2.prototype={
j(a){var t=a[$.cr()]
if(t==null)t=a[$.bx()]
if(t==null)return this.a1(a)
return"JavaScript function for "+J.Y(t)},
$iO:1}
J.h.prototype={
i(a,b){A.ah(a).c.a(b)
a.$flags&1&&A.bg(a,29)
a.push(b)},
V(a,b){A.ah(a).q("aQ<1>").a(b)
a.$flags&1&&A.bg(a,"addAll",2)
this.a4(a,b)
return},
a4(a,b){var t,s
u.b.a(b)
t=b.length
if(t===0)return
if(a===b)throw A.c(A.bi(a))
for(s=0;s<t;++s)a.push(b[s])},
W(a){a.$flags&1&&A.bg(a,"clear","clear")
a.length=0},
X(a,b){var t
for(t=0;t<a.length;++t)if(J.by(a[t],b))return!0
return!1},
j(a){return A.cT(a,"[","]")},
gn(a){return A.ax(a)},
gv(a){return a.length},
h(a,b,c){A.ah(a).c.a(c)
a.$flags&2&&A.bg(a)
if(!(b>=0&&b<a.length))throw A.c(A.ck(a,b))
a[b]=c},
$iaQ:1,
$iv:1}
J.at.prototype={
ag(a){var t,s,r
if(!Array.isArray(a))return null
t=a.$flags|0
if((t&4)!==0)s="const, "
else if((t&2)!==0)s="unmodifiable, "
else s=(t&1)!==0?"fixed, ":""
r="Instance of '"+A.ay(a)+"'"
if(s==="")return r
return r+" ("+s+"length: "+a.length+")"}}
J.aS.prototype={}
J.al.prototype={
L(){var t,s=this,r=s.a,q=r.length
if(s.b!==q){r=A.co(r)
throw A.c(r)}t=s.c
if(t>=q){s.d=null
return!1}s.d=r[t]
s.c=t+1
return!0}}
J.a1.prototype={
M(a){var t
if(a>=-2147483648&&a<=2147483647)return a|0
if(isFinite(a)){t=a<0?Math.ceil(a):Math.floor(a)
return t+0}throw A.c(A.bX(""+a+".toInt()"))},
j(a){if(a===0&&1/a<0)return"-0.0"
else return""+a},
gn(a){var t,s,r,q,p=a|0
if(a===p)return p&536870911
t=Math.abs(a)
s=Math.log(t)/0.6931471805599453|0
r=Math.pow(2,s)
q=t<1?t/r:r/t
return((q*9007199254740992|0)+(q*3542243181176521|0))*599197+s*1259&536870911},
m(a,b){var t=a%b
if(t===0)return 0
if(t>0)return t
return t+b},
l(a,b){return(a|0)===a?a/b|0:this.aa(a,b)},
aa(a,b){var t=a/b
if(t>=-2147483648&&t<=2147483647)return t|0
if(t>0){if(t!==1/0)return Math.floor(t)}else if(t>-1/0)return Math.ceil(t)
throw A.c(A.bX("Result of truncating division is "+A.l(t)+": "+A.l(a)+" ~/ "+b))},
A(a,b){if(b<0)throw A.c(A.ek(b))
return b>31?0:a<<b>>>0},
k(a,b){return b>31?0:a<<b>>>0},
U(a,b){var t
if(a>0)t=this.a9(a,b)
else{t=b>31?31:b
t=a>>t>>>0}return t},
a9(a,b){return b>31?0:a>>>b},
gu(a){return A.V(u.H)},
$iX:1}
J.a_.prototype={
N(a,b){var t=this.A(1,b-1)
return((a&t-1)>>>0)-((a&t)>>>0)},
gu(a){return A.V(u.S)},
$iw:1,
$im:1}
J.av.prototype={
gu(a){return A.V(u.i)},
$iw:1}
J.P.prototype={
E(a,b){var t=b.length
if(t>a.length)return!1
return b===a.substring(0,t)},
F(a,b,c){return a.substring(b,A.d0(b,c,a.length))},
P(a,b){return this.F(a,b,null)},
B(a){var t,s,r,q=a.trim(),p=q.length
if(p===0)return q
if(0>=p)return A.a(q,0)
if(q.charCodeAt(0)===133){t=J.cU(q,1)
if(t===p)return""}else t=0
s=p-1
if(!(s>=0))return A.a(q,s)
r=q.charCodeAt(s)===133?J.cV(q,s):p
if(t===0&&r===p)return q
return q.substring(t,r)},
ac(a,b,c){var t
if(c<0||c>a.length)throw A.c(A.az(c,0,a.length,null,null))
t=a.indexOf(b,c)
return t},
j(a){return a},
gn(a){var t,s,r
for(t=a.length,s=0,r=0;r<t;++r){s=s+a.charCodeAt(r)&536870911
s=s+((s&524287)<<10)&536870911
s^=s>>6}s=s+((s&67108863)<<3)&536870911
s^=s>>11
return s+((s&16383)<<15)&536870911},
gu(a){return A.V(u.N)},
gv(a){return a.length},
$iw:1,
$ibK:1,
$iG:1}
A.R.prototype={
j(a){return"LateInitializationError: "+this.a}}
A.a8.prototype={}
A.b8.prototype={
p(a){var t,s,r=this,q=new RegExp(r.a).exec(a)
if(q==null)return null
t=Object.create(null)
s=r.b
if(s!==-1)t.arguments=q[s+1]
s=r.c
if(s!==-1)t.argumentsExpr=q[s+1]
s=r.d
if(s!==-1)t.expr=q[s+1]
s=r.e
if(s!==-1)t.method=q[s+1]
s=r.f
if(s!==-1)t.receiver=q[s+1]
return t}}
A.a6.prototype={
j(a){return"Null check operator used on a null value"}}
A.aw.prototype={
j(a){var t,s=this,r="NoSuchMethodError: method not found: '",q=s.b
if(q==null)return"NoSuchMethodError: "+s.a
t=s.c
if(t==null)return r+q+"' ("+s.a+")"
return r+q+"' on '"+t+"' ("+s.a+")"}}
A.aF.prototype={
j(a){var t=this.a
return t.length===0?"Error":"Error: "+t}}
A.aZ.prototype={
j(a){return"Throw of null ('"+(this.a===null?"null":"undefined")+"' from JavaScript)"}}
A.A.prototype={
j(a){var t=this.constructor,s=t==null?null:t.name
return"Closure '"+A.cq(s==null?"unknown":s)+"'"},
$iO:1,
gai(){return this},
$C:"$1",
$R:1,
$D:null}
A.ao.prototype={$C:"$2",$R:2}
A.aE.prototype={}
A.aC.prototype={
j(a){var t=this.$static_name
if(t==null)return"Closure of unknown static method"
return"Closure '"+A.cq(t)+"'"}}
A.N.prototype={
C(a,b){if(b==null)return!1
if(this===b)return!0
if(!(b instanceof A.N))return!1
return this.$_target===b.$_target&&this.a===b.a},
gn(a){return(A.et(this.a)^A.ax(this.$_target))>>>0},
j(a){return"Closure '"+this.$_name+"' of "+("Instance of '"+A.ay(this.a)+"'")}}
A.aA.prototype={
j(a){return"RuntimeError: "+this.a}}
A.a3.prototype={
gv(a){return this.a},
a0(a,b){var t,s,r,q,p=null
if(typeof b=="string"){t=this.b
if(t==null)return p
s=t[b]
r=s==null?p:s.b
return r}else if(typeof b=="number"&&(b&0x3fffffff)===b){q=this.c
if(q==null)return p
s=q[b]
r=s==null?p:s.b
return r}else return this.ad(b)},
ad(a){var t,s,r=this.d
if(r==null)return null
t=r[J.aM(a)&1073741823]
s=this.Y(t,a)
if(s<0)return null
return t[s].b},
h(a,b,c){var t,s,r,q,p,o,n=this,m=n.$ti
m.c.a(b)
m.y[1].a(c)
if(typeof b=="string"){t=n.b
n.R(t==null?n.b=n.I():t,b,c)}else if(typeof b=="number"&&(b&0x3fffffff)===b){s=n.c
n.R(s==null?n.c=n.I():s,b,c)}else{r=n.d
if(r==null)r=n.d=n.I()
q=J.aM(b)&1073741823
p=r[q]
if(p==null)r[q]=[n.J(b,c)]
else{o=n.Y(p,b)
if(o>=0)p[o].b=c
else p.push(n.J(b,c))}}},
ab(a,b){var t,s,r=this
r.$ti.q("~(1,2)").a(b)
t=r.e
s=r.r
while(t!=null){b.$2(t.a,t.b)
if(s!==r.r)throw A.c(A.bi(r))
t=t.c}},
R(a,b,c){var t,s=this.$ti
s.c.a(b)
s.y[1].a(c)
t=a[b]
if(t==null)a[b]=this.J(b,c)
else t.b=c},
J(a,b){var t=this,s=t.$ti,r=new A.aT(s.c.a(a),s.y[1].a(b))
if(t.e==null)t.e=t.f=r
else t.f=t.f.c=r;++t.a
t.r=t.r+1&1073741823
return r},
Y(a,b){var t,s
if(a==null)return-1
t=a.length
for(s=0;s<t;++s)if(J.by(a[s].a,b))return s
return-1},
j(a){return A.bI(this)},
I(){var t=Object.create(null)
t["<non-identifier-key>"]=t
delete t["<non-identifier-key>"]
return t}}
A.aT.prototype={}
A.r.prototype={
q(a){return A.bc(v.typeUniverse,this,a)},
a5(a){return A.dG(v.typeUniverse,this,a)}}
A.aH.prototype={}
A.bb.prototype={
j(a){return A.n(this.a,null)}}
A.aG.prototype={
j(a){return this.a}}
A.ad.prototype={}
A.a4.prototype={
gv(a){return this.a},
j(a){return A.bI(this)},
$ibn:1}
A.aW.prototype={
$2(a,b){var t,s=this.a
if(!s.a)this.b.a+=", "
s.a=!1
s=this.b
t=A.l(a)
s.a=(s.a+=t)+": "
t=A.l(b)
s.a+=t},
$S:1}
A.ba.prototype={
j(a){return this.S()}}
A.e.prototype={}
A.am.prototype={
j(a){var t=this.a
if(t!=null)return"Assertion failed: "+A.aO(t)
return"Assertion failed"}}
A.ab.prototype={}
A.z.prototype={
gH(){return"Invalid argument"+(!this.a?"(s)":"")},
gG(){return""},
j(a){var t=this,s=t.c,r=s==null?"":" ("+s+")",q=t.d,p=q==null?"":": "+q,o=t.gH()+r+p
if(!t.a)return o
return o+t.gG()+": "+A.aO(t.gK())},
gK(){return this.b}}
A.a7.prototype={
gK(){return A.c8(this.b)},
gH(){return"RangeError"},
gG(){var t,s=this.e,r=this.f
if(s==null)t=r!=null?": Not less than or equal to "+A.l(r):""
else if(r==null)t=": Not greater than or equal to "+A.l(s)
else if(r>s)t=": Not in inclusive range "+A.l(s)+".."+A.l(r)
else t=r<s?": Valid value range is empty":": Only valid value is "+A.l(s)
return t}}
A.ar.prototype={
gK(){return A.F(this.b)},
gH(){return"RangeError"},
gG(){if(A.F(this.b)<0)return": index must not be negative"
var t=this.f
if(t===0)return": no indices are valid"
return": index should be less than "+t},
gv(a){return this.f}}
A.ac.prototype={
j(a){return"Unsupported operation: "+this.a}}
A.aB.prototype={
j(a){return"Bad state: "+this.a}}
A.ap.prototype={
j(a){var t=this.a
if(t==null)return"Concurrent modification during iteration."
return"Concurrent modification during iteration: "+A.aO(t)+"."}}
A.aa.prototype={
j(a){return"Stack Overflow"},
$ie:1}
A.t.prototype={
j(a){var t=this.a,s=""!==t?"FormatException: "+t:"FormatException"
return s}}
A.a5.prototype={
gn(a){return A.d.prototype.gn.call(this,0)},
j(a){return"null"}}
A.d.prototype={$id:1,
C(a,b){return this===b},
gn(a){return A.ax(this)},
j(a){return"Instance of '"+A.ay(this)+"'"},
gu(a){return A.eo(this)},
toString(){return this.j(this)}}
A.aD.prototype={
gv(a){return this.a.length},
j(a){var t=this.a
return t.charCodeAt(0)==0?t:t}}
A.b7.prototype={
ah(a,b,c){var t,s,r,q,p,o,n=A.bJ(b),m=A.bU(a),l=m[0],k=m[1]
for(t=u.S,s=0;s<c;++s){r=A.j(81,0,t)
if(!A.bR(r,0,n))A.ai(new A.aB("Failed to build a solved grid."))
q=this.a6(r,a,l,n)
p=A.bk(q)
if(p<l||p>k)continue
o=A.bQ(q)
if(!o.a||o.d!==a)continue
return new A.H(A.Z(q),A.Z(r),a,o.c,p)}return null},
a6(a,b,c,d){var t,s,r,q,p,o,n,m,l,k=u.S,j=A.aU(u.L.a(a),k),i=J.aR(41,k)
for(t=0;t<41;++t)i[t]=t
A.bT(i,d)
for(s=81,r=0;r<41;++r){t=i[r]
q=80-t
p=s-(t===q?1:2)
if(p<c)continue
k=j.length
if(!(t<k))return A.a(j,t)
o=j[t]
if(!(q>=0&&q<k))return A.a(j,q)
n=j[q]
B.a.h(j,t,0)
B.a.h(j,q,0)
m=A.dq(j,2)===1
if(m){l=A.bQ(j)
m=l.a&&l.d<=b}if(m)s=p
else{k=j.length
if(!(t<k))return A.a(j,t)
j[t]=o
if(!(q<k))return A.a(j,q)
j[q]=n}}return j}}
A.aX.prototype={
a2(a,b){var t,s,r,q,p,o,n,m,l=this,k=u.t,j=A.b([],k),i=A.b([],k)
k=l.a
t=k.length
for(s=0,r=!0;s<t;){q=B.c.ac(k,"\n",s)
if(q<0)q=t
p=s
for(;;){if(p<q){if(!(p>=0&&p<t))return A.a(k,p)
o=k.charCodeAt(p)
o=o===32||o===9||o===10||o===11||o===12||o===13}else o=!1
if(!o)break;++p}n=q
for(;;){o=n>p
if(o){m=n-1
if(!(m>=0&&m<t))return A.a(k,m)
m=k.charCodeAt(m)
m=m===32||m===9||m===10||m===11||m===12||m===13}else m=!1
if(!m)break;--n}if(o){if(!(p>=0&&p<t))return A.a(k,p)
if(k.charCodeAt(p)===35){if(r)l.a8(B.c.F(k,p,n))}else{B.a.i(j,p)
B.a.i(i,n-p)}r=!1}s=q+1}k=u.L
k.a(j)
l.b!==$&&A.aL()
l.b=j
k.a(i)
l.c!==$&&A.aL()
l.c=i
k=u.r.a(A.j(j.length,null,u.x))
l.d!==$&&A.aL()
l.d=k
k=u.y
o=u.v
m=o.a(A.j(j.length,!1,k))
l.e!==$&&A.aL()
l.e=m
k=o.a(A.j(j.length,!1,k))
l.f!==$&&A.aL()
l.f=k},
a8(a){var t,s,r
if(!B.c.E(a,"#pool"))return
t=a.split(" ")
for(s=0;s<t.length;++s){r=t[s]
if(B.c.E(r,"v="))A.bM(B.c.B(B.c.P(r,2)),null)
else if(B.c.E(r,"n="))A.bM(B.c.B(B.c.P(r,2)),null)}},
a_(a,b){var t,s,r,q,p,o=this,n=null,m=o.b
m===$&&A.aj()
r=m.length
if(a>=r)return n
q=o.f
q===$&&A.aj()
if(!(a<q.length))return A.a(q,a)
if(q[a])return n
q=o.d
q===$&&A.aj()
if(!(a<q.length))return A.a(q,a)
t=q[a]
if(t==null){try{if(!(a<r))return A.a(m,a)
m=m[a]
r=o.c
r===$&&A.aj()
if(!(a<r.length))return A.a(r,a)
t=A.cZ(B.c.F(o.a,m,m+r[a]))}catch(p){s=A.ex(p)
o.a7(a,J.Y(s))
return n}B.a.h(q,a,t)}return t},
a7(a,b){var t=this.f
t===$&&A.aj()
B.a.h(t,a,!0);++this.y
t=this.d
t===$&&A.aj()
B.a.h(t,a,null)}}
A.B.prototype={
S(){return"DifficultyLevel."+this.b}}
A.o.prototype={
S(){return"LogicTechnique."+this.b}}
A.H.prototype={}
A.aY.prototype={
a3(a){var t,s,r,q,p,o,n=161803398-(a===-2147483648?2147483647:Math.abs(a)),m=this.a
B.a.h(m,55,n)
for(t=1,s=1;s<55;++s){r=B.b.m(21*s,55)
B.a.h(m,r,t)
q=n-t
t=(q&2147483647)-((q&2147483648)>>>0)
if(t<0)t+=2147483647
n=m[r]}for(p=1;p<5;++p)for(s=1;s<56;++s){o=s+30
if(o>=55)o-=55
q=m[s]-m[1+o]
B.a.h(m,s,(q&2147483647)-((q&2147483648)>>>0))
q=m[s]
if(q<0)B.a.h(m,s,q+2147483647)}},
T(){var t,s,r,q=this,p=++q.b
if(p>=56)p=q.b=1
t=++q.c
if(t>=56)t=q.c=1
s=q.a
r=B.b.N(s[p]-s[t],32)
if(r===2147483647)--r
if(r<0)r+=2147483647
B.a.h(s,p,r)
return r},
ae(a){var t,s,r,q=this,p=++q.b
if(p>=56)p=q.b=1
t=++q.c
if(t>=56)t=q.c=1
s=q.a
r=B.b.N(s[p]-s[t],32)
if(r===2147483647)--r
if(r<0)r+=2147483647
B.a.h(s,p,r)
return B.e.M(r*4656612875245797e-25*a)}}
A.aV.prototype={
sO(a){this.b=u.L.a(a)}}
A.aN.prototype={
gZ(){var t,s,r
for(t=this.a,s=t.length,r=0;r<81;++r){if(!(r<s))return A.a(t,r)
if(t[r]===0)return!1}return!0},
af(a,b){var t,s,r,q,p
B.a.h(this.a,a,b)
t=this.b
B.a.h(t,a,0)
s=~B.b.k(1,b)
r=$.ak()
if(!(a>=0&&a<81))return A.a(r,a)
q=r[a]
for(p=0;p<q.length;++p){r=q[p]
if(!(r<81))return A.a(t,r)
B.a.h(t,r,t[r]&s)}}}
A.a9.prototype={}
A.q.prototype={
st(a){this.w=u.L.a(a)},
sD(a){this.x=u.L.a(a)}}
A.b2.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b4.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b0.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b1.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b3.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b6.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.b5.prototype={
$1(a){this.a.a=a
return!0},
$S:0}
A.be.prototype={
$2(a,b){A.F(a)
return A.ch(A.el(A.F(b),a))},
$S:2}
A.bf.prototype={
$3(a,b,c){var t,s,r
A.aI(a)
A.F(b)
A.F(c)
t=new A.aX(a)
t.a2(a,null)
s=c<=0?200:4000
r=t.a_(B.b.m(B.b.N(b,32)>>>0,s),!1)
return A.ch(r==null?null:A.dr(r,b))},
$S:3};(function aliases(){var t=J.D.prototype
t.a1=t.j})();(function inheritance(){var t=hunkHelpers.inherit,s=hunkHelpers.inheritMany
t(A.d,null)
s(A.d,[A.bl,J.as,A.a8,J.al,A.e,A.b8,A.aZ,A.A,A.a4,A.aT,A.r,A.aH,A.bb,A.ba,A.aa,A.t,A.a5,A.aD,A.b7,A.aX,A.H,A.aY,A.aV,A.aN,A.a9,A.q])
s(J.as,[J.au,J.a0,J.Q,J.a1,J.P])
s(J.Q,[J.D,J.h])
s(J.D,[J.b_,J.S,J.a2])
t(J.at,A.a8)
t(J.aS,J.h)
s(J.a1,[J.a_,J.av])
s(A.e,[A.R,A.ab,A.aw,A.aF,A.aA,A.aG,A.am,A.z,A.ac,A.aB,A.ap])
t(A.a6,A.ab)
s(A.A,[A.ao,A.aE,A.b2,A.b4,A.b0,A.b1,A.b3,A.b6,A.b5,A.bf])
s(A.aE,[A.aC,A.N])
t(A.a3,A.a4)
t(A.ad,A.aG)
s(A.ao,[A.aW,A.be])
s(A.z,[A.a7,A.ar])
s(A.ba,[A.B,A.o])})()
var v={G:typeof self!="undefined"?self:globalThis,typeUniverse:{eC:new Map(),tR:{},eT:{},tPV:{},sEA:[]},mangledGlobalNames:{m:"int",cl:"double",X:"num",G:"String",U:"bool",a5:"Null",v:"List",d:"Object",bn:"Map",u:"JSObject"},mangledNames:{},types:["U(q)","~(d?,d?)","u?(m,m)","u?(G,m,m)"],arrayRti:Symbol("$ti")}
A.dF(v.typeUniverse,JSON.parse('{"a2":"D","b_":"D","S":"D","au":{"U":[],"w":[]},"a0":{"w":[]},"Q":{"u":[]},"D":{"u":[]},"h":{"v":["1"],"u":[],"aQ":["1"]},"at":{"a8":[]},"aS":{"h":["1"],"v":["1"],"u":[],"aQ":["1"]},"a1":{"X":[]},"a_":{"m":[],"X":[],"w":[]},"av":{"X":[],"w":[]},"P":{"G":[],"bK":[],"w":[]},"R":{"e":[]},"a6":{"e":[]},"aw":{"e":[]},"aF":{"e":[]},"A":{"O":[]},"ao":{"O":[]},"aE":{"O":[]},"aC":{"O":[]},"N":{"O":[]},"aA":{"e":[]},"a3":{"a4":["1","2"],"bn":["1","2"]},"aG":{"e":[]},"ad":{"e":[]},"a4":{"bn":["1","2"]},"m":{"X":[]},"v":{"aQ":["1"]},"G":{"bK":[]},"am":{"e":[]},"ab":{"e":[]},"z":{"e":[]},"a7":{"e":[]},"ar":{"e":[]},"ac":{"e":[]},"aB":{"e":[]},"ap":{"e":[]},"aa":{"e":[]}}'))
var u=(function rtii(){var t=A.aJ
return{C:t("e"),Z:t("O"),p:t("h<v<m>>"),s:t("h<G>"),b:t("h<@>"),t:t("h<m>"),T:t("a0"),m:t("u"),g:t("a2"),v:t("v<U>"),j:t("v<@>"),L:t("v<m>"),r:t("v<H?>"),P:t("a5"),K:t("d"),J:t("eD"),N:t("G"),R:t("w"),o:t("S"),y:t("U"),i:t("cl"),S:t("m"),O:t("bF<a5>?"),z:t("u?"),X:t("d?"),w:t("G?"),x:t("H?"),u:t("U?"),I:t("cl?"),A:t("m?"),n:t("X?"),H:t("X")}})();(function constants(){var t=hunkHelpers.makeConstList
B.v=J.as.prototype
B.a=J.h.prototype
B.b=J.a_.prototype
B.e=J.a1.prototype
B.c=J.P.prototype
B.w=J.Q.prototype
B.h=function getTagFallback(o) {
  var s = Object.prototype.toString.call(o);
  return s.substring(8, s.length - 1);
}
B.n=new A.t("givens are inconsistent")
B.o=new A.t("grids must be 81 characters")
B.p=new A.t("not a Master line")
B.q=new A.t("Grid has more than 81 cells.")
B.r=new A.t("expected 'Master,givens,solution[,t=hex]'")
B.t=new A.t("givens differ from the solution")
B.u=new A.t("solution is not a valid full grid")
B.i=new A.B(0,"easy")
B.j=new A.B(1,"medium")
B.k=new A.B(2,"hard")
B.l=new A.B(3,"expert")
B.m=new A.B(4,"master")
B.f=t([B.i,B.j,B.k,B.l,B.m],A.aJ("h<B>"))
B.x=new A.o(0,"fullHouse")
B.y=new A.o(1,"nakedSingle")
B.z=new A.o(2,"hiddenSingle")
B.A=new A.o(3,"nakedPair")
B.B=new A.o(4,"pointingPair")
B.C=new A.o(5,"xWing")
B.D=new A.o(6,"hiddenPair")
B.E=new A.o(7,"nakedTriple")
B.F=new A.o(8,"swordfish")
B.d=t([B.x,B.y,B.z,B.A,B.B,B.C,B.D,B.E,B.F],A.aJ("h<o>"))})();(function staticFields(){$.y=A.b([],A.aJ("h<d>"))
$.bL=null
$.bC=null
$.bB=null})();(function lazyInitializers(){var t=hunkHelpers.lazyFinal,s=hunkHelpers.lazy
t($,"ez","cr",()=>A.cm("_$dart_dartClosure"))
t($,"ey","bx",()=>A.cm("_$dart_dartClosure_dartJSInterop"))
t($,"eP","cD",()=>A.b([new J.at()],A.aJ("h<a8>")))
t($,"eE","ct",()=>A.x(A.b9({
toString:function(){return"$receiver$"}})))
t($,"eF","cu",()=>A.x(A.b9({$method$:null,
toString:function(){return"$receiver$"}})))
t($,"eG","cv",()=>A.x(A.b9(null)))
t($,"eH","cw",()=>A.x(function(){var $argumentsExpr$="$arguments$"
try{null.$method$($argumentsExpr$)}catch(r){return r.message}}()))
t($,"eK","cz",()=>A.x(A.b9(void 0)))
t($,"eL","cA",()=>A.x(function(){var $argumentsExpr$="$arguments$"
try{(void 0).$method$($argumentsExpr$)}catch(r){return r.message}}()))
t($,"eJ","cy",()=>A.x(A.bW(null)))
t($,"eI","cx",()=>A.x(function(){try{null.$method$}catch(r){return r.message}}()))
t($,"eN","cC",()=>A.x(A.bW(void 0)))
t($,"eM","cB",()=>A.x(function(){try{(void 0).$method$}catch(r){return r.message}}()))
s($,"eQ","cE",()=>new A.b7())
t($,"eC","k",()=>A.cQ())
t($,"eB","ak",()=>A.cP())
t($,"eA","cs",()=>A.cO())})();(function nativeSupport(){!function(){var t=function(a){var n={}
n[a]=1
return Object.keys(hunkHelpers.convertToFastObject(n))[0]}
v.getIsolateTag=function(a){return t("___dart_"+a+v.isolateTag)}
var s="___dart_isolate_tags_"
var r=Object[s]||(Object[s]=Object.create(null))
var q="_ZxYxX"
for(var p=0;;p++){var o=t(q+"_"+p+"_")
if(!(o in r)){r[o]=1
v.isolateTag=o
break}}}()
hunkHelpers.setOrUpdateInterceptorsByTag({})
hunkHelpers.setOrUpdateLeafTags({})})()
Function.prototype.$3=function(a,b,c){return this(a,b,c)}
Function.prototype.$2=function(a,b){return this(a,b)}
Function.prototype.$1=function(a){return this(a)}
Function.prototype.$0=function(){return this()}
convertAllToFastObject(w)
convertToFastObject($);(function(a){if(typeof document==="undefined"){a(null)
return}if(typeof document.currentScript!="undefined"){a(document.currentScript)
return}var t=document.scripts
function onLoad(b){for(var r=0;r<t.length;++r){t[r].removeEventListener("load",onLoad,false)}a(b.target)}for(var s=0;s<t.length;++s){t[s].addEventListener("load",onLoad,false)}})(function(a){v.currentScript=a
var t=A.es
if(typeof dartMainRunner==="function"){dartMainRunner(t,[])}else{t([])}})})()