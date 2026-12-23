# 一个章节交互的最小示例

搭配 web.md 的耗时案例，在第二节让读者试着把计算时间降为零。用这个例子了解扩展方式。选题变化时自行设计适用的画面。

`section-2.html`

```html
<div class="latency">
  <label>计算时间 <input type="range" min="0" max="4" value="2" aria-label="计算秒数"></label>
  <div aria-hidden="true"><i></i><b></b><i></i></div>
  <output aria-live="polite">读取 3 秒，计算 2 秒，写入 3 秒，共 8 秒。</output>
</div>
```

`style.css`

```css
.latency{margin-block:24px;font-variant-numeric:tabular-nums}
.latency input{accent-color:var(--green);vertical-align:middle}
.latency div{display:flex;gap:0;background:var(--pale);margin-block:12px}
.latency i,.latency b{width:30%;height:22px;background:var(--quiet)}
.latency b{width:20%;background:var(--green)}
```

`script.js`

```js
(()=>{
  const panel = document.querySelector('.latency')
  const field = panel.querySelector('input')
  function draw(){
    const seconds = Number(field.value)
    panel.querySelector('b').style.width = seconds * 10 + '%'
    panel.querySelector('output').textContent =
      '读取 3 秒，计算 '+seconds+' 秒，写入 3 秒，共 '+(6+seconds)+' 秒。'
  }
  field.addEventListener('input',draw)
  draw()
})()
```

总宽度始终代表 10 秒。验证计算为 0、2、4 秒时总时间分别为 6、8、10 秒。若正文的假设改变，应同步重算图形和解读。
