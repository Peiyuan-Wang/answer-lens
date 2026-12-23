(()=>{
 const groups=all('.dots')
 groups.forEach(g=>{for(let i=0;i<25;i++)g.append(document.createElement('i'))})
 const ids=[[0,1,2,3],[0,1,2],[0,2]]
 const captions=['100 个模型全部保留。快组和慢组里各有 25 个模型预测准。','75 个模型入围。慢且不准的那组消失了，入围的慢模型全都预测准。','只剩 50 个预测准的模型。精度类别没有变化，无法用它计算相关系数。']
 choose(all('.gate button'),idx=>{
   groups.forEach((g,i)=>g.classList.toggle('excluded',!ids[idx].includes(i)))
   all('.pair b').forEach((b,i)=>b.textContent=(ids[idx].includes(2*i+1)?50:100)+'%')
   document.querySelector('.read p').textContent=captions[idx]
   document.querySelector('.matrix').setAttribute('aria-label',captions[idx])
 })
})()
