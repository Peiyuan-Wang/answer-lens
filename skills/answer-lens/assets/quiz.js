(()=>{
  const form=document.querySelector('.quiz')
  const fields=all('fieldset',form)
  const en=document.documentElement.lang==='en'
  const used=fields.map(()=>false)
  const result=form.querySelector('.result')
  const receipt=form.querySelector('.receipt')
  fields.forEach((f,i)=>{
    const hint=f.querySelector('details')
    hint.addEventListener('toggle',()=>{if(hint.open)used[i]=true})
  })
  form.addEventListener('input',()=>{
    result.textContent=''
    all('.reason',form).forEach(r=>r.hidden=true)
  })
  form.addEventListener('submit',e=>{
    e.preventDefault()
    const chosen=new FormData(form)
    let total=0, solo=0, letters=''
    fields.forEach((f,i)=>{
      const choice=chosen.get('q'+i)
      const ok=choice===f.dataset.answer
      used[i] ||= f.querySelector('details').open
      letters+=choice
      if(ok){total++;if(!used[i])solo++}
      const box=f.querySelector('.reason')
      box.hidden=false
      box.querySelector('b').textContent=(ok?(en?'Correct · ':'答对了 · '):(en?'Review · ':'再想一步 · '))+f.dataset.answer
    })
    const first=receipt.hidden
    if(first){
      receipt.querySelector('code').textContent=[form.dataset.lesson,letters,used.map(Number).join('')].join(' ')
      receipt.hidden=false
    }
    result.textContent=(en?'Correct ':'本次答对 ')+total+' / 3'+(first?
      (en?' · Without hints ':' · 未用提示答对 ')+solo+(en?'':' 题'):(en?' · Practice':' · 复练，保留首次记录'))
    form.querySelector('button').textContent=en?'Check again':'重新检查'
  })
})()
