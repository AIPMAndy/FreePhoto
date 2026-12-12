(()=>{

// A language change must never reload a file or replace user-entered content.
const localeKey = 'freekit.language';
let en = !/^zh\b/i.test(navigator.language);
try {
  const preference = localStorage.getItem(localeKey);
  if (['en','zh'].includes(preference)) en = preference === 'en';
} catch { /* private browsing */ }
const tx = (zh, english) => en ? english : zh;
function localize() {
  document.documentElement.lang = tx('zh-CN','en');
  const button = document.getElementById('language');
  button.textContent = tx('English','中文');
  button.lang = tx('en','zh-CN');
  const fields = {en:null,'en-label':'aria-label','en-title':'title','en-placeholder':'placeholder','en-content':'content','en-alt':'alt'};
  for (const [key,attr] of Object.entries(fields)) {
    for (const element of document.querySelectorAll('[data-'+key+']')) {
      const saved = 'data-original-'+key;
      if (!element.hasAttribute(saved)) element.setAttribute(saved, attr ? element.getAttribute(attr) : element.textContent);
      const value = tx(element.getAttribute(saved),element.getAttribute('data-'+key));
      if (attr) element.setAttribute(attr,value);
      else element.textContent=value;
    }
  }
  const feedback=document.querySelector('[data-copy-feedback]');
  feedback.textContent='';
}
document.getElementById('language').addEventListener('click',()=>{
  en = !en;
  try { localStorage.setItem(localeKey, tx('zh','en')); } catch {}
  localize();
  document.dispatchEvent(new Event('languagechanged'));
});
localize();

const $=id=>document.getElementById(id);
const sample=$('alpine');
function paintMountain(){
  const g=sample.getContext('2d');
  const gradient=(top,bottom,h=600)=>{
    const a=g.createLinearGradient(0,0,0,h);a.addColorStop(0,top);a.addColorStop(1,bottom);return a;
  };
  const shape=(path,color)=>{g.fillStyle=color;g.fill(new Path2D(path));};
  let seed=4218;
  const noise=()=>((seed=seed*16807%2147483647)/2147483647);
  g.fillStyle=gradient('#588bd7','#fdd5b4',390);g.fillRect(0,0,1200,600);
  g.beginPath();g.arc(339,207,103,0,Math.PI*2);g.fillStyle='#ffe5a9';g.fill();
  for(const [x,y,w] of [[0,213,280],[401,141,160],[222,265,296],[573,195,180],[873,186,450]]){
    g.fillStyle='#ffecdd88';
    for(let i=0;i<16;i++)g.fillRect(x+noise()*w*.45,y+noise()*16,noise()*w*.62,3);
  }
  shape('M0 355L119 266L163 297L247 249L454 394L544 387L950 205L1025 246L1200 124V600H0Z','#848bba');
  shape('M120 455L422 291L486 282L670 108L827 223L871 222L1129 410V600H0Z','#48689e');
  shape('M298 362L422 291L486 282L670 108L632 208L551 306L514 300L438 341L448 322Z','#fcbea0');
  shape('M474 296L670 108L827 223L869 222L939 278L804 235L718 169L750 253L668 194L627 225L605 205L526 283L547 231Z','#fae9e4');
  shape('M668 194L751 254L820 365L722 305L668 216L614 263Z','#345285');
  shape('M0 299Q210 357 403 428L670 343L801 411L1115 296L1200 351V615H0Z','#365884');
  shape('M0 302L437 486L491 475L811 576L1200 410V621H0Z','#213e6d');
  const pine=(x,y,h)=>{
    g.beginPath();g.moveTo(x,y-h);
    for(let i=1;i<7;i++){g.lineTo(x+h*(i+1)*.027,y-h+i*h/6);g.lineTo(x+h*i*.017,y-h+i*h/6);}
    for(let i=6;i>=1;i--){g.lineTo(x-h*(i+1)*.027,y-h+i*h/6);g.lineTo(x-h*i*.017,y-h+(i-1)*h/6);}
    g.fill();
  };
  for(const [num,color] of [[1,'#183657'],[2,'#10294d']]){
    g.fillStyle=color;
    for(let x=0;x<1200;x+=4)pine(x,498+num*115,(.4*Math.abs(x-613)+noise()*90)*(num===1?1:.97)+50);
  }
  g.strokeStyle='#202c48';g.lineWidth=5;
  for(const k of [0,12]){g.beginPath();g.moveTo(-20,416+k);g.lineTo(1230,-30+k);g.stroke();}
  function tram(x,y,scale){
    g.save();g.translate(x,y);g.scale(scale,scale);
    shape('M-30 5L28 -15L34 -1L-25 19Z','#1b2c41');
    g.lineWidth=10;g.beginPath();g.moveTo(3,3);g.lineTo(3,54);g.lineTo(-20,89);g.stroke();
    shape('M-103 85Q0 60 98 85L112 173L94 231Q12 252 -95 234L-109 178Z','#ce3935');
    shape('M-99 87L32 75L45 179L38 243L-95 234L-109 178Z','#f85638');
    shape('M-94 101L22 94L33 176L-98 170Z','#193757');
    shape('M-90 105L-48 102L-95 146ZM-19 100L13 99L-51 168L-78 167Z','#3f5b7d');
    shape('M45 96L89 99L102 167L56 175Z','#122944');
    shape('M-40 92H-31V177H-42Z','#f55336');
    shape('M-108 180L44 185L110 175L108 182L44 194L-105 188Z','#fbe2ba');
    g.fillStyle='#fce4c2';g.font='bold 24px geist,sans-serif';g.fillText('07',-53,220);g.restore();
  }
  tram(898,100,1);tram(237,336,.33);
  const img=g.getImageData(0,0,1200,600),d=img.data;
  for(let i=0;i<d.length;i+=4){const n=(noise()-.5)*32;d[i]+=n;d[i+1]+=n;d[i+2]+=n;}
  g.putImageData(img,0,0);
}
paintMountain();
const sizeLabel=n=>n<1048576?Math.ceil(n/1024)+' KB':(n/1048576).toFixed(2)+' MB';
let sampleFile, previewURL, sequence=0;
sample.toBlob(blob=>{
  sampleFile=new File([blob],'Alpine.png',{type:'image/png'});
  $('beforeSize').textContent=sizeLabel(blob.size);
  $('sampleRun').disabled=false;
});
function updateSample(){
  const q=$('qualitySlider').value,version=++sequence;
  $('sampleQuality').value=q+'%';
  sample.toBlob(blob=>{
    if(!blob||version!==sequence)return;
    if(previewURL)URL.revokeObjectURL(previewURL);
    previewURL=URL.createObjectURL(blob);
    $('encoded').src=previewURL;
    $('afterSize').textContent=sizeLabel(blob.size);
  },'image/jpeg',q/100);
}
function explain(){
  const hints={
    default:tx('优先保留原格式。部分特殊格式会转换为静态图片。','Keep the original format where possible. Some inputs become a still image.'),
    'image/jpeg':tx('适合照片，透明区域会丢失。','For photos. Transparency will be lost.'),
    'image/png':tx('适合透明图标和截图。文件可能变大。','Good for transparency and screenshots. File size may increase.'),
    'image/webp':tx('适合网页插图，支持透明背景。','For the web. Supports transparency.'),
    'image/vnd.microsoft.icon':tx('制作网页或 Windows 图标。','For browser and Windows icons.')
  };
  $('formatHelp').textContent=hints[getCheckedValue(ui.inputs.formatSelect)];
}
for(const range of document.querySelectorAll('.compare-area input')){
  const update=()=>range.parentElement.style.setProperty('--split',range.value+'%');
  range.addEventListener('input',update);update();
}
$('resetSettings').addEventListener('click',()=>{setConfigForm();explain();updateSample();});
$('formatMethodGroup').addEventListener('change',explain);
$('qualitySlider').addEventListener('input',updateSample);
$('quality').addEventListener('input',updateSample);
$('quality').addEventListener('change',updateSample);
$('sampleRun').addEventListener('click',()=>{
  if(!state.isCompressing&&sampleFile)compressImage({target:{files:[sampleFile]}});
});
explain();updateSample();
let originalURL;
const review=$('review');
review.addEventListener('close',()=>{
  URL.revokeObjectURL(originalURL);
  $('sourcePreview').removeAttribute('src');
  $('resultPreview').removeAttribute('src');
});
function labelCard(card){
  const download=card.querySelector('.image-output__item-download-button');
  const del=card.querySelector('.image-output__item-delete-button');
  const view=card.querySelector('.peek');
  del.setAttribute('aria-label',tx('移除 ','Remove ')+download.download);
  download.setAttribute('aria-label',tx('下载 ','Download ')+download.download);
  download.querySelector('span').textContent=tx('下载','Download');
  if(view)view.textContent=tx('对比','Compare');
}
document.addEventListener('photoresult',({detail:{card,file}})=>{
  const download=card.querySelector('.image-output__item-download-button');
  const del=card.querySelector('.image-output__item-delete-button');
  card.querySelector('img').alt='';
  del.setAttribute('role','button');del.tabIndex=0;
  del.addEventListener('keydown',e=>{if(['Enter',' '].includes(e.key)){e.preventDefault();del.click();}});
  if(/^image\/(jpeg|png|webp|avif)$/.test(file.type)&&!download.download.endsWith('.ico')){
    const view=document.createElement('button');view.className='peek';
    view.addEventListener('click',()=>{
      originalURL=URL.createObjectURL(file);
      $('sourcePreview').src=originalURL;
      $('resultPreview').src=download.href;
      review.showModal();
    });
    del.before(view);
  }
  labelCard(card);
  if(state.compressProcessedCount===0&&$('outputDownloadContainer').getBoundingClientRect().top>innerHeight-160){
    $('outputDownloadContainer').scrollIntoView({block:'center'});
  }
});
document.addEventListener('languagechanged',()=>{
  explain();
  document.querySelectorAll('.image-output__item').forEach(labelCard);
});
let failures=0;
function showFailures(){
  const issue=$('fileIssue');
  issue.textContent=!failures?'':tx(
    `有 ${failures} 张图片无法读取，请检查格式或重新选图。`,
    failures===1?'Cannot read this image. Check the format or choose another.':`Cannot read ${failures} images. Check the formats or choose other files.`
  );
}
document.addEventListener('photostart',()=>{
  failures=0;
  showFailures();
});
document.addEventListener('photofailure',()=>{
  failures++;
  showFailures();
});
document.addEventListener('languagechanged',showFailures);
new MutationObserver(()=>{
  $('selectSettingsSubpage').inert=document.body.classList.contains('compressing--is-active');
}).observe(document.body,{attributes:true,attributeFilter:['class']});
})();
