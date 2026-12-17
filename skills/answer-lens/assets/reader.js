const all = (s, root=document) => Array.from(root.querySelectorAll(s))
const prefs = document.querySelector('.prefs')
const settings = all('.prefs select')
const mentions = all('.term')
function explain(){
  const levels = new Map(settings.map(s=>['#'+s.dataset.id,s.value]))
  for(const part of all('.adaptive')){
    const skip=levels.get('#'+part.dataset.id)==='known'
    part.firstElementChild.hidden=skip
    part.lastElementChild.hidden=!skip
  }
  const seen = new Set()
  for(const a of mentions){
    const level=levels.get(a.hash)
    a.classList.toggle('familiar',level==='known')
    const show=level==='explain' && !seen.has(a.hash) && a.getClientRects().length>0
    a.nextElementSibling.hidden=!show
    if(show) seen.add(a.hash)
  }
}
if(prefs){
  prefs.addEventListener('change',explain)
  for(const d of all('details')) d.addEventListener('toggle',explain)
  prefs.querySelector('button').addEventListener('click',()=>{
    const levels=Object.fromEntries(settings.filter(s=>s.value!=='lookup').map(s=>[
      document.getElementById(s.dataset.id).firstElementChild.textContent,s.value]))
    const data=JSON.stringify({scope:prefs.dataset.scope,levels},null,2)
    const url=URL.createObjectURL(new Blob([data],{type:'application/json'}))
    const link=document.createElement('a')
    link.href=url
    link.download='answer-lens.json'
    link.click()
    setTimeout(()=>URL.revokeObjectURL(url),30000)
  })
}
function choose(group, action) {
  group.forEach((b,i)=>b.addEventListener('click', ()=>{
    group.forEach(x=>x.setAttribute('aria-pressed',String(x===b)))
    action(i)
    explain()
  }))
}
for (const f of all('figure')) {
  const panels = all('.view',f)
  const show = index=>panels.forEach((p,i)=>p.hidden=i!==index)
  choose(all('.switch button',f), show)
  const slider=f.querySelector('.scrub input')
  if(slider){
    const update=()=>{
      const i=Number(slider.value)
      show(i)
      const label=panels[i].querySelector('.fallback').textContent
      slider.setAttribute('aria-valuetext',label)
      f.querySelector('output').textContent=label
      explain()
    }
    slider.addEventListener('input',update)
    update()
  }else show(0)
}
choose(all('.modes button'),i=>{
  const sections = all('article section')
  const current = sections.filter(s=>s.getBoundingClientRect().top<=100).pop()
  document.body.classList.toggle('brief',i===0)
  if(current) current.scrollIntoView()
})
const modal = document.querySelector('dialog')
if(typeof modal.showModal==='function') {
  for (const a of all('.term,.original')) a.addEventListener('click', e=>{
    if(e.ctrlKey || e.metaKey || e.altKey || e.shiftKey) return
    const target = document.querySelector(a.hash)
    e.preventDefault()
    modal.querySelector('h2').textContent=target.firstElementChild.textContent
    modal.querySelector('.verbatim').textContent=target.lastElementChild.textContent
    modal.querySelector('label')?.remove()
    const field=settings.find(s=>'#'+s.dataset.id===a.hash)
    if(field){
      const label=field.parentElement.cloneNode(true)
      const select=label.querySelector('select')
      select.value=field.value
      select.addEventListener('change',()=>{
        field.value=select.value
        explain()
      })
      modal.append(label)
    }
    modal.showModal()
    modal.scrollTop=0
  })
  modal.addEventListener('click',e=>{
    const r=modal.getBoundingClientRect()
    if(e.clientX<r.left || e.clientX>r.right || e.clientY<r.top || e.clientY>r.bottom) modal.close()
  })
}
document.body.classList.add('ready')
explain()
const route = all('nav a')
function locate(){
  const active = route.filter(a=>document.querySelector(a.hash).getBoundingClientRect().top<innerHeight*.36).pop() || route[0]
  route.forEach(a=>a===active?a.setAttribute('aria-current','location'):a.removeAttribute('aria-current'))
}
addEventListener('scroll',locate,{passive:true})
addEventListener('resize',locate)
locate()
