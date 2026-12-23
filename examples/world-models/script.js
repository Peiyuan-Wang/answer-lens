(()=>{
 const $=s=>document.querySelector(s),input=$('.push input')
 const fmt=x=>String(Number(x.toFixed(2)))
 let k=1.5,corrected=false,x=4.5,frame
 function draw(n,p){
   const b=200+n*40,w=b-49,len=Math.hypot(w-179,137)
   $('#box').setAttribute('transform','translate('+b+' 334)')
   $('#wrist').setAttribute('transform','translate('+w+' 220)')
   $('#forecast').setAttribute('transform','translate('+(200+p*40)+' 0)')
   $('#boom').setAttribute('transform','translate(179 83) rotate('+(Math.atan2(137,w-179)*180/Math.PI)+')')
   $('#rod').setAttribute('width',len)
   $('#slot').setAttribute('width',len-22)
   $('#shell').setAttribute('width',len*.62)
   for(const path of all('#cable,#cableHi')) path.setAttribute('d','M179 83 Q'+(w+8)+' 19 '+w+' 220')
 }
 function update(){
   const u=Number(input.value),p=2*u,observed=u*k,d=6-observed
   const estimate=observed/u, correction=d/estimate, end=observed+(corrected?correction*k:0)
   $('.push output').textContent=u
   $('#stage').textContent=corrected && d!==0?'PUSH / 02':'PUSH / 01'
   $('#pred').textContent=fmt(p)+' cm'
   $('#obs').textContent=fmt(end)+' cm'
   $('#gap').textContent=fmt(Math.abs(end-6))+' cm'
   $('.outcome button').textContent=corrected?'回看第一推 ↶':'校准再推 ↗'
   $('.outcome p').textContent=corrected?
     '第一推走了 '+fmt(observed)+' cm，每单位走 '+fmt(k)+' cm。'+(d===0?'已经到达目标，无需补推。':'向'+(d>0?'右':'左')+'补推约 '+fmt(Math.abs(correction))+' 单位，到达目标。'):
     (d===0?'命中目标。':(d>0?'少走了 ':'多走了 ')+fmt(Math.abs(d))+' cm。')+(observed===p?'预测吻合。换一张桌面再试。':'模型预测与第一推相差 '+fmt(Math.abs(p-observed))+' cm。')
   cancelAnimationFrame(frame)
   const start=x,t=performance.now(),reduced=matchMedia('(prefers-reduced-motion: reduce)').matches
   function step(now){
     const f=reduced?1:Math.min(1,Math.max(0,(now-t)/460))
     x=start+(end-start)*(1-(1-f)**3);draw(x,p)
     if(f<1)frame=requestAnimationFrame(step)
   }
   step(t)
 }
 choose(all('.surface button'),i=>{k=[1.5,2,2.5][i];corrected=false;update()})
 input.addEventListener('input',()=>{corrected=false;update()})
 $('.rigTop button').addEventListener('click',()=>{
    const cost=u=>Math.abs(6-2*u)
    input.value=[1,1.5,2,2.5,3,3.5,4].reduce((a,b)=>cost(a)<=cost(b)?a:b)
    corrected=false;update()
    $('.outcome p').prepend('指令 '+input.value+' 的预测落点最接近目标。')
 })
 $('.outcome button').addEventListener('click',()=>{corrected=!corrected;update()})
 update()
})()
