// Local, presentation-only components shared by the four offline mockups.
const paths = {
  camera:'M4 7h3l2-3h6l2 3h3a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2V9a2 2 0 0 1 2-2Z M16 13a4 4 0 1 1-8 0 4 4 0 1 1 8 0 M18.5 10h.1',
  album:'M6 3h12a3 3 0 0 1 3 3v12a3 3 0 0 1-3 3H6a3 3 0 0 1-3-3V6a3 3 0 0 1 3-3Z M3 17l5-5 4 4 4-5 5 5 M16 7.7a1.5 1.5 0 1 1-3 0 1.5 1.5 0 1 1 3 0',
  home:'M3 10 12 2.6 21 10v9a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z M9.5 16h5',
  grid:'M4.5 3h4A1.5 1.5 0 0 1 10 4.5v4A1.5 1.5 0 0 1 8.5 10h-4A1.5 1.5 0 0 1 3 8.5v-4A1.5 1.5 0 0 1 4.5 3Z M15.5 3h4A1.5 1.5 0 0 1 21 4.5v4a1.5 1.5 0 0 1-1.5 1.5h-4A1.5 1.5 0 0 1 14 8.5v-4A1.5 1.5 0 0 1 15.5 3Z M4.5 14h4a1.5 1.5 0 0 1 1.5 1.5v4A1.5 1.5 0 0 1 8.5 21h-4A1.5 1.5 0 0 1 3 19.5v-4A1.5 1.5 0 0 1 4.5 14Z M15.5 14h4a1.5 1.5 0 0 1 1.5 1.5v4a1.5 1.5 0 0 1-1.5 1.5h-4a1.5 1.5 0 0 1-1.5-1.5v-4a1.5 1.5 0 0 1 1.5-1.5Z',
  chat:'M21.5 11.5a9.5 9 0 0 1-9.5 9 11 11 0 0 1-4.5-1L3 21l1-4.8a9.5 9 0 1 1 17.5-4.7Z M8 12h.1m3.9 0h.1m3.9 0h.1',
  paper:'M12 3H6a2 2 0 0 0-2 2V19a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2v-7 M10 14l1-4 8-8 3 3-8 8-4 1Z M9 17h6',
  people:'M14 8a4 4 0 1 1-8 0 4 4 0 1 1 8 0Z M2 20c0-8 15-8 15 0 M17 4q6 4 0 8 M18 15q4 1 4 5',
  me:'M17 7.5a5 5 0 1 1-10 0 5 5 0 1 1 10 0Z M3.5 21c0-9 17-9 17 0Z',
  search:'M17 10a7 7 0 1 1-14 0 7 7 0 1 1 14 0Z M15 15l6 6',
  right:'m9 5 7 7-7 7',back:'m15 4-8 8 8 8',arrow:'M4 12h16m-7-7 7 7-7 7',
  check:'m4 12 5 5L20 6',again:'M4 10a8 8 0 1 1 1 6M4 4v6h6',
  math:'M3 2.5 21 21H3ZM7 13v4h4Z M8 19v2m5-2v2m4-2v2',
  chinese:'M12 6Q7 3 2 5v14q5-2 10 1 5-3 10-1V5q-5-2-10 1v14 M6 9l2 .4M16 9.4l2-.4',
  english:'M1.5 18 7 5l5.5 13m-9-4h7M16 11q6-2 6 2v5m0-4q-8-.5-6 3 2 3 6-1',
  physics:'M14 14C4 24-4 16 8 8c10-8 20-6 6 6Z M10 14C0 2 7 0 16 8c12 11 4 16-6 6Z M12 11.5v.3',
  chemistry:'M8 3h8m-6 0v7l-6 9q-1 2 2 2h12q3 0 2-2l-6-9V3 M7 15q2-2 5 0t5 0',
  biology:'M20 3C14 7 1 2 5 17c13 6 16-5 15-14Z M3 21l12-11M9 15v-4',
  history:'M3 11a9 9 0 1 1 2 7 M3 5v6h6 M12 7v5l3 2',
  save:'M5 21V5q0-2 2-2h10q2 0 2 2v16l-7-5Z',
  lamp:'M8.5 17c0-4-3.5-4-3.5-9a7 7 0 1 1 14 0c0 5-3.5 5-3.5 9ZM10 21h4M12 17v-6l-2-2m2 2 2-2',
  star:'M12 2Q13 11 22 12 13 13 12 22 11 13 2 12 11 11 12 2Z',
  sort:'M8 20V4L4 8m12-4v16l4-4',
  book:'M19 17H7a2 2 0 1 0 0 4h12V3H7a2 2 0 0 0-2 2v14M9 3v14m3-9h4'
}
function icon(name,cls='') {
  return `<svg class="icon ${cls}" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="${paths[name]}"/></svg>`
}
const variant=document.body.dataset.version
const brand=`<div class="brand"><span class="mark"><svg viewBox="0 0 32 32" fill="currentColor">
  <path d="M2 7Q9 5 15 10v17Q10 23 2 23Z M17 10Q23 5 30 7v16Q22 23 17 27Z"/>
  <path d="m10 15 5 5L26 9" fill="none" stroke="var(--accent)" stroke-width="3.2" stroke-linejoin="round"/>
</svg></span>智卷错题通</div>`
const status=`<div class="status">${variant==='C'?'21:41':'9:41'}<svg width="69" height="14" viewBox="0 0 69 14" fill="currentColor">
  <path d="M0 9h3v4H0zM4.5 7h3v6h-3zM9 4h3v9H9zM13.5 1h3v12h-3zM21 4q9-8 18 0l-1.8 2Q30 0 23 6zM24 7q6-5 12 0l-2 2q-4-3-8 0zM27 10q3-3 6 0l-3 3z"/>
  <rect x="44" y="1.5" width="22" height="11" rx="3" stroke="currentColor" opacity=".5" fill="none"/>
  <rect x="45.5" y="3" width="19" height="8" rx="1.7"/><path d="M67.5 5v4q3-2 0-4" opacity=".6"/>
</svg></div>`
const subjects=[
  ['数学',42,'math','#1667C5','#E4F0FF'],['语文',28,'chinese','#C95235','#FFE9DF'],
  ['英语',24,'english','#6748C7','#EEE8FF'],['物理',16,'physics','#147C78','#DCF6F2'],
  ['化学',12,'chemistry','#A46510','#FFF0CA'],['生物',6,'biology','#357E46','#E3F4DB']
]
const recent=[
  [0,'在直角三角形 ABC 中…','2分钟前','勾股定理'],
  [2,'She has lived here since…','18分钟前','现在完成时'],
  [1,'“会当凌绝顶”的下一句是…','1小时前','古诗文默写'],
  [0,'已知 x + 3 = 8，求 x。','昨天','一元一次方程']
]
function listItem(type,i,content) {
  const [, , ,tone,tint]=subjects[i]
  return `<div class="${type}" style="--tone:${tone};--tint:${tint}">${content}</div>`
}
function recentRows(n) {
  return recent.slice(0,n).map(([i,text,time,topic])=>{
    const [label,,symbol]=subjects[i]
    const lead=variant==='B'?`<span class="stamp">${label[0]}</span>`:`<div class="subject-icon">${icon(symbol,symbol)}</div>`
    return listItem('recent',i,`${lead}<div class="copy"><div class="question">${text}</div><small>${label} · ${topic}</small></div><small>${time}</small>${icon('right','arrow')}`)
  }).join('')
}
function subjectRows() {
  return subjects.map(([label,n,symbol],i)=>{
    const name=`<b>${label}</b>`, amount=`<strong>${n}</strong> 题`
    const symbolBox=`<div class="subject-icon">${icon(symbol,symbol)}</div>`
    const layouts={
      A:`${symbolBox}${name}<div class="meter"><i style="width:${n/42*100}%"></i></div><div>${amount}</div>${icon('right','arrow')}`,
      B:`<small>0${i+1}</small>${icon(symbol)}${name}<div class="dots"></div><div>${amount}</div><i></i>`,
      C:`${icon(symbol)}${name}<div>${amount}</div>`,
      D:`<div>${name}<div>${amount}</div></div>${symbolBox}`
    }
    return listItem('subject',i,layouts[variant])
  }).join('')
}
const triangle=`<svg class="triangle" viewBox="0 0 310 158">
  <path d="M87 20v108h144Z" stroke="currentColor" stroke-width="2" fill="var(--shade)" stroke-linejoin="round"/>
  <path d="M87 115h13v13" stroke="currentColor" fill="none" stroke-width="1.5"/>
  <path d="m87 20 144 108" stroke="var(--edge,var(--accent))" stroke-width="2.8" stroke-linecap="round"/>
  <g fill="currentColor" font-family="Liberation Serif,serif" font-size="17" font-style="italic">
    <text x="71" y="19">A</text><text x="70" y="141">B</text><text x="239" y="141">C</text>
    <text x="68" y="79" font-style="normal">6</text><text x="155" y="149" font-style="normal">8</text>
    <text x="165" y="60" fill="var(--edge,var(--accent))" font-size="21">?</text>
  </g>
</svg>`
const parts={
  brand,triangle,
  search:`<div class="row search">${icon('search')}搜索错题分类</div>`,
  stats:`<div class="stats row"><div><b>128</b><small>总题数</small></div><div><b>6</b><small>分类数</small></div><div><b>3</b><small>今日新增</small></div></div>`,
  subjects:`<div class="subjects">${subjectRows()}</div>`,
  prompt:'<p class="prompt">在直角三角形 ABC 中，∠B = 90°，<br>已知 AB = 6，BC = 8，求 AC 的长。</p>',
  progress:'<div class="between progress"><span>第 <b>3</b> / 10 题</span><span>已掌握 2</span></div>',
  top:`<div class="top between">${icon('back')}<h3>开始练习</h3>${icon('save')}</div>`,
  judge:`<div class="judge"><button>${icon('again')}还不会</button><button>${icon('check')}我会了</button></div>`,
  detail:`<button class="detail">${icon('lamp')}看详细讲解${icon('right')}</button>`,
  track:'<div class="track"><i></i></div>'
}
document.querySelectorAll('[data-slot]').forEach(el=>{
  const key=el.dataset.slot
  el.outerHTML=key==='recent'?recentRows(Number(el.dataset.count)):parts[key]
})
document.querySelectorAll('[data-icon]').forEach(el=>el.outerHTML=icon(el.dataset.icon))
document.querySelectorAll('.screen').forEach((el,page)=>{
  el.insertAdjacentHTML('afterbegin',status)
  const tabs=['首页','分类','对话','组卷','社区','我的'].map((s,i)=>
    `<div class="${page===i?'active':''}">${icon(['home','grid','chat','paper','people','me'][i])}${s}</div>`
  ).join('')
  el.insertAdjacentHTML('beforeend',`<div class="spacer"></div>${page===2?'':`<div class="nav">${tabs}</div>`}<div class="handle"></div>`)
})
const {title,concept,palette,font,sizes}=document.body.dataset
document.querySelector('main').insertAdjacentHTML('afterbegin',`
  <header>
    <div class="row">${brand}<span class="meta">移动端视觉提案</span></div>
    <h1><i>${variant}</i><em></em>${title}</h1>
    <p>${concept}</p><div class="art">${art[variant]}</div>
  </header>`)
document.querySelector('main').insertAdjacentHTML('beforeend',`
  <div class="captions">${['拍照录题','错题分类','开始练习'].map((s,i)=>`<div class="center"><i>0${i+1}</i><span></span>${s}</div>`).join('')}</div>
  <footer><div class="palette">${palette.split(' ').map(c=>`<div><span style="background:${c}"></span>${c}</div>`).join('')}</div>
  <div class="sample"><b>智 Aa</b><div><b>${font}</b><small>${sizes}</small></div></div></footer>`)
