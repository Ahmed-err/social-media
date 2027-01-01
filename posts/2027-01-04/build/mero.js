/* Arabic name -> Meroitic letters (approximate: Meroitic has 23 signs, every consonant carries an "a" unless a vowel sign follows) */
const MI={A:0,E:1,I:2,O:3,YA:4,WA:5,BA:6,PA:8,MA:9,NA:10,NE:12,RA:14,LA:16,KHA:17,HHA:18,SA:19,SE:21,KA:22,QA:23,TA:24,TE:26,TO:28,DA:29},CI={A:0,E:1,I:2,O:3,YA:4,WA:5,BA:6,PA:7,MA:8,NA:9,NE:10,RA:11,LA:12,KHA:13,HHA:14,SA:15,SE:17,KA:18,QA:19,TA:20,TE:21,TO:22,DA:23};
const AR={'ا':'A','أ':'A','إ':'I','آ':'A','ء':'','ؤ':'O','ئ':'I','ع':'A','ب':'BA','ت':'TA','ط':'TA','ث':'SA','س':'SA','ص':'SA','ز':'SA','ش':'SA','ج':'KA','غ':'KHA','خ':'KHA','ح':'HHA','ه':'HHA','د':'DA','ذ':'DA','ض':'DA','ظ':'DA','ر':'RA','ف':'PA','ق':'QA','ك':'KA','ل':'LA','م':'MA','ن':'NA','ى':'','ة':''};
function mero(s){s=s.replace(/[\u064B-\u0652\u0640]/g,'').trim();const o=[];for(let i=0;i<s.length;i++){const c=s[i],p=s[i-1],n=s[i+1];if(c==' '){o.push(' ');continue}
 const V='اويىةآأإ';if(c=='ا'&&p&&p!=' '&&!V.includes(p)){continue}
 if(c=='و'){o.push(!p||p==' '||n=='ا'||V.includes(p)?'WA':'O');continue}if(c=='ي'){o.push(!p||p==' '||n=='ا'||V.includes(p)?'YA':'I');continue}
 const k=AR[c];if(k){if(k=='NA'&&(!n||n==' '))o.push('NE');else o.push(k)}}return o}
const hier=a=>a.map(k=>k==' '?' ':String.fromCodePoint(0x10980+MI[k])).join(''),curs=a=>a.map(k=>k==' '?' ':String.fromCodePoint(0x109A0+CI[k])).join('');
if(typeof module!='undefined')module.exports={mero,hier,curs};
