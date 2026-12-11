"use strict";
const $ = id => document.getElementById(id);
const names = ["코","왼쪽 눈","오른쪽 눈","왼쪽 귀","오른쪽 귀","왼쪽 어깨","오른쪽 어깨","왼쪽 팔꿈치","오른쪽 팔꿈치","왼쪽 손목","오른쪽 손목","왼쪽 엉덩이","오른쪽 엉덩이","왼쪽 무릎","오른쪽 무릎","왼쪽 발목","오른쪽 발목"];
const edges=[[0,1],[0,2],[1,3],[2,4],[5,6],[5,7],[7,9],[6,8],[8,10],[5,11],[6,12],[11,12],[11,13],[13,15],[12,14],[14,16]];
const states=["미검수","검수 중","검수 완료","판단 보류"];
const {review, images, digest} = JSON.parse($("review-data").textContent);
const frames = review.frames;
const jointKeys = review.joint_order;
const format = review.format;
const key = format + "-team-" + digest;
function editable({person, bbox, points, status, note}) {
  return structuredClone({person, bbox, points, status, note});
}
const appliedReview = Object.fromEntries(frames.map(f => [f.id, editable(f)]));
let index=0, selected=5, closeup=false, boxMode=false, drag=null, drafts=structuredClone(appliedReview), history=[];
const frame=()=>frames[index];
const clip=(v,n)=>Math.max(0,Math.min(n-1,v));
const item = () => drafts[frame().id];
function snapshot(){history.push(structuredClone(item()));if(history.length>80)history.shift();}
function save(){
  try{localStorage.setItem(key,JSON.stringify({index,drafts}));}
  catch{$("alert").textContent="브라우저 저장을 사용할 수 없습니다. JSON으로 저장하세요.";}
}
function valid(r,f){
  const coord=(v,n)=>Number.isFinite(v)&&v>=0&&v<n;
  return r && Number.isInteger(r.person)&&r.person>=-1&&states.includes(r.status)&&typeof r.note==="string"&&
    Array.isArray(r.points)&&r.points.length===17&&r.points.every(p=>p===null||(Array.isArray(p)&&p.length===2&&coord(p[0],f.width)&&coord(p[1],f.height)))&&
    Array.isArray(r.bbox)&&r.bbox.length===4&&r.bbox.every(Number.isFinite)&&r.bbox[0]>=0&&r.bbox[1]>=0&&r.bbox[2]<=f.width&&r.bbox[3]<=f.height&&r.bbox[0]<r.bbox[2]&&r.bbox[1]<r.bbox[3];
}
try {
 const cached=JSON.parse(localStorage.getItem(key));
 if(cached && frames.every(f=>!Object.hasOwn(cached.drafts,f.id)||valid(cached.drafts[f.id],f))){
   drafts={...structuredClone(appliedReview),...cached.drafts};index=Math.max(0,Math.min(frames.length-1,Number.isInteger(cached.index) ? cached.index : 0));
 }
} catch{$("alert").textContent="브라우저 저장본을 열 수 없습니다. JSON 백업을 불러오세요.";}
function opt(parent,value,label){parent.add(new Option(label,value));}
frames.forEach((f,i)=>opt($("jump"),i,String(i+1).padStart(2,"0")+" / "+frames.length+"　"+f.id.split("_").at(-1)));
names.forEach((n,i)=>opt($("joint"),i,i+"　"+n));
function viewBox() {
 const f=frame(),p=item().bbox,b=f.bbox;
 if(!closeup)return [0,0,f.width,f.height];
 const x=Math.max(0,Math.min(b[0],p[0])-160),y=Math.max(0,Math.min(b[1],p[1])-160);
 return [x,y,Math.min(f.width,Math.max(b[2],p[2])+160)-x,Math.min(f.height,Math.max(b[3],p[3])+160)-y];
}
function overlay(){
 const svg=$("scene"),f=frame(),r=item(),v=viewBox();
 svg.setAttribute("viewBox",v.join(" "));
 const rad=Math.max(v[2]/Math.max(200,svg.clientWidth),v[3]/Math.max(200,svg.clientHeight))*5;
 const box=(b,color)=>'<rect x="'+b[0]+'" y="'+b[1]+'" width="'+(b[2]-b[0])+'" height="'+(b[3]-b[1])+'" fill="none" stroke="'+color+'" stroke-width="2" vector-effect="non-scaling-stroke"/>';
 const circle=(p,color,size,attrs="")=>'<circle cx="'+p[0]+'" cy="'+p[1]+'" r="'+size+'" fill="'+color+'" stroke="#13211f" vector-effect="non-scaling-stroke" '+attrs+'/>';
 let s="";

 if ($("base").checked) {
   s += box(f.bbox, "#ffbc60");
   for (const point of f.points) {
     if (point) s += circle(point, "#ffbc60", rad * 1.25);
   }
 }
 s+=box(r.bbox,"#69f397");
 for(const [a,b] of edges){
   const p=r.points[a],q=r.points[b];if(p&&q)s+='<line x1="'+p[0]+'" y1="'+p[1]+'" x2="'+q[0]+'" y2="'+q[1]+'" stroke="#69f397" stroke-width="2" vector-effect="non-scaling-stroke"/>';
 }
 r.points.forEach((p,i)=>{if(p){s+=circle(p,i===selected?"#ff7db9":"#69f397",rad,'class="drag" data-joint="'+i+'"');
 if($("numbers").checked)s+='<text x="'+(p[0]+rad)+'" y="'+(p[1]-rad)+'" font-size="'+rad*3+'" stroke="black" stroke-width="'+rad*.5+'" paint-order="stroke" fill="white">'+i+'</text>'; }});
 if(drag?.box && drag.end){const a=drag.start,b=drag.end;s+=box([Math.min(a[0],b[0]),Math.min(a[1],b[1]),Math.max(a[0],b[0]),Math.max(a[1],b[1])],"#ff7db9");}
 $("layers").innerHTML=s;
}
function render(){
 const f=frame(),r=item();
 $("fileId").textContent=f.id;$("statusLine").textContent=r.status;$("flags").textContent="받은 검수본의 대상 작업자";
 $("jump").value=index;$("prev").disabled=index===0;$("next").disabled=index===frames.length-1;
 $("progress").textContent="완료 "+Object.values(drafts).filter(v=>v.status==="검수 완료").length+" / "+frames.length;
 $("note").value=r.note;$("joint").value=selected;
 names.forEach((n,i)=>$("joint").options[i].text=i+"　"+n+(r.points[i]?"":"　(결측)"));
 $("zoom").textContent=closeup?"전체 사진 보기":"작업자 확대";$("box").textContent=boxMode?"박스 그리기 취소":"박스 다시 그리기";$("undo").disabled=!history.length;
 if($("scene").dataset.id!==f.id){
   $("scene").dataset.id=f.id;
   $("scene").innerHTML='<image id="photo" width="'+f.width+'" height="'+f.height+'"/><g id="layers"></g>';
   $("photo").setAttribute("href",images[index]);
 }
 overlay();
}
function navigate(i){index=i;history=[];boxMode=false;drag=null;$("alert").textContent="";render();save();}
$("prev").onclick=()=>navigate(index-1);$("next").onclick=()=>navigate(index+1);$("jump").onchange=e=>navigate(Number(e.target.value));
$("zoom").onclick=()=>{closeup=!closeup;render();};
["base","numbers"].forEach(id=>$(id).onchange=overlay);
$("joint").onchange=e=>{selected=Number(e.target.value);overlay();};
$("box").onclick=()=>{boxMode=!boxMode;$("alert").textContent=boxMode?"사진에서 박스의 두 모서리 사이를 드래그하세요.":"";render();};
function edited(){item().status="검수 중";render();save();}
$("missing").onclick=()=>{snapshot();item().points[selected]=null;edited();};
$("undo").onclick=()=>{if(history.length){drafts[frame().id]=history.pop();render();save();}};
$("note").oninput=e=>{item().note=e.target.value;save();};
function mark(status){
 const r=item(),[x,y,right,bottom]=r.bbox;
 const outside=r.points.filter(p=>p && (p[0]<x||p[0]>right||p[1]<y||p[1]>bottom)).length;
 if(status==="검수 완료" && outside && !confirm("박스 밖에 관절 "+outside+"개가 있습니다. 그대로 완료할까요?"))return;
 snapshot();item().status=status;render();save();}
