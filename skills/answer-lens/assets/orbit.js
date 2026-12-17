(()=>{
  const sky=document.querySelector('.sky')
  if(!sky || typeof window==='undefined') return
  const canvas=sky.querySelector('canvas'), screen=canvas.getContext('2d')
  if(!screen) return
  const {sin,cos,PI,sqrt,pow,abs,floor}=Math, tau=2*PI
  const scene=document.body.dataset.scene, ring=scene!=='eclipse'
  const slow=matchMedia('(prefers-reduced-motion: reduce)')
  const motion=document.querySelector('.motion'), bar=document.querySelector('.progress')
  const en=document.documentElement.lang==='en'
  const make=()=>document.createElement('canvas')
  const base=make(),dust=make()
  let w,h,cx,cy,R,scale,s,frame,seed=1,angle=0,drag=null,visible=true,prev=0
  let tilt=0
  let paused=slow.matches||!motion
  const rand=()=>((seed=Math.imul(1664525,seed)+1013904223>>>0)/4294967296)
  const noise=()=>rand()+rand()+rand()-1.5
  const gold='255,205,137',blue='127,172,255',white='251,249,241'
  function glow(g,x,y,r,col,a,aspect=1){
    g.save();g.translate(x,y);g.scale(1,aspect)
    const b=g.createRadialGradient(0,0,0,0,0,r)
    for(const [t,v] of [[0,1],[.08,.64],[.27,.25],[.6,.065],[1,0]]) b.addColorStop(t,'rgba('+col+','+a*v+')')
    g.fillStyle=b;g.fillRect(-r,-r,2*r,2*r);g.restore()
  }
  function star(g,x,y,r,color){
    glow(g,x,y,r*8,color,.55)
    glow(g,x,y,r*14,color,.85,.018)
    glow(g,x,y,r*.45,color,.86,16)
    glow(g,x,y,r*1.8,white,1)
    g.fillStyle='#fff';g.beginPath();g.arc(x,y,r*.32,0,tau);g.fill()
  }
  function line(g,x,y,X,Y){
    g.beginPath();g.moveTo(x,y);g.lineTo(X,Y);g.stroke()
  }
  function arc(g,r,k=1,a=0,b=tau){
    g.beginPath();g.ellipse(0,0,r,r*k,0,a,b);g.stroke()
  }
  function build(){
    seed=457
    const rect=sky.getBoundingClientRect()
    w=rect.width;h=rect.height
    if(!w||!h)return
    scale=Math.min(devicePixelRatio||1,2,2300/w,2000/h)
    for(const layer of [canvas,base]){layer.width=w*scale;layer.height=h*scale}
    const mobile=innerWidth<=900
    cx=w*(mobile?.5:.727);cy=h*(mobile?.5:.524)
    R=Math.min(w*(mobile?.236:.144),h*(mobile?.29:.282))
    const g=base.getContext('2d')
    g.scale(scale,scale)
    g.globalCompositeOperation='lighter'
    // Diffuse dust and a tilted band of stars, rendered once per resize.
    for(let i=0;i<9000;i++){
      const z=rand()*1.7-.9, x=cx+z*w, y=cy-z*w*.42+noise()*h*.38+h*.05
      const r=rand()**2*R*.5+2
      glow(g,x,y,r,i%3?'53,85,161':'114,107,153',.004+rand()*.012)
    }
    for(let i=0;i<6100;i++){
      const x=rand()*w,y=rand()*h,r=.22+pow(rand(),8)*1.08
      g.fillStyle='rgba('+(i%5?white:gold)+','+(.08+rand()**3*.6)+')'
      g.fillRect(x,y,r,r)
      if(i%300===0)star(g,x,y,rand()*1.6+.48,i%600?blue:gold)
    }
    g.translate(cx,cy);g.scale(R/200,R/200)
    g.strokeStyle='#c4d4f934';g.lineWidth=.55
    for(const r of [267,275,308,311])arc(g,r)
    for(let i=0;i<360;i++){
      const a=i*PI/180, q=i%15?i%5?4:8:15
      g.strokeStyle=i%15?'#bdd3ff46':'#ffd59a99'
      line(g,cos(a)*277,sin(a)*277,cos(a)*(277+q),sin(a)*(277+q))
    }
    for(let i=0;i<4;i++){
      g.rotate(PI/2);g.strokeStyle='#ffdcac6b'
      line(g,249,0,334,0);line(g,310,-14,310,14)
      g.beginPath();g.moveTo(300,0);g.lineTo(310,-4);g.lineTo(320,0);g.lineTo(310,4);g.closePath();g.stroke()
    }
    g.rotate(-.32+tilt)
    function disk(front){
      g.globalCompositeOperation='lighter'
      for(let i=0;i<79;i++){
        const r=221+rand()*169
        g.strokeStyle=i%3?'#e8cc9829':'#97bff53f';g.lineWidth=.15+rand()*.48
        arc(g,r,.265,front?0:PI,front?PI:tau)
      }
      for(let i=0;i<30000;i++){
        const a=(rand()+(front?0:1))*PI, r=[246,263,305,322,356][i%5]+noise()*(i%4?15:74)
        const x=r*cos(a), y=r*.265*sin(a)+noise()*(i%8?4:25),p=.28+rand()**4*1.12
        g.fillStyle='rgba('+(x<-15?gold:i%3?blue:white)+','+(.06+rand()**3*.65)+')'
        g.fillRect(x,y,p,p)
      }
    }
    if(ring) disk(false)
    for(const r of [214,231,292])glow(g,0,0,r*1.6,blue,.19)
    g.globalCompositeOperation='source-over'
    const orb=g.createRadialGradient(0,0,0,0,0,200)
    const stops=ring?['#0b1426','#142340','#253e6a','#4872b6','#dfe9ff']:['#020512','#050918','#0c1020','#2c2833','#ffdfa1']
    ;[0,.72,.93,.99,1].forEach((t,i)=>orb.addColorStop(t,stops[i]))
    g.fillStyle=orb;g.beginPath();g.arc(0,0,200,0,tau);g.fill()
    g.save();g.clip()
    g.globalCompositeOperation='lighter'
    if(ring){
      for(let i=0;i<175;i++){
        let y=rand()*396-198
        g.lineWidth=rand()**3*2+.2;g.strokeStyle=i%2?'#c0d8ff0e':'#ffdcad0d'
        g.beginPath();g.ellipse(0,y*.965,sqrt(40000-y*y),sqrt(40000-y*y)*.26,0,0,tau);g.stroke()
      }
      for(let i=0;i<43000;i++){
        const a=rand()*tau,t=rand()*2-1,l=sqrt(1-t*t),x=l*cos(a),y=t*.965+l*sin(a)*.26
        const r=.19+rand()**5*1.1
        g.fillStyle='rgba('+(x<-.32?gold:blue)+','+(.04+rand()**3*.52)+')'
        g.fillRect(200*x,200*y,r,r)
      }
    }
    g.restore();g.globalCompositeOperation='lighter'
    for(let i=0;i<19000;i++){
      const a=rand()*tau,r=200+noise()*pow(rand(),4)*32, p=.2+rand()*.95
      g.fillStyle='rgba('+(cos(a)<-.3?gold:blue)+','+(.05+rand()*.5)+')'
      g.fillRect(r*cos(a),r*sin(a),p,p)
    }
    for(let i=0;i<18;i++){
      const a=rand()*tau
      g.strokeStyle='#fff3dd41';g.lineWidth=.5;arc(g,200+noise()*5,1,a,a+rand()*1.9)
    }
    if(ring)disk(true)
    g.rotate(.32-tilt)
    const x=-190,y=62
    glow(g,x,y,160,gold,.8);glow(g,x,y,62,gold,.94)
    glow(g,x,y,350,gold,.75,.012);star(g,x,y,13,white)
    star(g,149,-134,4,blue)
    // A transparent star layer turns independently around the optical axis.
    s=Math.ceil(4*R*scale)
    dust.width=dust.height=s
    const d=dust.getContext('2d');d.translate(s/2,s/2);d.scale(s/800,s/800)
    d.globalCompositeOperation='lighter'
    for(let i=0;i<6800;i++){
      const a=rand()*tau,rad=202+rand()**3*154
      const p=rand()**4*1.25+.24
      d.fillStyle='rgba('+(i%4?white:blue)+','+(.1+rand()*.6)+')'
      d.fillRect(rad*cos(a),rad*sin(a),p,p)
    }
    for(const [r,a,v] of [[267,3.75,2.9],[308,1.28,2],[275,-.66,2.7],[310,-1.98,1.8]]){
      star(d,r*cos(a),r*sin(a),v,gold)
    }
    paint()
  }
  function paint(){
    if(!s)return
    screen.setTransform(scale,0,0,scale,0,0)
    screen.clearRect(0,0,w,h);screen.drawImage(base,0,0,w,h)
    screen.save();screen.translate(cx,cy);screen.scale(R/200,R/200)
    screen.globalCompositeOperation='lighter'
    screen.save();screen.rotate(angle*.21);screen.drawImage(dust,-400,-400,800,800);screen.restore()
    // Orthographic projection of orbiting particles with depth occlusion.
    screen.rotate(-.32+(drag?drag.tilt:tilt))
    for(let i=0;i<1350;i++){
      const r=ring?234+(i*29%139):205+(i*13%80),a=angle*pow(280/r,1.5)+i*2.399963
      const z=sin(a),x=r*cos(a),y=r*z*(ring?.265:1)+sin(33*i)*2
      if(z<0&&x*x+y*y<40000)continue
      const k=.55+.5*sin(i*47)**4
      screen.fillStyle=i%3?'#fce4b7a8':'#adcaffb3'
      screen.fillRect(x,y,k,k)
      if(i%251===0)star(screen,x,y,2.25,i%2?gold:blue)
    }
    screen.restore()
  }
  function cycle(t){
    if(paused||!visible||document.hidden||drag)return
    if(t-prev>=40){angle+=Math.min(66,t-prev)*.000085;prev=t;paint()}
    frame=requestAnimationFrame(cycle)
  }
  function resume(){
    cancelAnimationFrame(frame)
    if(motion){
      motion.setAttribute('aria-pressed',String(paused))
      motion.textContent=en?(paused?'Play orbit':'Pause orbit'):(paused?'播放星轨':'暂停星轨')
    }
    if(!paused && visible && !document.hidden && !drag)frame=requestAnimationFrame(cycle)
  }
  if(motion){
    document.body.classList.add('animated')
    motion.addEventListener('click',()=>{paused=!paused;resume()})
    canvas.addEventListener('pointerdown',e=>{
      if(!e.isPrimary)return
      canvas.setPointerCapture(e.pointerId);drag={x:e.clientX,start:angle,tilt};resume()
    })
    canvas.addEventListener('pointermove',e=>{
      if(drag&&e.isPrimary){const dx=(e.clientX-drag.x)/R
        angle=drag.start+dx*1.85
        tilt=ring?Math.max(-.46,Math.min(.57,drag.tilt+dx*.32)):0
        canvas.style.transformOrigin=cx+'px '+cy+'px'
        canvas.style.transform='rotate('+((tilt-drag.tilt))+'rad)'
        paint()}
    })
    canvas.addEventListener('lostpointercapture',()=>{drag=null;canvas.style.transform='';build();resume()})
    slow.addEventListener('change',()=>{paused=slow.matches;resume()})
  }
  let timer
  const resize=()=>{
    const rect=sky.getBoundingClientRect()
    if(w===rect.width&&h===rect.height)return
    canvas.style.visibility='hidden'
    clearTimeout(timer);timer=setTimeout(()=>{build();canvas.style.visibility=''},70)
  }
  if('ResizeObserver' in window)new ResizeObserver(resize).observe(sky)
  else addEventListener('resize',resize)
  if('IntersectionObserver' in window)new IntersectionObserver(([entry])=>{visible=entry.isIntersecting;resume()}).observe(sky)
  document.addEventListener('visibilitychange',resume)
  function progress(){bar.style.transform='scaleX('+Math.min(1,scrollY/Math.max(1,document.documentElement.scrollHeight-innerHeight))+')'}
  addEventListener('scroll',progress,{passive:true});progress();build();resume()
})()
