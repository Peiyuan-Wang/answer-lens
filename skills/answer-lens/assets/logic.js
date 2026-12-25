;(()=>{
  const zh=document.documentElement.lang!=='en'
  for(const port of document.querySelectorAll('.matrixPort')){
    const note=document.createElement('div')
    note.className='matrixHint'
    note.hidden=true
    port.before(note)
    const update=()=>{
      const end=port.scrollWidth-port.clientWidth
      note.hidden=end<=1
      if(note.hidden) return
      const arrow=port.scrollLeft<=1?'→':port.scrollLeft>=end-1?'←':'↔'
      note.textContent=(zh?'横向滚动查看其他列 ':'Scroll horizontally for more columns ')+arrow
    }
    update()
    port.addEventListener('scroll',update,{passive:true})
    if(typeof ResizeObserver==='function'){
      const observer=new ResizeObserver(update)
      observer.observe(port)
      observer.observe(port.querySelector('table'))
    }else window.addEventListener('resize',update)
  }
})()
