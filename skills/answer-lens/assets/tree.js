(()=>{
  const pages=all('.lensPage')
  const panel=document.querySelector('.atlas')
  const path=document.querySelector('.folderPath')
  const toggle=document.querySelector('.folderToggle')
  const title=document.title
  const zh=document.documentElement.lang.startsWith('zh')
  const folder='<path d="M2 6a2 2 0 0 1 2-2h5l3 3h8a2 2 0 0 1 2 2v9a2 2 0 0 1-2 2H4a2 2 0 0 1-2-2ZM2 10h20"/>'
  const file='<path d="M5 3h9l5 5v13H5zM14 3v6h5M9 13h6M9 17h4"/>'
  const arrow='<path d="m9 5 7 7-7 7"/>'
  const icon=d=>'<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.7" stroke-linejoin="round" stroke-linecap="round">'+d+'</svg>'
  const rows=new Map()
  const root=panel.querySelector('.root')
  const prefix=all('.prefix',panel)
  const parents=li=>{
    const chain=ancestors(li)
    if(!chain.includes(root))chain.unshift(root)
    return chain
  }
  let opener, current

  function ancestors(item){
    const chain=[]
    for(let p=item;p;p=p.parentElement.closest('li'))chain.unshift(p)
    return chain
  }
  function expand(row,open){
    row.children.hidden=!open
    row.arrow.setAttribute('aria-expanded',String(open))
    const note=row.children.previousElementSibling
    if(note?.classList.contains('basis'))note.hidden=!open
  }
  for(const li of all('li',panel)){
    const link=li.firstElementChild
    const children=li.querySelector(':scope > ul')
    const line=document.createElement('div')
    const label=link.dataset.label || link.textContent
    const mark=document.createElement(children?'button':'span')
    mark.innerHTML=icon(children?arrow:'')+icon(children?folder:file)
    const row={link,children,arrow:mark,label}
    rows.set(li,row)
    if(children){
      mark.setAttribute('aria-label',(zh?'展开或折叠 ':'Toggle ')+label)
      const flip=()=>{
        expand(row,children.hidden)
        if(!children.hidden){
          const box=panel.getBoundingClientRect()
          const excess=li.getBoundingClientRect().bottom-box.bottom+8
          const space=line.getBoundingClientRect().top-box.top-8
          panel.scrollTop+=Math.max(0,Math.min(space,excess))
        }
      }
      mark.onclick=flip
      expand(row,false)
    }
    line.className='folderRow'
    line.append(mark,link)
    li.prepend(line)
  }
  function closePanel(){
    panel.hidden=true
    opener?.setAttribute('aria-expanded','false')
    opener=null
  }
  function openAt(button,item){
    const same=opener===button
    closePanel()
    if(same)return
    if(prefs)prefs.open=false
    opener=button
    opener.setAttribute('aria-expanded','true')
    const chain=parents(item)
    for(const [li,row] of rows)if(row.children)expand(row,chain.includes(li))
    panel.hidden=false
    const target=rows.get(item).link
    target.focus({preventScroll:true})
    const delta=target.getBoundingClientRect().top-panel.getBoundingClientRect().top
    panel.scrollTop+=delta-panel.clientHeight/3
  }
  toggle.onclick=()=>openAt(toggle,current)
  function drawPath(page){
    for(const [li,{link}] of rows){
      if(link.hash==='#'+page.id){
        current=li
        link.setAttribute('aria-current','page')
      }else link.removeAttribute('aria-current')
    }
    path.replaceChildren()
    const chain=parents(current)
    for(const li of [...prefix,...chain]){
      const {label,link,children}=rows.get(li) || {label:li.textContent,link:li,children:true}
      const segment=document.createElement('span')
      const back=link.hash && li!==current
      const trigger=document.createElement('button')
      trigger.innerHTML=icon(children?folder:file)
      trigger.setAttribute('aria-expanded','false')
      trigger.setAttribute('aria-controls','atlas')
      trigger.setAttribute('aria-label',(zh?'打开目录 ':'Browse ')+label)
      trigger.onclick=()=>openAt(trigger,rows.has(li)?li:root)
      segment.append(trigger)
      const name=document.createElement('span')
      name.textContent=label
      if(link.dataset.brief)name.dataset.brief=link.dataset.brief
      if(back){
        const parent=document.createElement('a')
        parent.setAttribute('aria-label',label)
        parent.href=link.hash
        parent.append(name)
        segment.append(parent)
      }else{
        trigger.append(name)
        trigger.insertAdjacentHTML('beforeend',icon(arrow))
      }
      if(li===current)segment.setAttribute('aria-current','page')
      segment.title=label
      path.append(segment)
    }
    path.scrollTop=path.scrollHeight
  }
  document.addEventListener('click',e=>{
    if(!e.target.closest('.barline details') && prefs)prefs.open=false
    if(!e.target.closest('.folderBar,.folderToggle') || e.target.closest('a'))closePanel()
  })
  document.addEventListener('focusin',e=>{
    if(!e.target.closest('.folderBar,.folderToggle'))closePanel()
  })
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){
      if(opener){opener.focus();closePanel()}
      else if(prefs?.open){prefs.open=false;prefs.querySelector('summary').focus()}
    }
    if(!panel.contains(e.target) || !['ArrowLeft','ArrowRight'].includes(e.key))return
    e.preventDefault()
    const li=e.target.closest('li')
    const row=rows.get(li)
    const right=e.key==='ArrowRight'
    if(row.children && row.children.hidden===right)expand(row,right)
    else rows.get(right?row.children?.firstElementChild:li.parentElement.closest('li'))?.link.focus()
  })
  function visit(initial){
    const target=document.getElementById(location.hash.slice(1))
    const page=target?.closest('.lensPage') || pages[0]
    if(modal.open)modal.close()
    closePanel()
    if(prefs)prefs.open=false
    for(const p of pages)p.hidden=p!==page
    drawPath(page)
    document.title=page===pages[0]?title:page.querySelector('h2').textContent+' · '+title
    explain()
    if(!initial)page.focus({preventScroll:true})
    if(target && target!==page && page.contains(target))target.scrollIntoView()
    else if(!initial || location.hash)window.scrollTo({top:0,behavior:'instant'})
  }
  addEventListener('hashchange',()=>visit(false))
  if('scrollRestoration' in history)history.scrollRestoration='manual'
  visit(true)
})()
