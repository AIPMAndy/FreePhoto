(()=>{
const tx = (zh, english) => document.documentElement.lang==='en'?english:zh;
async function copyPublicText(value) {
  try {
    if (navigator.clipboard?.writeText && window.isSecureContext) {
      await navigator.clipboard.writeText(value);
      return true;
    }
    const field = document.createElement('textarea');
    field.className='temporary-copy';
    field.readOnly=true;
    field.value=value;
    const active=document.activeElement;
    document.body.append(field);
    field.select();
    try { return document.execCommand('copy'); }
    finally { field.remove(); active?.focus({preventScroll:true}); }
  } catch { return false; }
}
document.querySelector('[data-copy-wechat]').addEventListener('click',async()=>{
  const success = await copyPublicText('AIPMAndy');
  document.querySelector('[data-copy-feedback]').textContent=success
    ? tx('已复制微信号 AIPMAndy','Copied WeChat ID AIPMAndy')
    : tx('复制未成功，请长按或选中 AIPMAndy 手动复制。','Select or press and hold AIPMAndy to copy it manually.');
});
const shareButton=document.getElementById('shareTool');
if (shareButton) {
  let timer;
  const feedback = document.createElement('span');
  feedback.className='share-feedback';
  feedback.setAttribute('role','status');
  document.body.append(feedback);
  shareButton.addEventListener('click',async()=>{
    const url=document.querySelector('link[rel=canonical]').href;
    const success=await copyPublicText(url);
    feedback.textContent=success ? tx('已复制工具网址，未包含图片。','Tool link copied. No images included.') : tx('请手动复制 ','Copy manually ')+url;
    clearTimeout(timer);
    timer=setTimeout(()=>feedback.textContent='',success?2800:12000);
  });
}

})();
