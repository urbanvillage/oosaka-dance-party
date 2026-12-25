{
const $=(s,r=document)=>r.querySelector(s),$$=(s,r=document)=>[...r.querySelectorAll(s)];
// 日本時間の今日。終わった日程はここで自動的に隠す
const today=new Date(Date.now()+9*3600e3).toISOString().slice(0,10);
$$('[data-d]').forEach(e=>{if((e.dataset.e||e.dataset.d)<today)e.remove()});
const HOL=new Set(['2027-01-01','2027-01-11','2027-02-11','2027-02-23','2027-03-22','2027-04-29','2027-05-03','2027-05-04','2027-05-05']);
const dow=d=>new Date(d+'T00:00Z').getUTCDay(),off=d=>[0,6].includes(dow(d))||HOL.has(d);
const press=(g,b)=>g.forEach(x=>x.setAttribute('aria-pressed',x===b));
const label=d=>{const[y,m,n]=d.split('-').map(Number);return `${m}月${n}日（${'日月火水木金土'[dow(d)]}）`};

function calendar(root,counts,onPick,big){
  let [y,m]=today.split('-').map(Number),sel='';
  const head=$('.calh span',root),grid=$('.cal',root),[prev,next]=$$('.calh button',root);
  const draw=()=>{
    head.textContent=`${y}年${m}月`;
    const first=new Date(Date.UTC(y,m-1,1)).getUTCDay(),n=new Date(Date.UTC(y,m,0)).getUTCDate();
    let h=[...'日月火水木金土'].map(x=>`<i>${x}</i>`).join('')+'<span style="visibility:hidden"></span>'.repeat(first);
    for(let i=1;i<=n;i++){
      const d=`${y}-${String(m).padStart(2,'0')}-${String(i).padStart(2,'0')}`,c=counts[d]||0,t=d===today?' today':'';
      h+=c?`<button type="button" class="${t}" data-day="${d}" aria-pressed="${d===sel}" aria-label="${label(d)} ${c}件">${i}${big?`<small>${c}件</small>`:''}</button>`:`<span class="${t}" ${big?'style="display:grid;place-items:center"':'style="display:grid;place-items:center"'}>${i}</span>`;
    }
    grid.innerHTML=h;
  };
  prev.onclick=()=>{if(--m<1){m=12;y--}draw()};next.onclick=()=>{if(++m>12){m=1;y++}draw()};
  grid.onclick=e=>{const b=e.target.closest('button');if(b){sel=sel===b.dataset.day?'':b.dataset.day;draw();onPick(sel)}};
  draw();
  return{clear(){sel='';draw()},pick(d){sel=d;[y,m]=d.split('-').map(Number);draw()}};
}
const tally=l=>l.reduce((o,e)=>(o[e.dataset.d]=(o[e.dataset.d]||0)+1,o),{});

// トップページ
if($('#list')){
  const cards=$$('#list .card'),st={area:'all',days:'all',date:'',q:'',max:30};
  const A=$$('#f-area .f'),D=$$('#f-day .f');
  const draw=()=>{
    let n=0;const q=st.q.normalize('NFKC').toLowerCase();
    cards.forEach(c=>{
      const d=c.dataset.d,ok=(st.area==='all'||c.dataset.area===st.area)&&(st.days==='all'||(st.days==='off')===off(d))&&(!st.date||d===st.date)&&(!q||c.textContent.normalize('NFKC').toLowerCase().includes(q));
      if(ok)n++;c.hidden=!ok||n>st.max;
    });
    $('#count').textContent=(st.date?label(st.date)+' ':'')+n+'件';$('#more').hidden=n<=st.max;$('#none').hidden=n>0;$('#clear').hidden=!st.date;
  };
  const reset=()=>{st.max=30;draw()};
  const setArea=v=>{st.area=v;press(A,A.find(b=>b.dataset.v===v));reset()};
  A.forEach(b=>b.onclick=()=>setArea(b.dataset.v));
  D.forEach(b=>b.onclick=()=>{st.days=b.dataset.v;press(D,b);reset()});
  $('#q').oninput=e=>{st.q=e.target.value.trim();reset()};
  $('#more').onclick=()=>{st.max+=30;draw()};
  const cal=calendar($('#mini'),tally(cards),d=>{st.date=d;reset();if(d&&innerWidth<=860)$('#party-list').scrollIntoView()});
  $('#clear').onclick=()=>{st.date='';cal.clear();reset()};
  $$('.areas button').forEach(b=>{$('span',b).textContent=cards.filter(c=>c.dataset.area===b.dataset.v).length+'件';b.onclick=()=>{setArea(b.dataset.v);$('#party-list').scrollIntoView()}});
  draw();
}
// カレンダー
if($('#bigcal')){
  const rows=$$('#day .card'),A=$$('#c-area .f');let area='all',day='',cal;
  const pool=()=>rows.filter(r=>area==='all'||r.dataset.area===area);
  const show=d=>{day=d;let n=0;rows.forEach(r=>{const ok=!!d&&r.dataset.d===d&&(area==='all'||r.dataset.area===area);r.hidden=!ok;if(ok)n++});$('#dayh').textContent=d?`${label(d)}のパーティー ${n}件`:'日付を選ぶと、その日のパーティーが表示されます'};
  const init=()=>{cal=calendar($('#bigcal'),tally(pool()),show,true);if(day)cal.pick(day);show(day)};
  A.forEach(b=>b.onclick=()=>{area=b.dataset.v;press(A,b);init()});
  const f=rows.map(r=>r.dataset.d).sort()[0]||'';day=f;init();
}
// 会場別: 残り件数を数え直し、月で絞り込む
$$('.venue').forEach(v=>{
  const tr=$$('tr[data-d]',v),n=$('.n',v);if(n)n.textContent=tr.length;
  const t=$(`.toc a[href$="#${v.id}"] small`);if(t)t.textContent=tr.length?tr.length+'件':'日程なし';
  const box=$('.months',v);if(!box||!tr.length){if($('table',v)&&!tr.length)$('table',v).outerHTML='<p>現在掲載中の日程はありません。</p>';return}
  const ms=[...new Set(tr.map(r=>r.dataset.d.slice(0,7)))];
  box.innerHTML=ms.map(m=>`<button type="button" class="f" data-m="${m}">${+m.slice(5)}月（${tr.filter(r=>r.dataset.d.startsWith(m)).length}）</button>`).join('');
  const b=$$('.f',box),pick=x=>{press(b,x);tr.forEach(r=>r.hidden=!r.dataset.d.startsWith(x.dataset.m))};
  b.forEach(x=>x.onclick=()=>pick(x));pick(b[0]);
});
// 教室・サークル
if($('#studios')){const s={a:'all',k:'all',q:''},A=$$('#s-area .f'),K=$$('#s-kind .f'),G=$$('#studios .sg'),nk=t=>t.normalize('NFKC').toLowerCase();
  const draw=()=>{let n=0;G.forEach(g=>{let c=0;$$('tbody tr',g).forEach(e=>{const ok=(s.a==='all'||e.dataset.area===s.a)&&(s.k==='all'||e.dataset.kind===s.k)&&(!s.q||nk($('h2',g).textContent+e.textContent).includes(s.q));e.hidden=!ok;c+=ok});g.hidden=!c;n+=c});$('#s-count').textContent=n+'件';$('#s-none').hidden=n>0};
  A.forEach(b=>b.onclick=()=>{s.a=b.dataset.v;press(A,b);draw()});K.forEach(b=>b.onclick=()=>{s.k=b.dataset.v;press(K,b);draw()});
  $('#s-q').oninput=e=>{s.q=nk(e.target.value.trim());draw()};draw()}
}
