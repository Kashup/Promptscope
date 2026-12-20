// Feature extraction shared by calibration and the in-browser estimator.
function feats(t){
 const f=new Array(12).fill(0);if(!t)return f;
 const parts=t.match(/[A-Za-z]+|\d|[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]|[\u00C0-\u024F\u0370-\u03FF\u0400-\u04FF]+|[\u0590-\u08FF\u0900-\u0DFF\u0E00-\u0FFF]|\p{Extended_Pictographic}|\n|[ \t]{2,}|[^\sA-Za-z\d\u00C0-\u024F\u0370-\u04FF\u0590-\u0FFF\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af\p{Extended_Pictographic}]+/gu)||[];
 for(const p of parts){const c=p.charCodeAt(0);
  if(/^[A-Za-z]+$/.test(p)){const L=p.length;if(L<=3)f[0]++;else if(L<=7)f[1]++;else{f[2]++;f[3]+=L}}
  else if(/^\d$/.test(p))f[4]++;
  else if(/^[\u3040-\u30ff\u3400-\u9fff\uac00-\ud7af]$/.test(p))f[5]++;
  else if(/^[\u00C0-\u024F\u0370-\u03FF\u0400-\u04FF]+$/.test(p)){f[6]++;f[7]+=p.length}
  else if(/^[\u0590-\u08FF\u0900-\u0DFF\u0E00-\u0FFF]$/.test(p))f[8]++;
  else if(/^\p{Extended_Pictographic}$/u.test(p))f[9]++;
  else if(p==='\n')f[10]++;
  else if(/^[ \t]+$/.test(p))f[10]+=0.5;
  else f[11]+=p.length;}
 return f}
module.exports={feats};
