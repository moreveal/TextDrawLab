'use strict';
const $=id=>document.getElementById(id), all=(q,e=document)=>[...e.querySelectorAll(q)];
const esc=s=>String(s??'').replace(/[&<>"']/g,c=>({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'})[c]);
const paths={
 stack:'M3 7l9-5 9 5-9 5z M3 12l9 5 9-5 M3 17l9 5 9-5',
 text:'M4 6V4h16v2 M12 4v16 M8 20h8',image:'M3 4H21V20H3Z M4 17l5-6 4 4 3-3 5 5 M16 8h.1',
 cube:'M12 2l9 5v10l-9 5-9-5V7z M3 7l9 5 9-5 M12 12v10',
 eye:'M2 12Q12 -2 22 12Q12 26 2 12Z M15 12a3 3 0 1 1-6 0 3 3 0 0 1 6 0',
 blind:'M2 3l20 18 M4 8l-2 4q6 8 13 6 M9 5q7-2 13 7l-3 4',
 plus:'M5 12h14M12 5v14',minus:'M5 12h14',x:'M5 5l14 14M19 5L5 19',
 undo:'M9 5L3 11l6 6M3 11h11q7 0 7 8',redo:'M15 5l6 6-6 6M21 11H10q-7 0-7 8',
 folder:'M2 19V5h7l3 3h8v3 M2 19l3-8h17l-3 8z',save:'M4 3h12l4 4v14H4Z M8 3v6h8V3 M8 21v-8h8v8',
 code:'M7 6l-5 6 5 6M17 6l5 6-5 6M14 4l-4 16',down:'M12 2v13m-5-5 5 5 5-5M4 16v5h16v-5',
 help:'M22 12A10 10 0 1 1 2 12a10 10 0 0 1 20 0M9 9a3 3 0 1 1 4 3l-1 1v1M12 17v.2',
 search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0M15 15l6 6',up:'M5 12l7-7 7 7M12 5v15',arrowdown:'M5 12l7 7 7-7M12 19V4',
 copy:'M9 9h12v12H9z M5 15H3V3h12v2',trash:'M3 6h18 M9 6V3h6v3M5 6l1 15h12l1-15 M10 10v7m4-7v7',
 grid:'M3 3h18v18H3z M9 3v18M15 3v18M3 9h18M3 15h18',
 rect:'M7 4h10M4 7v10M7 20h10M20 7v10M2 2h4v4H2zM18 2h4v4h-4zM2 18h4v4H2zM18 18h4v4h-4z',
 pointer:'M4 3l16 8-7 2-3 7z M13 13l7 7',full:'M8 3H3v5M16 3h5v5M3 16v5h5M21 16v5h-5',
 power:'M12 2v10 M6 5a9 9 0 1 0 12 0',file:'M5 2h9l5 5v15H5z M13 2v6h6 M9 13h6M9 17h5',
 left:'M4 5h16 M4 10h10 M4 15h15 M4 20h9',center:'M4 5h16 M7 10h10 M4 15h16 M7 20h10',right:'M4 5h16 M10 10h10 M5 15h15 M11 20h9'};
function icon(k){return '<svg class="i" viewBox="0 0 24 24" aria-hidden="true"><path d="'+paths[k]+'"/></svg>'}
all('[data-icon]').forEach(e=>{if(!e.textContent)e.classList.add('ico');e.insertAdjacentHTML('afterbegin',icon(e.dataset.icon))});
const TOKEN=document.querySelector('meta[name=tdlab]').content, clone=x=>structuredClone(x);
let config,S,sel=0,info=null,png=null,undo=[],redo=[],zoom=0,pan=[0,0],drag=null,grid=false,bounds=false,hover=false,mouseover=[],busy=false,queue=false,rev=0,doneRev=-1,toaster,delay,renderError='';
const types=['Beckett','Aharoni','Bank Gothic','Pricedown','Спрайт','Превью модели'];
const val=(x,n=3)=>Number.isFinite(x)?Number(x.toFixed(n)):'—', num=x=>x.toLocaleString('ru-RU');
const cur=()=>S?.layers[sel], row=()=>info?.layers.find(q=>q.id===sel), action=(id,fn)=>$(id).onclick=fn;
const button=(id,state)=>$(id).classList.toggle('on',!!state);
// Keep explicit Pawn bytes distinct from editable Unicode and literal backslashes.
const editorText=text=>text.replace(/[\\\ue02a\ue040\ue080-\ue0ff]/g,c=>c==='\\'?'\\\\':'\\x'+(c.charCodeAt(0)-0xe000).toString(16).toUpperCase()+';');
const editorValue=text=>text.replace(/\\\\|\\x(2a|40|[89a-f][0-9a-f]);/gi,(_,h)=>h?String.fromCharCode(0xe000+parseInt(h,16)):'\\');
function fontStatus(){
 const f=config.fonts,b=$('fontStatus');
 b.className=f.stock?'stock':f.sanltd?'sanltd':'';
 b.textContent=f.stock?'Шрифт GTA · без кириллицы':f.sanltd?'SanLtd · кириллица':'Свой шрифт · кириллица не проверена';
 b.title=f.txd+'\n'+f.dat+'\nОткрыть сведения о шрифте'
}
function fontHelp(){
 return '<p>Для русских надписей выберите кодировку SanLtd и шрифт SanLtd с таблицей rustext. Путь к текстурам задаётся параметром <code>--font-txd</code>, к метрикам — <code>--font-dat</code>. Для стандартного шрифта GTA доступен транслит.</p>'+
  '<p>В поле текста явные байты Pawn записываются как <code>\\x98;</code>. Для буквального обратного слеша наберите <code>\\\\</code>. Подпись под текстом показывает расшифровку и не изменяет исходные байты.</p>'
}
action('fontStatus',()=>{
 const f=config.fonts;
 modal('Шрифт и кодировка','<p>'+esc($('fontStatus').textContent)+' · '+esc(S.encoding)+'</p><pre>TXD   '+esc(f.txd)+'\nDAT   '+esc(f.dat)+'</pre>'+fontHelp())
});
function toast(msg,ms=3800){$('message').textContent=msg;$('message').hidden=false;clearTimeout(toaster);toaster=setTimeout(()=>$('message').hidden=true,ms)}
function modal(title,html){$('topic').textContent=title;$('content').innerHTML=html;if(!$('modal').open)$('modal').showModal()}
function dismiss(){$('modal').close()}
action('dismiss',dismiss);
async function api(method,body={}){
 const resp=await fetch('/api/'+method,{method:'POST',headers:{'X-TextDraw':TOKEN,'Content-Type':'application/json'},body:JSON.stringify(body)});
 if(!resp.ok){const err=await resp.json();throw Error(err.error||'Ошибка запроса')}
 if(resp.headers.get('content-type').includes('json'))return resp.json();
 const raw=await resp.arrayBuffer(),n=new DataView(raw).getUint32(0,true);
 const meta=JSON.parse(new TextDecoder().decode(new Uint8Array(raw,4,n)));let pos=4+n;
 const images=meta.sizes.map(length=>{const blob=new Blob([raw.slice(pos,pos+length)],{type:'image/png'});pos+=length;return blob});
 return {meta:meta.info,images}
}
function save(data,filename,type='application/json'){const a=document.createElement('a');a.href=URL.createObjectURL(data instanceof Blob?data:new Blob([data],{type}));a.download=filename;a.click();setTimeout(()=>URL.revokeObjectURL(a.href),10000)}
const slug=()=>S.name.replace(/[^\p{L}\p{N}\-_.]+/gu,'-')||'scene';
function remember(){try{localStorage.setItem('tdlab-v2',JSON.stringify({scene:S,sel}))}catch{}}
function step(){undo.push({scene:clone(S),sel});if(undo.length>55)undo.shift();redo=[];historyUI()}
function historyUI(){$('undo').disabled=!undo.length;$('redo').disabled=!redo.length}
function restore(from,to){if(!from.length)return;to.push({scene:clone(S),sel});let old=from.pop();load(old.scene,old.sel);historyUI()}
function change(scene,index){if(S)step();load(clone(scene),index)}
function load(scene,index){
 S=scene;sel=index??S.layers.findIndex(l=>l.text==='OCEAN'||l.text==='Normal'||l.font===5);
 if(sel<0||!cur())sel=S.layers.length?Math.max(0,S.layers.findIndex(l=>l.font<4)):0;
 $('scene').value=config.scenes.findIndex(t=>t.scene.name===S.name);
 if($('scene').selectedIndex<0)$('scene').value='-1';$('customScene').textContent=S.name;
 $('clear').value='#'+S.clear.slice(0,6);$('encoding').value=S.encoding;
 $('find').value='';mouseover=[];zoom=0;pan=[0,0];info=null;renderError='';sizeUI();list();props();changed(0);historyUI()
}
function list(){
 const q=$('find').value.toLowerCase();$('count').textContent=S.layers.length;
 $('layers').innerHTML=S.layers.map((d,i)=>{
 if(q&&!(d.name+' '+editorText(d.text)+' '+i).toLowerCase().includes(q))return '';
 return '<div class="layer '+(d.visible?'':'off ')+(i===sel?'active':'')+'" data-index="'+i+'" draggable="true" title="'+esc(editorText(d.text))+'"><small>'+i+'</small>'+icon(d.font===5?'cube':d.font===4?'image':'text')+'<span>'+esc(d.name)+'</span><button class="ico toggle" title="Видимость">'+icon(d.visible?'eye':'blind')+'</button></div>'
 }).join('')||'<div class="empty">'+(q?'Совпадений нет':'Добавьте первый слой кнопкой +')+'</div>';
 $('earlier').disabled=sel===0;$('later').disabled=sel>=S.layers.length-1;
 $('remove').disabled=$('copy').disabled=!cur();
}
function choose(i,reveal=false){if(!S.layers[i])return;sel=i;const p=$('layers').scrollTop;list();$('layers').scrollTop=p;props();measures();overlay();if(reveal)document.querySelector('.layer.active')?.scrollIntoView({block:'nearest'});remember()}
function move(i,j){if(i===j||!S.layers[j])return;step();S.layers.splice(j,0,...S.layers.splice(i,1));choose(j,true);changed()}
$('layers').onclick=e=>{const el=e.target.closest('.layer');if(!el)return;let i=+el.dataset.index;if(e.target.closest('.toggle')){step();S.layers[i].visible=!S.layers[i].visible;list();changed()}else choose(i)};
$('layers').ondragstart=e=>e.dataTransfer.setData('index',e.target.closest('.layer').dataset.index);
$('layers').ondragover=e=>{if(e.dataTransfer.types.includes('index')){e.preventDefault();all('.drop').forEach(l=>l.classList.remove('drop'));e.target.closest('.layer')?.classList.add('drop')}};
$('layers').ondragend=()=>all('.drop').forEach(l=>l.classList.remove('drop'));
$('layers').ondrop=e=>{let src=e.dataTransfer.getData('index'),dest=e.target.closest('.layer');if(src&&dest){e.preventDefault();move(+src,+dest.dataset.index)}};
$('find').oninput=list;
action('undo',()=>restore(undo,redo));action('redo',()=>restore(redo,undo));
action('earlier',()=>move(sel,sel-1));action('later',()=>move(sel,sel+1));
action('remove',()=>{if(!cur())return;step();S.layers.splice(sel,1);sel=Math.max(0,Math.min(sel,S.layers.length-1));list();props();changed()});
action('copy',()=>{if(!cur()||S.layers.length>=2304)return;step();let d=clone(cur());d.name+=' · копия';d.y+=8;S.layers.splice(sel+1,0,d);choose(sel+1,true);changed()});
action('add',()=>{modal('Новый слой','<div class="row">'+['Текст','Спрайт','Модель'].map((l,i)=>'<button data-add="'+[1,4,5][i]+'">'+icon(['text','image','cube'][i])+l+'</button>').join('')+'</div><p>Модели строятся локально. Превью 3D приблизительное, соответствие игре не подтверждено.</p>');
 all('[data-add]').forEach(b=>b.onclick=()=>{dismiss();if(S.layers.length>=2304)return toast('Пул TextDraw заполнен');step();let d=clone(config.defaults),font=+b.dataset.add;Object.assign(d,{name:types[font]+' '+S.layers.length,font,text:font===4?'LD_SPAC:white':font===5?'_':'San Andreas',letter:[.5,2],align:2,size:font===1?[30,280]:[120,120],x:font===1?320:260,y:font===1?210:164,rotation:[-12,0,-34]});S.layers.push(d);$('find').value='';choose(S.layers.length-1,true);changed()})});
action('empty',()=>change({...S,name:'Новая сцена',layers:[],encoding:config.defaultEncoding}));
$('scene').onchange=e=>{const it=config.scenes[+e.target.value];if(it)change(it.scene)};
const resolutions=['640x448','640x480','800x600','1024x768','1280x720','1280x800','1280x1024','1366x768','1440x900','1600x900','1920x1080','1920x1200','2560x1080','2560x1440','3440x1440','3840x2160','1080x1920'];
function sizeUI(){const size=S.width+'x'+S.height;$('res').innerHTML=[...new Set([...resolutions,size])].map(r=>'<option value="'+r+'">'+r.replace('x',' × ')+'</option>').join('')+'<option value="custom">Свой размер…</option>';$('res').value=size}
function resize(w,h){if(!Number.isInteger(w)||!Number.isInteger(h)||w<64||h<64||w>7680||h>4320||w*h>16777216)return toast('Недопустимый размер кадра');step();S.width=w;S.height=h;sizeUI();zoom=0;pan=[0,0];changed(0)}
$('res').onchange=e=>{if(e.target.value!=='custom')return resize(...e.target.value.split('x').map(Number));sizeUI();modal('Размер кадра','<div class="pair"><input id="cw" type="number" value="'+S.width+'"><input id="ch" type="number" value="'+S.height+'"></div><button class="primary" id="apply">Применить</button>');action('apply',()=>{dismiss();resize(+$('cw').value,+$('ch').value)})};
$('encoding').onchange=e=>{step();S.encoding=e.target.value;changed()};$('clear').onfocus=step;$('clear').oninput=e=>{S.clear=e.target.value.slice(1).toUpperCase()+'FF';changed()};
const get=k=>k.split('.').reduce((v,key)=>v[key],cur());
function put(k,v){const [key,index]=k.split('.');if(index===undefined)cur()[key]=v;else cur()[key][+index]=v}
function field(key,title,step=1,min=-100000,max=100000){
 return '<div class="field"><span data-drag="'+key+'" title="Потяните по горизонтали">'+title+'</span><input type="number" aria-label="'+key+'" data-k="'+key+'" value="'+get(key)+'" step="'+step+'" min="'+min+'" max="'+max+'"></div>'
}
const pair=(...html)=>'<div class="pair">'+html.join('')+'</div>';
const line=(label,content='')=>'<div class="row"><span class="label">'+label+'</span>'+content+'</div>';
const toggle=(key,caption)=>'<label class="row">'+caption+'<input data-k="'+key+'" type="checkbox" '+(get(key)?'checked':'')+'></label>';
const tint=(k,label)=>line(label,'<div class="tint"><input type="color" data-color="'+k+'" value="#'+get(k).slice(0,6)+'"><span>#</span><input type="text" maxlength="10" aria-label="'+k+'" data-rgba="'+k+'" value="'+get(k)+'" title="RRGGBBAA"></div>');
const section=(...parts)=>'<div class="group">'+parts.join('')+'</div>';
const heading=t=>'<h3>'+t+'</h3>';
function props(keep=false){
 const el=$('props'),d=cur(),pos=keep?el.scrollTop:0;
 $('selectedId').textContent=d?'TD '+String(sel).padStart(3,'0'):'';
 if(!d){el.innerHTML='<div class="empty">Выберите слой или создайте новый.</div>';return}
 const text=d.font<4;
 let str='<input class="propname" data-k="name" aria-label="Имя слоя" value="'+esc(d.name)+'" maxlength="128">';
 if(text)str+=line('Текст','<small id="bytes"></small>')+'<textarea id="text" data-k="text" spellcheck="false"></textarea><div id="decoded" class="muted" hidden></div><div class="row tags">'+['~n~','~r~','~g~','~y~','~s~','~h~','~u~'].map(t=>'<button class="tag" data-tag="'+t+'">'+t+'</button>').join('')+'</div>';
 if(d.font===4)str+=line('Словарь и текстура')+'<input data-k="text" aria-label="Текстура" list="spritelist" spellcheck="false" value="'+esc(editorText(d.text))+'">';
 str+=line('Font','<small>'+types[d.font]+'</small>')+'<div class="seg">'+types.map((t,i)=>'<button data-font="'+i+'" title="'+t+'" class="'+(d.font===i?'on':'')+'">'+i+'</button>').join('')+'</div>';
 let html=section(str);
 html+=section(line('Тип', '<select data-k="scope" aria-label="Тип TextDraw"><option value="global"'+(d.scope!=='player'?' selected':'')+'>Глобальный TD</option><option value="player"'+(d.scope==='player'?' selected':'')+'>Персональный PTD</option></select>'));
 html+=section(heading('Положение'),pair(field('x','X',.25),field('y','Y',.25)),text?line('Выравнивание','<div class="seg compact">'+['left','center','right'].map((a,i)=>'<button data-align="'+(i+1)+'" class="'+((d.align||1)===i+1?'on':'')+'" title="'+['Слева','По центру','Справа'][i]+'">'+icon(a)+'</button>').join('')+'</div>'):'');
 if(text)html+=section(heading('Буквы'),line('LetterSize'),pair(field('letter.0','W',.01),field('letter.1','H',.01)),toggle('prop','Proportional'),tint('color','Цвет текста'),pair(field('outline','Контур',1,0,255),field('shadow','Тень',1,0,255)),tint('background','Контур и тень'));
 html+=section(heading(text?'Подложка и выбор':'Геометрия'),line('TextSize'),pair(field('size.0','X',.5),field('size.1','Y',.5)),text?toggle('box','UseBox')+tint('boxColor','Цвет бокса'):tint('color','Цвет спрайта'));
 if(d.font===5)html+=section(heading('Модель'),line('Приближённый рендер 3D'),pair(field('model','ID',1,0,19999),field('zoom','Zoom',.05,.001,100)),line('Вращение, °'),pair(field('rotation.0','X'),field('rotation.1','Y'),field('rotation.2','Z')),line('Цвета автомобиля'),pair(field('vehicle.0','A',1,-1,255),field('vehicle.1','B',1,-1,255)),tint('background','Фон'));
 html+=section(heading('Наведение'),toggle('selectable','Selectable'),toggle('selected','Показать выбранным'),tint('hover','Цвет выбора'));
 el.innerHTML=html;el.scrollTop=pos;if(text)$('text').value=editorText(d.text);
 all('[data-font]',el).forEach(b=>b.onclick=()=>{
  step();const orig=d.font;d.font=+b.dataset.font;
  if(orig<4&&d.font>=4){d.size=[96,96];d.text=d.font===4?'LD_SPAC:white':'_'}
  if(orig>=4&&d.font<4){d.text='San Andreas';d.size=[640,70]}
  if(orig===5&&d.font===4)d.text='LD_SPAC:white';
  if(d.font===5)d.text='_';props(true);list();changed()});
 all('[data-align]',el).forEach(b=>b.onclick=()=>{step();d.align=+b.dataset.align;props(true);changed()});
 all('[data-tag]',el).forEach(b=>b.onclick=()=>{let t=$('text');step();t.setRangeText(b.dataset.tag,t.selectionStart,t.selectionEnd,'end');d.text=editorValue(t.value);t.focus();list();changed()});
 for(let input of all('[data-k],[data-rgba],[data-color]',el)){
  let key=input.dataset.k||input.dataset.rgba||input.dataset.color;
  input.onfocus=()=>{input._started=false};
  input.oninput=()=>{
   let v=input.value;
   if(input.type==='number'){
    if(v===''||!Number.isFinite(+v)||+v<+input.min||+v>+input.max)return;
    v=+v;if(/^(model|shadow|outline|vehicle)/.test(key))v=Math.round(v)
   }else if(input.type==='checkbox')v=input.checked;
   else if(input.dataset.color){v=v.slice(1).toUpperCase()+get(key).slice(-2);el.querySelector('[data-rgba="'+key+'"]').value=v}
   else if(input.dataset.rgba){v=v.toUpperCase().replace(/^(0X|#)/,'');if(!/^[A-F0-9]{6}([A-F0-9]{2})?$/.test(v))return;
    if(v.length===6)v+=get(key).slice(6);el.querySelector('[data-color="'+key+'"]').value='#'+v.slice(0,6)}
   if(!input._started||input.type==='checkbox'){step();input._started=true}
   put(key,key==='text'?editorValue(v):v);if(key==='name'||key==='text')list();changed(d.font===5?240:48)
  };
  input.onblur=()=>{if(input.type==='number'||input.dataset.rgba)input.value=get(key)};
  if(input.type==='number')input.onkeydown=e=>{
   if(e.key==='Enter')input.blur();
   if(['ArrowDown','ArrowUp'].includes(e.key)){e.preventDefault();input.value=val(+input.value+(e.key==='ArrowDown'?-1:1)*+input.step*(e.shiftKey?10:1),6);input.oninput()}
  }
 }
 for(const handle of all('[data-drag]',el))handle.onpointerdown=e=>{
  e.preventDefault();step();const k=handle.dataset.drag,origin=get(k),input=handle.nextElementSibling;
  handle.setPointerCapture(e.pointerId);
  handle.onpointermove=ev=>{const amount=Math.round((ev.clientX-e.clientX)/3)*+input.step*(ev.shiftKey?10:1);
   const v=val(Math.min(+input.max,Math.max(+input.min,origin+amount)),6);put(k,v);input.value=v;changed(d.font===5?220:12)};
  handle.onlostpointercapture=()=>{handle.onpointermove=null}
 };
}
function measures(){
 const d=cur(),r=row(),fmt=(arr,precision=2)=>arr?.map(x=>val(x,precision)).join('  ')||'—';
 const stat=(l,v)=>'<div><span>'+l+'</span><b>'+esc(v)+'</b></div>';
 if($('bytes'))$('bytes').textContent=r?r.bytes+' Б':'';
 if($('decoded')){
  const decoded=$('decoded');
  decoded.hidden=!r?.readable;
  decoded.textContent=r?.readable?'Расшифровка · '+r.readable:''
 }
 $('stats').innerHTML=stat('Якорь, px',fmt(r?.pos))+stat('Зона клика, px',fmt(r?.hit,0))+stat('Геометрия, px',fmt(r?.rect,1))+(r?.preview?stat('Модель в 256²',r.preview.bounds?fmt(r.preview.bounds,0):'Пусто'):stat('Строки',r?.lines.length||'—'));
 let msg='',cls='';
 if(r&&d){
  const preview=r.preview;
  const modelNote=preview?'3D · '+preview.triangles+' треуг. · групп '+preview.materials+(preview.colors?' · цвета '+preview.colors.slice(0,2).join(', '):'')+(preview.touchesEdge?' · модель касается края превью. Увеличьте Zoom для отдаления.':''):'Приближённый рендер модели';
  msg=d.font===5?modelNote:d.font===4?d.text:r.resolved!==(r.readable??d.text)&&r.resolved?'После обработки R5-1 · '+r.resolved:
    d.align===2?'Центр · ширина подложки задаётся вторым аргументом TextSize.':'Координаты в пикселях исходного кадра. Масштаб просмотра не влияет на рендер.';
  if(d.selectable&&(r.hit[0]>=r.hit[2]||r.hit[1]>=r.hit[3]))msg='Инвертированный или пустой RECT не реагирует на наведение.';
 }
 if(info?.warnings?.length){msg=info.warnings.join(' · ');cls='warn'}
 if(renderError){msg=renderError;cls='warn'}
 $('note').textContent=msg;$('note').title=msg;$('note').className=cls;
 $('perf').textContent=info?num(info.quads)+' квадр.  /  '+val(info.totalMs,1)+' мс':'';
}
let bitmap;
function layout(){
 if(!bitmap)return;
 const area=$('workspace'),frame=$('frame'),w=bitmap.width,h=bitmap.height;
 const fit=Math.min((area.clientWidth-48)/w,(area.clientHeight-48)/h);
 const factor=zoom?zoom/window.devicePixelRatio:fit,fw=Math.max(1,w*factor),fh=Math.max(1,h*factor);
 const x=Math.round((area.clientWidth-fw)*.5+pan[0]),y=Math.round((area.clientHeight-fh)*.5+pan[1]);
 Object.assign(frame.style,{width:fw+'px',height:fh+'px',left:x+'px',top:y+'px'});
 $('surface').style.imageRendering=factor*devicePixelRatio>=1?'pixelated':'auto';
 $('scale').textContent=Math.round(factor*devicePixelRatio*100)+'%';button('actual',zoom===1);overlay()
}
function overlay(){
 if(!bitmap)return;
 const cv=$('overlay'),w=bitmap.width,h=bitmap.height,dpr=devicePixelRatio,fw=$('frame').clientWidth,fh=$('frame').clientHeight;
 cv.width=Math.min(6000,Math.round(fw*dpr));cv.height=Math.min(6000,Math.round(fh*dpr));
 const c=cv.getContext('2d'),kx=cv.width/w,ky=cv.height/h;
 c.lineWidth=dpr;c.strokeStyle='#c2d7ea35';
 if(grid){
  for(let i=1;i<20;i++){c.beginPath();c.moveTo(i*cv.width/20,0);c.lineTo(i*cv.width/20,cv.height);c.stroke()}
  for(let i=1;i<14;i++){c.beginPath();c.moveTo(0,i*cv.height/14);c.lineTo(cv.width,i*cv.height/14);c.stroke()}
 }
 const q=row();$('legend').hidden=!bounds||!q;
 if(!bounds||!q)return;
 const rect=(arr,color,dash=[])=>{if(!arr)return;const [x,y,z,t]=arr;c.strokeStyle=color;c.setLineDash(dash);c.strokeRect(x*kx,y*ky,(z-x)*kx,(t-y)*ky)};
 rect(q.rect,'#ff8556');rect(q.hit,'#58d6f1',[6*dpr,4*dpr]);
 if(q.pos){c.fillStyle='#ff8556';c.fillRect(q.pos[0]*kx-4*dpr,q.pos[1]*ky-4*dpr,8*dpr,8*dpr)}
}
function changed(ms=28){
 ++rev;doneRev=-1;png=null;
 clearTimeout(delay);remember();delay=setTimeout(request,ms)
}
function payload(){
 if(!hover||!mouseover.length)return S;
 const scene=clone(S);
 for(const i of mouseover)if(scene.layers[i])scene.layers[i].selected=true;
 return scene
}
async function request(){
 if(busy){queue=true;return}
 clearTimeout(delay);busy=true;const start=rev;
 $('dot').className='wait';$('status').textContent='Рендер D3D9';
 const wait=setTimeout(()=>{$('busy').textContent='Рендер кадра…';$('busy').hidden=false},320);
 try{
  const {meta,images}=await api('render',{scene:payload()});
  if(start!==rev)return;
  const bm=await createImageBitmap(images[0]);
  if(start!==rev){bm.close();return}
  bitmap?.close();bitmap=bm;const c=$('surface');c.width=bm.width;c.height=bm.height;
  c.getContext('2d',{willReadFrequently:true}).drawImage(bm,0,0);
  info=meta;png=images[0];doneRev=rev;renderError='';$('frame').hidden=false;
  layout();measures();$('status').textContent='Direct3D 9'
 }catch(e){
  if(start===rev){
   bitmap?.close();bitmap=null;info=null;png=null;doneRev=-1;
   $('frame').hidden=true;$('legend').hidden=true;$('status').textContent='Ошибка рендера';
   $('coords').textContent='X —   Y —';$('rgb').textContent='';
   renderError=e.message;measures();toast(renderError,8500)
  }
 }finally{
  clearTimeout(wait);$('busy').hidden=true;$('dot').className='';busy=false;
  if(queue){queue=false;request()}
 }
}
function setZoom(next,x=0,y=0){
 if(!bitmap)return;
 const old=$('frame').getBoundingClientRect().width/bitmap.width*devicePixelRatio;
 zoom=next?Math.max(.1,Math.min(next,6,5500/Math.max(bitmap.width,bitmap.height))):0;
 pan=zoom?[x-(x-pan[0])*zoom/old,y-(y-pan[1])*zoom/old]:[0,0];layout()
}
function z(f,x=0,y=0){if(bitmap)setZoom($('frame').getBoundingClientRect().width/bitmap.width*devicePixelRatio*f,x,y)}
action('scale',()=>setZoom(0));action('more',()=>z(1.25));action('less',()=>z(.8));action('actual',()=>setZoom(zoom===1?0:1));
action('grid',()=>{grid=!grid;button('grid',grid);overlay()});
action('bounds',()=>{bounds=!bounds;button('bounds',bounds);overlay()});
action('hover',()=>{hover=!hover;button('hover',hover);mouseover=[];changed();toast(hover?'Режим наведения · активны слои Selectable':'Режим редактирования')});
action('full',async()=>{if(document.fullscreenElement)await document.exitFullscreen();else await $('workspace').requestFullscreen()});
new ResizeObserver(layout).observe($('workspace'));
$('workspace').onwheel=e=>{e.preventDefault();const a=$('workspace').getBoundingClientRect();z(e.deltaY<0?1.12:1/1.12,e.clientX-a.left-a.width/2,e.clientY-a.top-a.height/2)};
function point(e){const a=$('frame').getBoundingClientRect();return [(e.clientX-a.left)*bitmap.width/a.width,(e.clientY-a.top)*bitmap.height/a.height]}
const inside=([x,y],[l,t,r,b])=>x>=l&&x<r&&y>=t&&y<b;
function pick(p){
 let choice=-1,score=1e8;
 for(const r of info.layers){
  if(!r.drawn)continue;
  const d=S.layers[r.id];if(!d)continue;
  if(r.pos){const dist=Math.hypot(p[0]-r.pos[0],p[1]-r.pos[1]);if(dist<10&&dist<score){score=dist;choice=r.id}}
  if(d.font<4)for(const [x,y,n] of r.lines){
   const w=d.letter[0]*S.width/640*23*n,h=d.letter[1]*S.height/448*10;
   if(inside(p,[Math.min(x,x+w),Math.min(y,y+h),Math.max(x,x+w),Math.max(y,y+h)])&&score>20){score=21;choice=r.id}
  }
  if(r.rect){
   const [l,t,a,b]=r.rect,area=Math.abs((a-l)*(b-t));
   if(inside(p,[Math.min(l,a),Math.min(t,b),Math.max(l,a),Math.max(t,b)])&&area+50<=score){score=area+50;choice=r.id}
  }else if(!r.pos&&inside(p,r.hit)&&score>50)choice=r.id
 }
 return choice
}
const area=$('workspace');
area.onpointerdown=e=>{
 if(!bitmap||!info||!S)return;
 const idx=e.target===$('overlay')&&!e.altKey&&e.button===0&&!hover?pick(point(e)):-1;
 if(idx>=0)choose(idx,true);
 drag={p:[e.clientX,e.clientY],orig:idx>=0?[cur().x,cur().y]:[...pan],idx,move:false};
 area.setPointerCapture(e.pointerId)
};
area.onpointermove=e=>{
 if(!bitmap||!info)return;
 let p=point(e).map(Math.floor),[x,y]=p;
 if(x>=0&&y>=0&&x<bitmap.width&&y<bitmap.height){
  const rgb=$('surface').getContext('2d').getImageData(x,y,1,1).data;
  $('rgb').textContent='#'+[...rgb.slice(0,3)].map(v=>v.toString(16).padStart(2,'0')).join('').toUpperCase();
  $('coords').textContent='X '+val(x/bitmap.width*640,2)+'  Y '+val(y/bitmap.height*448,2)+'  ·  '+x+', '+y+' px'
 }else{$('coords').textContent='X —   Y —';$('rgb').textContent=''}
 if(drag){
  const dx=e.clientX-drag.p[0],dy=e.clientY-drag.p[1];
  if(drag.idx<0){pan=[drag.orig[0]+dx,drag.orig[1]+dy];layout();return}
  if(!cur()||(!drag.move&&Math.abs(dx)+Math.abs(dy)<2))return;
  if(!drag.move){step();drag.move=true}
  const a=$('frame').getBoundingClientRect();
  const snap=v=>e.shiftKey?Math.round(v):val(v,5);
  cur().x=snap(drag.orig[0]+dx*640/a.width);cur().y=snap(drag.orig[1]+dy*448/a.height);
  for(const k of ['x','y'])document.querySelector('[data-k="'+k+'"]').value=cur()[k];
  changed(5)
 }else if(hover){
  const ids=info.layers.filter(r=>S.layers[r.id]?.selectable&&r.drawn&&inside(p,r.hit)).map(r=>r.id);
  if(ids.join()!==mouseover.join()){mouseover=ids;changed(8)}
 }
};
area.onlostpointercapture=()=>{drag=null};
area.onpointerleave=()=>{if(hover&&mouseover.length){mouseover=[];changed()}};
document.onkeydown=e=>{
 if($('modal').open||/INPUT|TEXTAREA|SELECT/.test(e.target.tagName))return;
 const k=e.key.toLowerCase(),ctrl=e.ctrlKey||e.metaKey;
 const id=ctrl?{z:e.shiftKey?'redo':'undo',y:'redo',d:'copy',s:'save',o:'load'}[k]:{delete:'remove',g:'grid',b:'bounds',h:'hover',f:'full','0':'scale','1':'actual'}[k];
 if(id){e.preventDefault();$(id).click();return}
 if(cur()&&k.startsWith('arrow')){
  e.preventDefault();if(!e.repeat)step();cur()[/left|right/.test(k)?'x':'y']+=(e.shiftKey?10:e.altKey?.1:1)*(/left|up/.test(k)?-1:1);props(true);changed()
 }
};
action('save',()=>save(JSON.stringify(S,null,2),slug()+'.json'));
action('png',()=>{if(doneRev!==rev||!png)return toast(renderError||'Дождитесь рендера актуального кадра');
 const frame=png,scene=payload(),name=slug();
 modal('Экспорт PNG','<p>Кадр '+scene.width+' × '+scene.height+' px. Сетка и направляющие не попадут в PNG.</p><div class="row"><button id="alpha">Прозрачный фон</button><button class="primary" id="opaque">Сохранить кадр</button></div>');
 action('opaque',()=>{save(frame,name+'.png');dismiss()});
 action('alpha',async()=>{dismiss();let data=await api('render',{scene,transparent:true});save(data.images[0],name+'-alpha.png')})
});
action('trace',async()=>{const out=await api('trace',{scene:payload()});save(JSON.stringify(out),slug()+'-im2d.json')});
action('load',()=>$('importfile').click());
async function openFile(f){
 if(!f)return;
 if(f.size>8000000)throw Error('Максимальный размер файла 8 МБ');
 let text;const bytes=await f.arrayBuffer();
 try{text=new TextDecoder('utf-8',{fatal:true}).decode(bytes)}
 catch{
  // Mirrors source_text(). CP1251 has no character for the SanLtd byte 0x98.
  text=new TextDecoder('windows-1251').decode(bytes).replace(/[\u0098\ufffd]/g,'\ue098')
 }
 await parse(text)
}
async function parse(text){
 const json=text.trimStart().startsWith('{')&&/"layers"\s*:/.test(text);
 const {scene,notes}=await api('parse',json?{scene:JSON.parse(text)}:{source:text,encoding:S.encoding});
 if(!json){scene.width=S.width;scene.height=S.height;scene.clear=S.clear}
 dismiss();change(scene);
 if(notes.length)modal('Предупреждения импорта','<pre>'+esc(notes.join('\n'))+'</pre>')
}
$('importfile').onchange=e=>{openFile(e.target.files[0]);e.target.value=''};
document.ondragover=e=>{if(e.dataTransfer.types.includes('Files'))e.preventDefault()};
document.ondrop=e=>{if(e.dataTransfer.files.length){e.preventDefault();openFile(e.dataTransfer.files[0])}};
action('code',()=>{
 modal('Код Pawn','<div class="row"><button id="mixed">Сохранить типы</button><button id="global">Глобальные</button><button id="player">Персональные</button><select id="pawnApi" aria-label="Pawn API"><option value="openmp">open.mp</option><option value="samp">SA-MP 0.3.7</option></select><span class="spacer"></span><button id="paste">Вставить свой</button></div><textarea id="source" placeholder="TextDrawCreate(…)" spellcheck="false"></textarea><p class="muted" id="pawnNote">Файл UTF-8 · профиль '+esc(S.encoding)+' · прямые вызовы и простые #define. Циклы и функции мода не исполняются.</p><div class="row"><button id="clip">Копировать</button><button id="pwn">Скачать .inc</button><button class="primary" id="read">Импортировать</button></div>');
 let version=0,lastScope="mixed";
 const exportPawn=async scope=>{lastScope=scope;const t=++version;
  for(const name of ["mixed","global","player"])button(name,name===scope);
  try{const res=await api('pawn',{scene:S,scope,player:scope==="player",api:$('pawnApi').value});if(t===version){$('source').value=res.code;$('source').scrollTop=0}}
  catch(e){$('pawnNote').textContent=e.message}
 };
 $('pawnApi').onchange=()=>exportPawn(lastScope);
 for(const scope of ["mixed","global","player"])action(scope,()=>exportPawn(scope));
 action('paste',()=>{version++;$('source').value='';$('source').focus();button('mixed',false);button('global',false);button('player',false)});
 action('clip',async()=>{await navigator.clipboard.writeText($('source').value);$('clip').textContent='Скопировано'});
 action('pwn',()=>save($('source').value,slug()+'.inc','text/plain;charset=UTF-8'));
 action('read',async()=>{try{await parse($('source').value)}catch(e){$('pawnNote').textContent=e.message}});exportPawn("mixed")
});
action('help',()=>modal('TextDraw Lab','<p>Стенд рисует кадр автономно. Для надписей и спрайтов он использует локальные данные SA-MP R5-1 и GTA SA. Direct3D 9 обрабатывает вершины и текстуры. Запуск игры не требуется.</p>'+fontHelp()+'<p>Модели Font 5 строятся локально. 3D-превью приблизительное, точное совпадение с игрой не подтверждено.</p><p>Перетаскивайте объекты на холсте. Для точного выбора используйте список слоёв. Числа меняются перетягиванием подписей. Alt + перетаскивание двигает холст. Колесо меняет масштаб.</p><pre>G   сетка      B   границы     H   наведение\nF   весь экран    0   вписать    1   пиксель в пиксель\nСтрелки   ±1    Shift   ±10    Alt   ±0.1\nCtrl + Z / Y    отменить / вернуть    Ctrl + D    копия\nCtrl + O    открыть      Ctrl + S    сохранить JSON</pre><p>Локальные данные · '+esc(config.path)+'</p>'));
action('close',async()=>{remember();await api('quit');document.body.innerHTML='<div class="empty">Стенд остановлен. Вкладку можно закрыть.</div>'});
window.onunhandledrejection=e=>{toast(e.reason?.message||String(e.reason),8000)};
async function boot(){
 config=await api('init');$('gpu').textContent=config.gpu;fontStatus();
 $('scene').innerHTML=config.scenes.map(({scene:s},i)=>'<option value="'+i+'">'+esc(s.name)+'</option>').join('')+'<option value="-1" id="customScene" hidden></option>';
 $('spritelist').innerHTML=config.sprites.map(k=>'<option value="'+esc(k)+'"></option>').join('');
 let saved;
 try{saved=JSON.parse(localStorage.getItem('tdlab-v2'));if(saved?.scene){let q=await api('parse',{scene:saved.scene});saved.scene=q.scene}}catch{saved=null}
 load(saved?.scene||clone(config.scenes[0].scene),saved?.sel);
 setInterval(()=>{if($('gpu'))api('ping').catch(()=>{$('status').textContent='Стенд остановлен'})},18000)
}
boot();
