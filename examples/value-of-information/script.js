(()=>{
const $=s=>document.querySelector(s),all=s=>Array.from(document.querySelectorAll(s))
const q=$('#quality'),cost=$('#cost'),modes=all('.signalbar button'),guesses=all('.pick button')
const fmt=x=>String(Math.round(100*x)/100)
let report=0,guess=-1
$('.intro').append($('.prediction'))
const panel=$('.resultShelf')
$('.hero').after(panel,$('.maplinks'))
function draw(){
 const accuracy=Number(q.value), t=Number(cost.value)
 const clear=16-12*accuracy/100, jam=4+12*accuracy/100
 const travel=(Math.min(clear,9)+Math.min(jam,9))/2
 const gain=9-travel,net=Math.round((gain-t)*100)/100
 const cross=report===0?10:report===1?clear:jam
 const shortcut=cross<9
 const reveal=guess!==-1
 panel.hidden=!reveal
 $('#quality').setAttribute('aria-valuetext',accuracy+'%')
 $('#cost').setAttribute('aria-valuetext',fmt(t)+' 秒')
 $('#accuracy').value=accuracy+'%'
 $('#delay').value=fmt(t)+' 秒'
 modes.forEach((b,i)=>b.setAttribute('aria-pressed',String(report===i)))
 guesses.forEach((b,i)=>b.setAttribute('aria-pressed',String(guess===i)))
 $('#signal').textContent=['?','通','堵'][report]
 $('#beam').style.display=report?'block':'none'
 $('#crosslabel').textContent=report?'直穿均时　'+fmt(cross)+' 秒':'直穿　4 秒 或 16 秒'
 $('#mapNote').textContent=report?('实际畅通概率 '+(report===1?accuracy:100-accuracy)+'%　·　'+(shortcut?'直穿更快':'绕行更快')):(reveal?'不扫描　·　直穿平均 10 秒，绕行只需 9 秒':'真实路况未知　·　畅通与遇阻各占一半')
 $('#cross').classList.toggle('dim',(report||reveal)&&!shortcut)
 $('#detour').classList.toggle('dim',shortcut)
 $('#restore').hidden=!reveal&&!report&&accuracy===80&&t===1
 $('#scanTotal').textContent=fmt(travel+t)+' 秒'
 $('#drive').style.width=travel/12*100+'%'
 $('#wait').style.width=t/12*100+'%'
 const choice=net>0?0:net<0?1:2
 const result=net?'扫描后平均'+(net>0?'快 ':'慢 ')+fmt(Math.abs(net))+' 秒':'两种策略平均一样快'
 $('#outcome').textContent=(guess>=0&&guess<3?(choice===guess?'猜对了。':'比较结果 · '):'')+result
 $('#detail').textContent=(clear<9?'报通就直穿，报堵就绕行。':'两种报告下都绕行。')+'扫描后的平均行驶时间为 '+fmt(travel)+' 秒，能省 '+fmt(gain)+' 秒。再加上扫描耗时 '+fmt(t)+' 秒。'
 $('.prediction > div').textContent=reveal?$('#outcome').textContent:'先预测，再看两种策略的平均用时'
}
guesses.forEach((b,i)=>b.onclick=()=>{guess=i;draw()})
modes.forEach((b,i)=>b.onclick=()=>{report=i;draw()})
for(const el of [q,cost])el.oninput=()=>{guess=3;draw()}
$('#restore').onclick=()=>{q.value=80;cost.value=1;guess=-1;report=0;draw()}
draw()
})()
