/* Codex-assisted UI. Human labels only; original crop IDs, four classes and 40-item subset remain fixed. */
'use strict';
const $ = id => document.getElementById(id);
const LABELS = ['single_target','wrong_class','multi_object','uncertain'];
const NAMES = ['Một vật đích','Sai loại / nền','Nhiều vật','Chưa chắc'];
const SUBSET = new Set([1,11,18,24,33,37,46,47,52,54,57,58,62,64,95,96,98,101,108,121,128,130,134,136,138,139,140,143,145,149,152,153,156,160,166,180,183,184,189,196].map(n=>'crop_'+String(n).padStart(3,'0')));
const encoder = new TextEncoder();
let pack=null, session=null, key='', items=[], index=0, filter='all', view='all', urls=[], saveOK=true, savedBackup=false;
let undoStack=[], lastAction=0, busy=false, demo=false, imageReady=false, imageGeneration=0;
const now = () => new Date().toISOString();
const hex = data => Array.from(new Uint8Array(data),b=>b.toString(16).padStart(2,'0')).join('');
async function digest(bytes){ return hex(await crypto.subtle.digest('SHA-256',bytes)); }
function tell(message,bad=false){ $('message').textContent=message; $('message').classList.toggle('error',bad); }
function escapeCSV(v){ return '"'+String(v??'').replace(/"/g,'""')+'"'; }
function countDone(){ return items.filter(it=>LABELS.includes(session.labels[it.crop_id]?.label)).length; }
function countReview(){ return items.filter(it=>session.labels[it.crop_id]?.review).length; }
function current(){ return items[index]; }
function canEdit(){ return session && !session.locked && !busy && imageReady; }
function download(name,text,type='application/json;charset=utf-8'){
  const u=URL.createObjectURL(new Blob([text],{type})); const a=document.createElement('a');
  a.href=u; a.download=name; a.click(); setTimeout(()=>URL.revokeObjectURL(u),5000);
}
function persist(){
  if(!session)return;
  session.cursor=current()?.crop_id; session.updated_at=now();
  if(demo){ $('saveState').textContent='Phiên minh họa · không phải dữ liệu thật'; return; }
  try{ localStorage.setItem(key,JSON.stringify(session)); saveOK=true; $('saveState').textContent='Đã tự lưu trên trình duyệt'; }
  catch(e){ saveOK=false; $('saveState').textContent='Không tự lưu được — hãy tải bản sao tiến độ'; }
  savedBackup=false;
}
function isAllowed(it){
  const r=session.labels[it.crop_id]||{};
  return filter==='all'||filter==='empty'&&!r.label||filter==='review'&&r.review||filter==='uncertain'&&r.label==='uncertain';
}
function move(direction){
  if(!session)return;
  for(let i=index+direction;i>=0&&i<items.length;i+=direction){ if(isAllowed(items[i])){index=i;render();return;} }
  tell(direction>0?'Đã đến cuối danh sách đang xem.':'Đã đến đầu danh sách đang xem.');
}
function nextEmpty(){
  for(let k=1;k<=items.length;k++){const i=(index+k)%items.length;if(!session.labels[items[i].crop_id]?.label){index=i;filter='all';$('filter').value='all';render();return;}}
  tell('Đã có nhãn cho toàn bộ crop. Rà các mục đã đánh dấu trước khi xuất.');
}
function choose(label){
  if(!canEdit()||!LABELS.includes(label))return;
  if(Date.now()-lastAction<220)return;
  lastAction=Date.now();
  const cid=current().crop_id, old=session.labels[cid]?structuredClone(session.labels[cid]):null;
  undoStack.push({cid,old});
  if(undoStack.length>40)undoStack.shift();
  const before=old?.label||null;
  session.labels[cid]={...(old||{}),label,updated_at:now()};
  session.history.push({crop_id:cid,action:'label',before,after:label,at:now()});
  persist();
  tell(`${cid}: ${NAMES[LABELS.indexOf(label)]}. Có thể hoàn tác bằng Z.`);
  const last=index===items.length-1;
  if($('autoNext').checked&&!last)move(1);else render();
}
function undo(){
  if(!canEdit()||!undoStack.length)return;
  const u=undoStack.pop();
  const row=session.labels[u.cid]||{};
  if(u.old?.label)row.label=u.old.label;else delete row.label;
  session.labels[u.cid]=row;
  session.history.push({crop_id:u.cid,action:'undo',at:now()});
  index=items.findIndex(x=>x.crop_id===u.cid); filter='all';$('filter').value='all';persist();render();tell('Đã hoàn tác nhãn gần nhất.');
}
function toggleReview(){
  if(!canEdit())return;
  const cid=current().crop_id,r=session.labels[cid]||{};
  session.labels[cid]={...r,review:!r.review};persist();render();
}
function render(){
  if(!session)return;
  const it=current(),r=session.labels[it.crop_id]||{},done=countDone(),review=countReview();
  $('target').textContent=it.prompt; $('cropId').textContent=it.crop_id;
  $('currentLabel').textContent=r.label?'Đã chọn: '+NAMES[LABELS.indexOf(r.label)]:'Chưa gán nhãn';
  $('currentLabel').classList.toggle('hasLabel',!!r.label);
  $('position').textContent=`${index+1} / ${items.length}`;
  $('progressText').textContent=`${done} / ${items.length} đã gán`;
  $('progress').value=done;$('progress').max=items.length;
  $('remaining').textContent=items.length-done;$('reviewCount').textContent=review;
  $('uncertainCount').textContent=items.filter(x=>session.labels[x.crop_id]?.label==='uncertain').length;
  $('whoBadge').textContent=demo?'Phiên tập thao tác · 4 hình minh họa':`${session.labeler} · ${session.mode==='full'?'198 crop':'40 crop đối chiếu'}`;
  $('lockedBadge').hidden=!session.locked;$('note').value=r.note||'';$('note').disabled=!!session.locked;
  $('review').textContent=r.review?'★ Đã đánh dấu xem lại':'☆ Đánh dấu xem lại';$('review').disabled=!!session.locked;
  document.querySelectorAll('[data-label]').forEach(b=>{b.classList.toggle('selected',b.dataset.label===r.label);b.setAttribute('aria-pressed',String(b.dataset.label===r.label));b.disabled=!!session.locked;});
  $('undo').disabled=!!session.locked||!undoStack.length;
  $('jump').value=String(index+1);$('jump').max=items.length;
  $('finish').disabled=demo||!!session.locked||done!==items.length||review>0;
  $('finish').textContent=session.locked?'Đã khóa phiên':'Khóa & tải CSV';
  $('csvAgain').hidden=!session.locked;$('receipt').hidden=!session.locked;
  $('finishHint').textContent=demo?'Phiên minh họa không xuất nhãn nghiên cứu.':session.locked?'Phiên chỉ đọc. Giữ nguyên CSV đã nộp.':done!==items.length?`Cần gán thêm ${items.length-done} crop.`:review?`Còn ${review} mục đánh dấu xem lại. Gỡ dấu khi đã rà; nhãn chưa chắc vẫn có thể là uncertain.`:'Đủ nhãn để khóa. uncertain là nhãn hợp lệ.';
  $('imageCrop').src=pack.urls[it.crop];$('imageZoom').src=pack.urls[it.zoom];$('imageFull').src=pack.urls[it.full];
  imageReady=false;const generation=++imageGeneration;
  document.querySelectorAll('[data-label]').forEach(b=>b.disabled=true);
  Promise.all(['imageCrop','imageZoom','imageFull'].map(id=>$(id).decode())).then(()=>{
    if(generation!==imageGeneration)return;
    imageReady=true;document.querySelectorAll('[data-label]').forEach(b=>b.disabled=!!session?.locked);
  }).catch(()=>{if(generation===imageGeneration)tell('Không đọc được ảnh. Chưa thể gán crop này; kiểm tra thư mục ảnh gốc.',true);});
  $('imageCrop').alt=`Ô cắt ${it.crop_id}; lớp đích ${it.prompt}`;
  $('imageZoom').alt='Vùng quanh khung đỏ';$('imageFull').alt='Ảnh toàn cảnh, khung đỏ là ô đang gán';
  $('size').textContent=it.crop_size.join(' × ')+' px';
  $('croplist').replaceChildren(...items.filter(isAllowed).map(it=>{
    const b=document.createElement('button'),row=session.labels[it.crop_id]||{};
    b.type='button';b.textContent=it.crop_id.slice(-3)+(row.review?' ★':'');b.title=it.crop_id;
    b.className='dot'+(row.label?' done':'')+(it.crop_id===current().crop_id?' active':'');
    b.onclick=()=>{index=items.indexOf(it);render();};return b;
  }));
  setView(view);
}
function setView(which){
  view=which;
  document.querySelectorAll('[data-view]').forEach(b=>{b.classList.toggle('active',b.dataset.view===view);b.setAttribute('aria-pressed',String(b.dataset.view===view));});
  $('views').dataset.focus=view;
}
function setupStep(step){
  if(step===2){
    const who=$('labeler').value.trim();
    if(!who){tell('Nhập tên người thực sự gán nhãn.',true);$('labeler').focus();return;}
    if(who.length>80){tell('Tên người gán quá dài.',true);return;}
  }
  $('identityStep').hidden=step!==1;$('exposureStep').hidden=step!==2;
  $('stepOne').classList.toggle('active',step===1);$('stepTwo').classList.toggle('active',step===2);
  $('stepOne').setAttribute('aria-current',step===1?'step':'false');$('stepTwo').setAttribute('aria-current',step===2?'step':'false');
  tell('');
  if(step===2)document.querySelector('[data-exposure]').focus();else $('labeler').focus();
}
function validateItems(all){
  if(!Array.isArray(all)||all.length!==198)throw Error('items.json phải chứa đúng 198 crop của gói đã chốt.');
  const allowed=new Set(['crop_id','prompt','crop','zoom','full','crop_size','agreement_subset']);
  all.forEach((it,i)=>{
    if(!it||typeof it!=='object'||Object.keys(it).some(k=>!allowed.has(k)))throw Error('Manifest chứa trường ngoài định dạng gán nhãn mù. Hãy dùng items.json của gói gốc.');
    const cid='crop_'+String(i+1).padStart(3,'0');
    if(it.crop_id!==cid||typeof it.prompt!=='string'||!it.prompt.trim()||it.prompt.length>100)throw Error('Mã crop, thứ tự hoặc tên đích không đúng gói gốc.');
    if(it.crop!==`img/${cid}.png`||it.zoom!==`img/zoom_${cid}.jpg`||it.full!==`img/full_${cid}.jpg`)throw Error('Đường dẫn ảnh không đúng định dạng gói.');
    if(!Array.isArray(it.crop_size)||it.crop_size.length!==2||!it.crop_size.every(n=>Number.isInteger(n)&&n>0))throw Error('Kích thước crop không hợp lệ.');
    if(typeof it.agreement_subset!=='boolean'||it.agreement_subset!==SUBSET.has(cid))throw Error('Danh sách 40 crop đối chiếu khác gói đã chốt; không tự chọn lại.');
  });
}
async function loadFolder(files){
  if(!files.length)return;
  if(session&&!confirm('Đổi gói/phiên? Tiến độ hiện tại đã tự lưu; nên tải bản sao trước khi đổi.'))return;
  $('loadState').textContent='Đang kiểm gói ảnh…';$('start').disabled=true;
  $('loadState').classList.remove('error');
  try{
    const manifests=files.filter(f=>/(^|\/)items\.json$/.test(f.webkitRelativePath||f.name));
    if(manifests.length!==1)throw Error('Hãy chọn thư mục chứa đúng một items.json, không chọn cả repo. Giải nén ZIP trước.');
    const mf=manifests[0],path=mf.webkitRelativePath||mf.name,base=path.slice(0,-'items.json'.length);
    const manifestBytes=await mf.arrayBuffer(),all=JSON.parse(new TextDecoder('utf-8',{fatal:true}).decode(manifestBytes));validateItems(all);
    const filemap=new Map(files.map(f=>[f.webkitRelativePath||f.name,f]));
    const required=all.flatMap(it=>[it.crop,it.zoom,it.full]);
    if(required.some(n=>!filemap.has(base+n)))throw Error('Thiếu ảnh crop/zoom/full. Cần nguyên thư mục img của gói 198 crop.');
    if(required.some(n=>filemap.get(base+n).size>16*1024*1024))throw Error('Có ảnh lớn bất thường; hãy kiểm tra lại gói gốc.');
    const hashes=[],prepared={};
    for(let i=0;i<required.length;i++){
      const name=required[i],file=filemap.get(base+name);
      hashes.push(name+':'+await digest(await file.arrayBuffer()));
      prepared[name]=file;
      if(i%60===0)$('loadState').textContent=`Đang kiểm ảnh ${i+1}/${required.length}…`;
    }
    const fingerprint=await digest(encoder.encode(await digest(manifestBytes)+'\n'+hashes.join('\n')));
    urls.forEach(u=>URL.revokeObjectURL(u));urls=[];
    const imageURLs={};for(const [name,file] of Object.entries(prepared)){const u=URL.createObjectURL(file);imageURLs[name]=u;urls.push(u);}
    pack={items:all,urls:imageURLs,fingerprint,manifest_sha256:await digest(manifestBytes)};
    session=null;demo=false;items=[];$('workspace').hidden=true;
    $('loadState').textContent='Đủ 198 crop · 594 ảnh · đúng 40 crop đối chiếu. Chỉ đọc manifest công khai và ảnh.';
    $('start').disabled=false;
  }catch(e){pack=null;$('loadState').textContent=e.message;$('loadState').classList.add('error');}
}
function validateSession(s){
  const identity= s?.schema===1&&s.package_fingerprint===pack.fingerprint&&s.mode===session.mode&&s.labeler===session.labeler;
  if(!identity)throw Error('Bản sao không thuộc đúng người, chế độ hoặc gói ảnh của phiên này.');
  const validIDs=new Set(items.map(x=>x.crop_id));
  if(!s.labels||typeof s.labels!=='object'||Array.isArray(s.labels)||!Array.isArray(s.history))throw Error('Bản sao tiến độ không đúng định dạng.');
  for(const [cid,row] of Object.entries(s.labels)){
    if(!validIDs.has(cid)||!row||typeof row!=='object'||row.label&&!LABELS.includes(row.label)||row.note!==undefined&&typeof row.note!=='string'||row.review!==undefined&&typeof row.review!=='boolean')throw Error('Bản sao chứa crop hoặc nhãn không hợp lệ.');
  }
  if(s.locked&&(items.some(x=>!LABELS.includes(s.labels[x.crop_id]?.label))||items.some(x=>s.labels[x.crop_id]?.review)))throw Error('Bản sao khóa chưa đủ nhãn hoặc còn dấu xem lại.');
  return s;
}
function start(){
  const who=$('labeler').value.trim(),mode=$('mode').value;
  if(!pack)return;
  if(!who){tell('Nhập tên người thực sự gán nhãn.',true);$('labeler').focus();return;}
  if(who.length>80){tell('Tên người gán quá dài.',true);return;}
  const exposure={};for(const el of document.querySelectorAll('[data-exposure]')){
    if(!el.value){tell('Ghi mức tiếp xúc cho cả 5 mục; không nhớ thì chọn “Không nhớ”.',true);el.focus();return;}
    exposure[el.dataset.exposure]=el.value;
  }
  items=mode==='subset'?pack.items.filter(x=>x.agreement_subset):pack.items;
  key='cs331_label_v1:'+pack.fingerprint+':'+mode+':'+encodeURIComponent(who);
  session={schema:1,app_version:'1.1',package_fingerprint:pack.fingerprint,manifest_sha256:pack.manifest_sha256,labeler:who,mode,
    exposure,created_at:now(),updated_at:now(),labels:{},history:[],locked:false};
  let restored=false,old=null;
  try{old=localStorage.getItem(key);}catch(e){saveOK=false;}
  if(old){
    try{session=validateSession(JSON.parse(old));restored=true;}
    catch(e){tell('Không đọc được tiến độ đã lưu. Hãy khôi phục từ bản sao JSON; chưa ghi đè dữ liệu cũ.',true);session=null;return;}
    if(!session.locked&&JSON.stringify(session.exposure)!==JSON.stringify(exposure)){
      session.history.push({action:'exposure_update',before:session.exposure,after:exposure,at:now()});session.exposure=exposure;
    }
  }
  index=Math.max(0,items.findIndex(x=>x.crop_id===session.cursor));undoStack=[];filter='all';$('filter').value='all';
  $('setup').hidden=true;$('workspace').hidden=false;$('sessionControls').hidden=false;
  render();tell(restored?'Đã khôi phục đúng phiên của bạn.':'Bắt đầu từ ô cắt. Không cần đoán nếu thiếu căn cứ.');
  window.scrollTo(0,0);
  persist();
}
function backup(){
  if(!session||demo)return;
  download(`tien_do_${session.mode}_${session.labeler.replace(/[^\p{L}\p{N}_-]/gu,'_')}_${new Date().toISOString().replace(/[:.]/g,'-')}.json`,JSON.stringify(session,null,2));
  savedBackup=true;tell('Đã tải bản sao tiến độ. Đây chưa phải CSV nộp chính thức.');
}
async function importBackup(file){
  if(!file||!session||demo||session.locked)return;
  try{
    const incoming=validateSession(JSON.parse(await file.text()));
    if(!confirm('Thay tiến độ đang mở bằng bản sao này? Chỉ nhập bản sao do chính bạn tạo.'))return;
    session=incoming;index=Math.max(0,items.findIndex(x=>x.crop_id===session.cursor));undoStack=[];persist();render();tell('Đã khôi phục bản sao.');
  }catch(e){tell(e.message,true);}
}
function csvText(){
  return 'crop_id,label,note,labeler\n'+items.map(it=>{
    const row=session.labels[it.crop_id];return [it.crop_id,row.label,row.note||'',session.labeler].map(escapeCSV).join(',');
  }).join('\n')+'\n';
}
async function finish(){
  if(!canEdit()||demo||countDone()!==items.length||countReview())return;
  $('confirmWho').textContent=session.labeler;$('confirmCount').textContent=items.length;
  $('confirmExport').showModal();
}
async function lockAndExport(){
  $('confirmExport').close();
  if(!canEdit()||countDone()!==items.length||countReview())return;
  busy=true;
  try{
    const csv=csvText();session.csv_sha256=await digest(encoder.encode(csv));session.locked=true;session.locked_at=now();
    persist();render();download(session.mode==='subset'?'labels_subset.csv':'labels.csv',csv,'text/csv;charset=utf-8');
    tell('Đã khóa phiên và tải CSV. Tải thêm phiếu nộp để lưu dấu vết.');
  }catch(e){tell('Chưa xuất được CSV: '+e.message,true);}
  finally{busy=false;}
}
function receipt(){
  if(!session?.locked)return;
  const record={schema:1,labeler:session.labeler,mode:session.mode,n_crops:items.length,locked_at:session.locked_at,
    csv_name:session.mode==='subset'?'labels_subset.csv':'labels.csv',csv_sha256:session.csv_sha256,
    package_fingerprint:session.package_fingerprint,manifest_sha256:session.manifest_sha256,exposure:session.exposure,
    note:'Human-entered labels. App lock records local submission intent; team must preserve the received CSV and commit its hash.'};
  download(session.mode==='subset'?'phieu_nop_TRI.json':'phieu_nop_TRIEU.json',JSON.stringify(record,null,2));
}
function showDemo(){
  if(session&&!confirm('Chuyển sang minh họa? Tải bản sao tiến độ thật trước nếu cần.'))return;
  demo=true;urls.forEach(u=>URL.revokeObjectURL(u));urls=[];
  const svg=(variant)=>`<svg xmlns="http://www.w3.org/2000/svg" width="420" height="310" viewBox="0 0 420 310"><rect width="420" height="310" fill="#eae7df"/><text x="210" y="32" text-anchor="middle" font-size="16" font-family="sans-serif" fill="#5b625c">MINH HỌA THAO TÁC · KHÔNG PHẢI DỮ LIỆU</text><rect x="80" y="65" width="260" height="200" rx="12" fill="#faf9f5"/>${variant===0?'<circle cx="210" cy="165" r="65" fill="#578a74"/>':variant===1?'<rect x="145" y="100" width="130" height="130" rx="12" fill="#6789a0"/>':variant===2?'<circle cx="165" cy="165" r="45" fill="#578a74"/><circle cx="260" cy="165" r="45" fill="#be8d58"/>':'<circle cx="210" cy="165" r="14" fill="#a2aaa4"/>'}</svg>`;
  const all=Array.from({length:4},(_,i)=>({crop_id:'demo_'+(i+1),prompt:'hình tròn (minh họa)',crop:'a'+i,zoom:'a'+i,full:'a'+i,crop_size:[420,310],agreement_subset:false}));
  const imageURLs={};all.forEach((it,i)=>{const u=URL.createObjectURL(new Blob([svg(i)],{type:'image/svg+xml'}));urls.push(u);imageURLs[it.crop]=u;});
  pack={items:all,urls:imageURLs,fingerprint:'demo'};items=all;index=0;filter='all';$('filter').value='all';
  session={schema:1,labeler:'Thử thao tác',mode:'full',labels:{},history:[],locked:false,exposure:{}};undoStack=[];
  $('setup').hidden=true;$('workspace').hidden=false;$('sessionControls').hidden=false;render();persist();tell('Dùng 1–4, Z, ←/→ và dấu xem lại. Minh họa này không xuất nhãn nghiên cứu.');
}
function useBundled(){
  if(typeof BUNDLED==='undefined'){$('loadState').textContent='Chọn thư mục đã giải nén từ gói ZIP của Trí.';return;}
  validateItems(BUNDLED.items);
  const imageURLs={};BUNDLED.items.forEach(it=>[it.crop,it.zoom,it.full].forEach(n=>imageURLs[n]='goi_198_crop/'+n));
  pack={items:BUNDLED.items,urls:imageURLs,fingerprint:BUNDLED.fingerprint,manifest_sha256:BUNDLED.manifest_sha256};
  demo=false;$('loadState').textContent='Sẵn sàng · 198 crop · 40 crop đối chiếu cố định';$('loadState').classList.remove('error');$('start').disabled=false;
}
$('folder').addEventListener('change',e=>loadFolder(Array.from(e.target.files)));
$('start').onclick=start;$('demo').onclick=showDemo;
$('nextSetup').onclick=()=>setupStep(2);$('backSetup').onclick=()=>setupStep(1);
$('labeler').addEventListener('keydown',e=>{if(e.key==='Enter'){e.preventDefault();setupStep(2);}});
$('mode').onchange=()=>{$('modeHint').textContent=$('mode').value==='subset'?'40 crop đã chọn cố định. Gán độc lập với Triệu.':'4 lượt gợi ý: 50 · 50 · 50 · 48 crop.';};
$('changeSession').onclick=()=>{if(session&&!session.locked&&!confirm('Tiến độ đã tự lưu; hãy tải bản sao nếu cần. Trở về màn hình chọn phiên?'))return;$('setup').hidden=false;$('workspace').hidden=true;$('sessionControls').hidden=true;session=null;pack=null;demo=false;$('start').disabled=true;$('folder').value='';useBundled();setupStep(1);};
document.querySelectorAll('[data-label]').forEach(b=>b.onclick=()=>choose(b.dataset.label));
document.querySelectorAll('[data-view]').forEach(b=>b.onclick=()=>setView(b.dataset.view));
$('prev').onclick=()=>move(-1);$('next').onclick=()=>move(1);$('nextEmpty').onclick=nextEmpty;$('undo').onclick=undo;$('review').onclick=toggleReview;
$('filter').onchange=e=>{filter=e.target.value;const i=items.findIndex(isAllowed);if(i>=0)index=i;render();if(i<0)tell('Không có crop trong nhóm lọc này.');};
$('jump').onchange=e=>{const n=Number(e.target.value);if(Number.isInteger(n)&&n>=1&&n<=items.length){index=n-1;filter='all';$('filter').value='all';render();}};
$('note').oninput=e=>{if(!canEdit())return;const cid=current().crop_id;session.labels[cid]={...(session.labels[cid]||{}),note:e.target.value};persist();};
$('backup').onclick=backup;$('restore').onclick=()=>$('backupFile').click();$('backupFile').onchange=e=>{importBackup(e.target.files[0]);e.target.value='';};
$('finish').onclick=finish;$('confirmYes').onclick=lockAndExport;$('confirmNo').onclick=()=>$('confirmExport').close();
$('csvAgain').onclick=()=>{if(session?.locked)download(session.mode==='subset'?'labels_subset.csv':'labels.csv',csvText(),'text/csv;charset=utf-8');};$('receipt').onclick=receipt;
$('help').onclick=()=>$('helpDialog').showModal();$('closeHelp').onclick=()=>$('helpDialog').close();
document.querySelectorAll('.imageFrame').forEach(frame=>frame.onclick=()=>{if(!session)return;const img=frame.querySelector('img');$('largeImage').src=img.src;$('largeTitle').textContent=img.alt;$('imageDialog').showModal();});
$('closeImage').onclick=()=>$('imageDialog').close();
document.addEventListener('keydown',e=>{
  if(!session||e.repeat||e.ctrlKey||e.metaKey||e.altKey||document.querySelector('dialog[open]')||['INPUT','TEXTAREA','SELECT'].includes(e.target.tagName))return;
  if(['1','2','3','4'].includes(e.key)){e.preventDefault();choose(LABELS[Number(e.key)-1]);}
  else if(e.key==='ArrowLeft'){e.preventDefault();move(-1);}else if(e.key==='ArrowRight'){e.preventDefault();move(1);}
  else if(e.key.toLowerCase()==='z'){e.preventDefault();undo();}else if(e.key.toLowerCase()==='r'){e.preventDefault();toggleReview();}
  else if(e.key.toLowerCase()==='u'){e.preventDefault();nextEmpty();}
  else if(e.key==='?'){e.preventDefault();$('helpDialog').showModal();}
});
window.addEventListener('beforeunload',e=>{if(session&&!demo&&!session.locked&&!saveOK&&!savedBackup){e.preventDefault();e.returnValue='';}});
useBundled();