$("approve").onclick=()=>mark("검수 완료");$("hold").onclick=()=>mark("판단 보류");
function xy(e){
 const pt=new DOMPoint(e.clientX,e.clientY).matrixTransform($("scene").getScreenCTM().inverse());
 return [clip(pt.x,frame().width),clip(pt.y,frame().height)];
}
$("scene").onpointerdown=e=>{
 if(e.button!==0||drag)return;
 const p=xy(e),v=viewBox();
 const pt=new DOMPoint(e.clientX,e.clientY).matrixTransform($("scene").getScreenCTM().inverse());
 if(pt.x<v[0]||pt.y<v[1]||pt.x>v[0]+v[2]||pt.y>v[1]+v[3])return;
 const hit=e.target.dataset.joint;
 if(hit!==undefined&&!boxMode)selected=Number(hit);
 $("joint").value=selected;drag={id:e.pointerId,box:boxMode,start:p,hit:hit!==undefined,moved:false};
 $("scene").setPointerCapture(e.pointerId);overlay();
};
$("scene").onpointermove=e=>{
 if(!drag||e.pointerId!==drag.id)return;
 drag.end=xy(e);drag.moved ||= Math.hypot(drag.end[0]-drag.start[0],drag.end[1]-drag.start[1])>1;
 if(!drag.box && drag.moved){if(!drag.before)drag.before=structuredClone(item());item().points[selected]=drag.end;}
 overlay();
};
$("scene").onpointercancel=()=>{if(drag?.before)drafts[frame().id]=drag.before;drag=null;render();};
$("scene").onpointerup=e=>{
 if(!drag||drag.id!==e.pointerId)return;
 const action=drag,p=xy(e);drag=null;
 if(action.box){
   const a=action.start;if(Math.abs(p[0]-a[0])<3||Math.abs(p[1]-a[1])<3){render();return;}
   snapshot();item().bbox=[Math.min(a[0],p[0]),Math.min(a[1],p[1]),Math.max(a[0],p[0]),Math.max(a[1],p[1])];boxMode=false;
 }else{
   if(action.hit&&!action.moved){render();return;}
   if(action.before){history.push(action.before);if(history.length>80)history.shift();}else snapshot();
   item().points[selected]=p;
 }
 edited();
};
$("download").onclick=()=>{
 const data={format,coordinate_system:"original_image_pixels_xy; bbox_xyxy; missing=null",joint_order:jointKeys,frames:frames.map(f=>({id:f.id,sha256:f.sha256,width:f.width,height:f.height,...drafts[f.id]}))};
 const url=URL.createObjectURL(new Blob([JSON.stringify(data,null,2)],{type:"application/json"})),a=document.createElement("a");a.href=url;a.download="pose-review-team-"+new Date().toISOString().replace(/[:.]/g,"-")+".json";a.click();setTimeout(()=>URL.revokeObjectURL(url),2000);
};
$("upload").onclick=()=>$("pick").click();
$("pick").onchange=async e=>{
 const file=e.target.files[0];if(!file)return;
 try{
 const data=JSON.parse(await file.text());
 if(data.format!==format || data.coordinate_system!==review.coordinate_system || JSON.stringify(data.joint_order)!==JSON.stringify(jointKeys)||data.frames?.length!==frames.length)throw Error();
 const loaded={};
 frames.forEach((f,i)=>{const r=data.frames[i];if(r.id!==f.id||r.sha256!==f.sha256||r.width!==f.width||r.height!==f.height||!valid(r,f))throw Error();
 loaded[f.id]={person:r.person,bbox:r.bbox,points:r.points,status:r.status,note:r.note};});
 if(Object.values(drafts).some(r=>r.status!=="미검수"||r.note)&&!confirm("현재 검수 진행 내용을 이 저장본으로 교체할까요?"))return;
 drafts=loaded;navigate(index);$("alert").textContent="검수본을 불러왔습니다.";
 }catch{$("alert").textContent="현재 사진 묶음의 검수본 형식과 일치하지 않습니다.";}finally{e.target.value="";}
};
window.addEventListener("resize",overlay);render();
