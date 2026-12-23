(()=>{
  const pages=all('.lensPage')
  const index=all('.atlas a')
  const menus=all('.barline details')
  const title=document.title
  function closeMenus(except){
    for(const menu of menus) if(menu!==except)menu.open=false
  }
  for(const menu of menus)menu.addEventListener('toggle',()=>{if(menu.open)closeMenus(menu)})
  document.addEventListener('click',e=>{
    if(!e.target.closest('.barline details') || e.target.closest('.atlas a'))closeMenus()
  })
  document.addEventListener('keydown',e=>{
    if(e.key==='Escape'){
      const active=menus.find(x=>x.open)
      if(active){closeMenus();active.querySelector('summary').focus()}
    }
  })
  function visit(initial){
    const target=document.getElementById(location.hash.slice(1))
    const page=target?.closest('.lensPage') || pages[0]
    if(modal.open)modal.close()
    closeMenus()
    for(const p of pages)p.hidden=p!==page
    for(const a of index){
      if(a.hash==='#'+page.id)a.setAttribute('aria-current','page')
      else a.removeAttribute('aria-current')
    }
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
