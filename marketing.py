"""Generate the FreePhoto workspace over the pinned MAZANOKE engine."""
from pathlib import Path
import json
import re
import shutil

HERO = """<a href="#tool" class="skip-link"><span data-en="Skip to images">跳到选图</span></a>
<header class="top-nav fp-shell">
 <a class="logo-text" href="./"><svg width="34" height="34" viewBox="0 0 36 36" aria-hidden="true"><rect width="36" height="36" rx="10" fill="#284fe6"/><path fill="#ffca76" d="M25 7a4 4 0 110 8 4 4 0 010-8"/><path d="M4 26L14 11L26 28H6Z" fill="white"/><path d="M15 28L25 17L33 28Z" fill="#90daff"/></svg>FreePhoto</a>
 <nav><a href="#privacy"><span data-en="Help">常见问题</span></a><a href="https://github.com/AIPMAndy/FreePhoto" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a><button type="button" id="shareTool" title="只复制工具链接，不含图片" data-en-title="Copy the tool link without images" data-en="Copy link">复制链接</button><button type="button" id="language" lang="en">English</button>
 <button id="themeSwitch" onclick="toggleTheme()" aria-label="切换深浅主题" data-en-label="Toggle dark mode"><svg aria-hidden="true" width="21" height="21" viewBox="0 0 24 24" fill="none"><circle cx="12" cy="12" r="9" stroke="currentColor" stroke-width="1.8"/><path d="M12 3a9 9 0 0 0 0 18Z" fill="currentColor"/></svg></button></nav>
</header>
<main class="fp-shell">
 <div id="incoming" hidden>
  <strong id="incomingInfo"></strong>
  <button type="button" id="acceptRecipe"><span data-en="Try on a sample">用样图试压</span></button>
  <button type="button" id="dismissRecipe" aria-label="关闭提示" data-en-label="Dismiss">×</button>
 </div>
 <section class="fp-hero">
  <div><h1 id="fp-heading"><span data-en="Compress &amp; convert images">图片压缩与转换</span></h1>
  <p class="fp-byline" data-en="AI Chief Andy (Andy Liu) · Founder, Xingjue Technology · Updated 2026-12-18">AI 酋长 Andy（刘佐立）· 星觉科技创始人 · 2026-12-18 更新</p>
  <p data-en="Set quality or a target size, then choose images. Files stay on this device.">先定画质或目标大小，再选图。支持批量处理，照片不上传。</p>
  <div class="quick-answer"><strong>IN SHORT</strong><p data-en="FreePhoto is a free browser image compressor: batch-compress, resize and convert JPG, PNG, WebP or HEIC locally. Files are not uploaded, there is no signup, and re-encoding usually strips EXIF.">FreePhoto 是免费在线图片压缩工具：批量压缩、改尺寸、JPG / PNG / WebP / HEIC 转格式都在浏览器本机完成，不上传、免注册，重新编码通常会清除 EXIF。</p></div></div>
  <a id="jumpResults" href="#outputDownloadContainer"><span data-en="View results">查看结果</span> <span id="compressedImageCount" aria-live="polite">0</span> ↓</a>
 </section>"""

WORKSPACE = """<section class="content" id="tool">
  <div class="photo-work">
   <div class="sample">
    <div class="compare-area">
     <canvas id="alpine" width="1200" height="600" aria-label="雪山缆车示例原图" data-en-label="Sample of a mountain tram"></canvas>
     <img alt="" id="encoded"><i class="separator"></i>
     <input id="compare" type="range" min="0" max="100" value="54" aria-label="拖动对比原图与 JPG 示例" data-en-label="Slide to compare the original and sample JPEG">
     <div class="file-size left"><span data-en="Before">原图</span> <b id="beforeSize"></b></div>
     <div class="file-size right">JPG <b id="afterSize"></b></div>
    </div>
    <div class="sample-hint"><span data-en="Slide to compare · JPG">滑动对比 · JPG</span> <output id="sampleQuality">80%</output>
     <button id="sampleRun" disabled data-en="Try sample →">试压样图 →</button>
    </div>
   </div>
   <div id="compressDropZone">
    <p id="fileIssue" role="status" aria-atomic="true"></p>
    <div id="dropZoneActions">
     <button class="select" type="button">＋ <span data-en="Choose images">选择图片</span></button>
     <div><strong><span data-en="Or drop or paste images">也可拖放或粘贴</span></strong>
      <small>JPG · PNG · WebP · HEIC · AVIF · GIF · TIFF · SVG · ICO</small></div>
    </div>
    <div class="progress-container hidden">
     <span id="compressProgressQueueCount"></span><div id="compressProgressText" role="status"></div>
     <div id="compressProgressTrack"><div id="compressProgressBar"></div></div>
     <button id="compressAbort" class="hidden" onclick="abort(event)" data-en="Cancel">取消</button>
    </div>
    <input id="compress" type="file" accept=".svg,.gif,.jpg,.jpeg,.png,.webp,.heic,.heif,.avif,.jxl,.ico,.tif,.tiff" multiple hidden>
   </div>
  </div>
  <aside id="selectSettingsSubpage">
   <div class="head"><h2><span data-en="Output settings">输出设置</span></h2><button id="resetSettings" data-en="Reset">重置</button></div>
   <div class="quickFormats" role="group" aria-label="常用输出设置" data-en-label="Quick output settings">
    <button id="webPreset" data-en="Web · WebP 80%">网页 · WebP 80%</button>
    <button id="sizePreset" data-en="Target · JPG 500 KB">目标 · JPG 500 KB</button>
   </div>
   <fieldset id="compressMethodGroup"><legend><span data-en="Compression">压缩方式</span></legend>
    <div class="choice"><label class="button-card-radio"><input type="radio" name="compressMethod" value="quality" onchange="setCompressMethod(this.value)"><span data-en="Quality">按画质</span></label>
<label class="button-card-radio"><input type="radio" name="compressMethod" value="limitWeight" onchange="setCompressMethod(this.value)"><span data-en="Target size">按大小</span></label></div>
   </fieldset>
   <div id="qualityField" class="controls">
    <input id="qualitySlider" type="range" min="0" max="100" step="1" aria-label="画质百分比" data-en-label="Quality percentage" oninput="setQuality(this.value)">
    <input id="quality" type="number" min="0" max="100" step="1" aria-label="画质" data-en-label="Quality" oninput="setSlider(this.value, 'qualitySlider')"> %
   </div>
   <div id="limitWeightField" class="controls hidden">
    <input type="number" id="limitWeight" min="0.01" step="0.1" aria-label="目标大小" data-en-label="Target size">
    <label for="limitWeight" data-suffix="MB" hidden>MB</label>
    <select id="limitWeightUnit" aria-label="文件大小单位" data-en-label="File size unit"><option>MB</option><option>KB</option></select>
   </div>
   <fieldset id="dimensionsMethodGroup"><legend><span data-en="Dimensions">图片尺寸</span></legend>
    <div class="choice"><label class="button-card-radio"><input type="radio" name="dimensionMethod" value="original" onchange="setDimensionMethod(this.value)"><span data-en="Original">原始尺寸</span></label>
<label class="button-card-radio"><input type="radio" name="dimensionMethod" value="limit" onchange="setDimensionMethod(this.value)"><span data-en="Limit long edge">限制最长边</span></label></div>
    <div id="resizeDimensionsField" class="controls hidden"><input type="number" id="limitDimensions" step="50" min="1" max="30000" aria-label="最长边像素数" data-en-label="Long edge in pixels"> px</div>
   </fieldset>
   <fieldset id="formatMethodGroup"><legend><span data-en="Convert to">输出格式</span></legend>
    <div class="choice"><label class="button-card-radio"><input type="radio" name="formatSelect" value="default" onchange="setConvertMethod(this.value)"><span data-en="Auto">默认</span></label>
<label class="button-card-radio"><input type="radio" name="formatSelect" value="image/jpeg" onchange="setConvertMethod(this.value)"><span data-en="JPG">JPG</span></label>
<label class="button-card-radio"><input type="radio" name="formatSelect" value="image/png" onchange="setConvertMethod(this.value)"><span data-en="PNG">PNG</span></label>
<label class="button-card-radio"><input type="radio" name="formatSelect" value="image/webp" onchange="setConvertMethod(this.value)"><span data-en="WebP">WebP</span></label>
<label class="button-card-radio"><input type="radio" name="formatSelect" value="image/vnd.microsoft.icon" onchange="setConvertMethod(this.value)"><span data-en="ICO">ICO</span></label></div>
   </fieldset>
   <p id="formatHelp"></p>

  </aside>
 </section>
 <section id="outputDownloadContainer" data-count="0">
  <div class="head"><h2 id="subpageOutput"><span data-en="Results">处理结果</span></h2>
   <div id="imageOutputActionsContainer">
    <button id="deleteAllImagesButton" onclick="deleteAllImages()" data-en="Clear results">清空结果</button>
    <button id="downloadAllImagesButton" onclick="downloadAllImages()" aria-busy="false" data-en="Download ZIP ↓">打包下载 ZIP ↓</button>
   </div>
  </div>
  <p id="imageOutputEmptyState" class="is-active" data-en="Your processed images will appear here.">添加图片后，结果会显示在这里。</p>
  <div id="outputDownloadContent"></div>
  <section id="nextStep" aria-label="成品与分享" data-en-label="Result and sharing" hidden>
  <div class="outcome" role="status"><strong id="resultTitle"></strong><span id="resultDetail"></span></div>
  <div class="outActions">
   <button type="button" id="shareRecipe"><svg aria-hidden="true" viewBox="0 0 24 24" fill="none" width="17" height="17" stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M10 14l4-4m-6 1-2 2a4 4 0 0 0 5.65 5.65l2.5-2.5M16 13l2-2a4 4 0 0 0-5.65-5.65l-2.5 2.5"/></svg><span data-en="Copy settings link">复制压缩参数链接</span></button>
   <button type="button" id="openBrief" aria-haspopup="dialog"><span data-en="Workflow coaching">咨询内容工作流</span> <span aria-hidden="true">↗</span></button>
  </div>
  <div id="linkNotice" role="status"></div>
  <input readonly hidden id="linkText" aria-label="手动复制分享链接" data-en-label="Copy the shared link manually">
 </section>
 </section>
 <dialog id="review">
  <div class="head"><h2><span data-en="Compare result">对比结果</span></h2><button onclick="this.closest('dialog').close()" autofocus><span data-en="Close">关闭</span> ×</button></div>
  <div class="compare-area">
   <img id="sourcePreview" aria-label="原图" data-en-label="Original" alt="">
   <img id="resultPreview" aria-label="处理后" data-en-label="Result" alt=""><i class="separator"></i>
   <input type="range" min="0" max="100" value="50" aria-label="拖动对比处理前后" data-en-label="Compare before and after">
   <div class="file-size left"><span data-en="Before">原图</span></div><div class="file-size right"><span data-en="After">处理后</span></div>
  </div>
 </dialog>"""

DETAILS = """<section class="fp-evidence" id="evidence" aria-labelledby="evidence-title">
  <h2 id="evidence-title"><span data-en="FreePhoto at a glance">FreePhoto 一眼看懂</span></h2>
  <table>
    <thead><tr><th scope="col"><span data-en="Checkable item">可核对项</span></th><th scope="col"><span data-en="Fact">事实</span></th></tr></thead>
    <tbody>
      <tr><th scope="row"><span data-en="Price">价格</span></th><td><span data-en="0 CNY, no signup, no watermark, no usage cap">0 元，免注册、无水印、无次数限制</span></td></tr>
      <tr><th scope="row"><span data-en="Where files go">文件去向</span></th><td><span data-en="Compression and conversion run locally in your browser; the page has no file upload endpoint">压缩与转格式在浏览器本地完成，页面不设文件上传接口</span></td></tr>
      <tr><th scope="row"><span data-en="Formats">支持格式</span></th><td><span data-en="JPG, PNG, WebP, ICO output; HEIC, AVIF, GIF, SVG and TIFF input depending on the device">输出 JPG / PNG / WebP / ICO；HEIC / AVIF / GIF / SVG / TIFF 输入取决于设备</span></td></tr>
      <tr><th scope="row"><span data-en="Author">作者</span></th><td><span data-en="AI Chief Andy (Andy Liu), founder of Xingjue Technology, based on the GPL-3.0 MAZANOKE engine by civilblur">AI 酋长 Andy（刘佐立），星觉科技创始人；基于 civilblur 的 GPL-3.0 开源引擎 MAZANOKE 改造</span></td></tr>
      <tr><th scope="row"><span data-en="Honest limits">诚实边界</span></th><td><span data-en="Re-encoding may increase file size for small or already-optimized images; keep the original and inspect the export">重新编码可能让已优化的小图变大；请保留原图并检查导出副本</span></td></tr>
    </tbody>
  </table>
  <p class="fp-bio" data-en="Written by AI Chief Andy (Andy Liu), founder of Xingjue Technology and a former AI product lead at Tencent and Baidu.">作者：AI 酋长 Andy（刘佐立），星觉科技创始人，曾在腾讯、百度负责 AI 产品落地。</p>
</section>
<section class="fp-faq" id="privacy"><div>
  <h2 id="faq-heading"><span data-en="How it works">使用说明</span></h2>
  <p data-en="Re-encoding usually removes EXIF. Check the exported metadata before sharing sensitive photos.">重新编码通常会移除 EXIF。分享敏感照片前，请检查导出文件的元数据。</p>
  <a href="https://github.com/civilblur/mazanoke" class="" target="_blank" rel="noopener noreferrer">MAZANOKE © civilblur · GPL-3.0 <span aria-hidden="true">↗</span></a>
  <button class="hidden" id="installPWAPrompt" onclick="document.getElementById('installPWADialog').showModal()"><span data-en="Install FreePhoto">安装 FreePhoto</span></button>
  </div><div><details><summary data-en="Do you upload my files?">图片会发送到服务器吗？</summary><p data-en="No. This page downloads the app and its dependencies, then processes files in your browser. Only use a trusted copy of the site.">产品图像处理逻辑运行在浏览器本地，不设文件上传接口。页面及依赖代码首次加载仍会通过网络传输；请在可信的部署来源使用。</p></details>
<details><summary data-en="Which formats can I use?">支持哪些图片格式？</summary><p data-en="Try JPG, PNG or WebP. HEIC, AVIF, GIF, SVG and TIFF support varies by device. Animated files may be reduced to one frame.">常见 JPG、PNG、WebP 图片可以直接处理。支持部分 HEIC、AVIF、GIF、SVG、TIFF 等图片输入，实际以浏览器和设备能力为准；部分动画只处理静态帧。</p></details>
<details><summary data-en="Why did a file get bigger?">为什么图片压缩后反而更大？</summary><p data-en="Output size depends on the input, dimensions and encoding. Try lowering quality or switching to WebP. Inspect the result before discarding an original.">取决于原图格式、清晰度、尺寸和输出编码方式。可尝试调整画质或选择 WebP；重要图片请保留原件并检查输出效果。</p></details>
<details><summary data-en="Who makes the engine?">开源协议和项目来源是什么？</summary><p data-en="FreePhoto is a GPL-3.0 derivative of MAZANOKE by civilblur. The source and license are linked below.">FreePhoto 基于 MAZANOKE 的 GPL-3.0 代码改造。感谢原作者 civilblur 及依赖项目贡献者。</p></details>
<details><summary data-en="How does FreePhoto relate to FreeKit?">FreePhoto 和 FreeKit 是什么关系？</summary><p data-en="FreePhoto is the standalone image tool; FreeKit at k.a6no1.cn is the directory of free tools, including FreeRedact and FreeJSONL.">FreePhoto 是独立图片工具站；k.a6no1.cn 的 FreeKit 是免费工具总目录，还收录截图打码 FreeRedact 与 JSONL 校验 FreeJSONL。</p></details></div></section>
  <dialog id="installPWADialog"><h2><span data-en="Install FreePhoto">安装 FreePhoto</span></h2>
   <p data-en="Add to the home screen for offline access.">添加到主屏幕，方便离线使用。</p>
   <button onclick="this.closest('dialog').close()"><span data-en="Cancel">取消</span></button><button id="installPWA" data-en="Install">安装</button></dialog>
  <div id="updateToast" role="status" class="toast hidden">
   <span data-en="Update available. Save your results before refreshing.">有新版本，刷新前请先下载结果。</span>
   <button onclick="updateToast.classList.add('hidden')"><span data-en="Later">稍后</span></button>
   <button id="updateToastRefreshButton" data-en="Refresh">刷新</button>
  </div>
  <button id="backToTop">↑ <span data-en="Back to top">回到顶部</span></button>
</main>
<dialog id="workBrief" aria-labelledby="briefTitle" aria-describedby="briefIntro">
 <div class="briefHead"><b>FreePhoto · Andy</b><button type="button" id="closeBrief" aria-label="关闭" data-en-label="Close" autofocus>×</button></div>
 <h2 id="briefTitle"><span data-en="Streamline image publishing">减少每次发图前的返工</span></h2>
 <p id="briefIntro"><span data-en="Ask Andy about creator coaching to plan a repeatable workflow from selecting images to publishing.">适合经常跨平台发图的创作者。可向 Andy 咨询个人 AI + IP 陪跑，梳理从选图、处理到发布的工作流程。</span></p>
 <label><span data-en="What do you need?">想解决的问题</span><select id="briefGoal" required><option value="" data-en="Select one">请选择</option><option value="1" data-en="multi-platform image preparation">跨平台配图流程</option><option value="2" data-en="a creator workflow">个人内容生产流程</option><option value="3" data-en="a publishing and review process">发布与复盘</option></select></label>
 <div class="briefPair">
 <label><span data-en="Publishing volume">发布量</span><select id="briefScale" required><option value="" data-en="Select one">请选择</option><option value="1" data-en="1–3 posts per week">每周发布 1–3 次</option><option value="2" data-en="4–10 posts per week">每周发布 4–10 次</option><option value="3" data-en="over 10 posts per week">每周发布超过 10 次</option><option value="4" data-en="preparing to launch">准备开始发布</option></select></label>
 <label><span data-en="Target start">希望何时开始</span><select id="briefWhen" required><option value="" data-en="Select one">请选择</option><option value="1" data-en="this week">本周</option><option value="2" data-en="this month">本月</option><option value="3" data-en="within three months">三个月内</option></select></label>
 </div>
 <textarea id="draft" readonly rows="4" aria-label="咨询需求草稿" data-en-label="Consultation draft" hidden></textarea>
 <p class="briefTerms"><span data-en="Drafted on this device. Nothing is sent automatically. Scope and fees are agreed separately.">本机生成草稿，不会自动发送。服务范围和费用沟通后确认。</span></p>
 <div class="outActions">
 <button type="button" id="copyBrief" disabled><span data-en="Copy brief">复制咨询需求</span></button>
 <a id="consultLink" href="https://metaver.vip/services#consult" target="_blank" rel="noopener noreferrer"><span data-en="Contact Andy">到官网咨询</span> ↗</a>
 </div>
 <div id="briefStatus" role="status"></div>
</dialog>
<footer class="credits fp-shell" id="contact">
  <div class="fp-contact">
    <div class="byline"><b>FreePhoto</b> <span data-en="by Andy">由 Andy 制作</span></div>
    <div class="follow">
      <a href="https://metaver.vip/" class="author-site fp-contact-website" target="_blank" rel="noopener noreferrer"><span data-en="Personal site">个人官网</span> <span aria-hidden="true">↗</span></a>
      <a href="https://www.a6no1.cn/" class="author-site" target="_blank" rel="noopener noreferrer"><span data-en="Company site">公司官网</span> <span aria-hidden="true">↗</span></a>
      <a href="https://a.a6no1.cn/" class="author-site" target="_blank" rel="noopener noreferrer"><span data-en="Awake Games">星觉游戏官网</span> <span aria-hidden="true">↗</span></a>
      <a href="https://game.a6no1.cn/" class="author-site" target="_blank" rel="noopener noreferrer"><span data-en="FreeGame hub">FreeGame 游戏站</span> <span aria-hidden="true">↗</span></a>
      <a href="https://x.com/AIPMAndy" class="author-site" target="_blank" rel="noopener noreferrer">X @AIPMAndy <span aria-hidden="true">↗</span></a>
      <a href="https://metaver.vip/services" class="author-site" target="_blank" rel="noopener noreferrer"><span data-en="Services">咨询合作</span> <span aria-hidden="true">↗</span></a>
      <a href="https://github.com/AIPMAndy/FreePhoto" target="_blank" rel="noopener noreferrer">GitHub <span aria-hidden="true">↗</span></a>
    </div>
    <div class="weixin">
      <span class="footer-wechat"><span data-en="WeChat ">微信：</span><strong id="fp-wechat-id">AIPMAndy</strong></span>
      <button type="button" id="fp-copy-wechat" data-copy-wechat data-wechat-id="AIPMAndy" class="fp-copy-wechat" aria-describedby="fp-wechat-id" data-en="Copy ID">复制微信号</button>
      <span role="status" aria-live="polite" data-copy-feedback id="fp-copy-status"></span>
    </div>
  </div>
</footer>"""

def patch_controls(target: Path) -> None:
    """Adapt UI-bound upstream hooks, keeping original encoding and download logic."""
    ui=target/'assets/js/ui.js'
    if not ui.exists():
        return
    source=ui.read_text(encoding='utf-8')
    source=source[:source.index('function setSlider(')] + '''function setSlider(value, id) {
  document.getElementById(id).value=value;
}

''' + source[source.index('function setLimitDimensions('):]
    source=source.replace('localStorage.setItem("configForm", JSON.stringify(configForm));','try { localStorage.setItem("configForm", JSON.stringify(configForm)); } catch {}')
    source=source.replace('const configForm = JSON.parse(localStorage.getItem("configForm"));', 'let configForm; try { configForm = JSON.parse(localStorage.getItem("configForm")); } catch {return;}')
    ui.write_text(source, encoding='utf-8')
    engine=target/'assets/js/compression.js'
    source=engine.read_text(encoding='utf-8')
    # HEIC libraries are over 6 MB combined. Keep them in the offline cache,
    # but only instantiate their decoders when a HEIC file reaches the queue.
    globals_file=target/'assets/js/global.js'
    g=globals_file.read_text(encoding='utf-8')
    g=g.replace('heicTo: window.HeicTo,','heicTo: null,').replace('libheif: ({ HeifDecoder } = libheif()),','libheif: null,')
    globals_file.write_text(g,encoding='utf-8')
    util=target/'assets/js/utilities.js'
    util.write_text(util.read_text(encoding='utf-8').replace('lib.heicTo.isHeic(file) && isHeicExt(file)','isHeicExt(file)'),encoding='utf-8')
    source=source.replace('  if (!isFileTypeSupported(file.type, file)) {','''  if (isHeicExt(file) || ['image/heif','image/heic'].includes(file.type)) {
    const request=state.controller;
    try { await loadHeicTools(); }
    catch (error) { if (request.signal.aborted || state.controller!==request) return; throw error; }
    if(request.signal.aborted || state.controller!==request)return;
  }
  if (!isFileTypeSupported(file.type, file)) {''')
    source=source.replace('ui.output.content.prepend(wrapper.firstChild);','''const card = wrapper.firstChild;
  ui.output.content.prepend(card);
  document.dispatchEvent(new CustomEvent("photoresult", {detail:{card,file,bytes:output.size}}));''')
    source=source.replace('  console.log("Input file: ", file);','')
    source=source.replace('  compressImageQueue();','  compressImageQueue().catch(failedPhoto);')
    source=source.replace('async function compressImageQueue() {','''function failedPhoto() {
  document.dispatchEvent(new Event("photofailure"));
  state.compressQueue.shift();
  state.compressProcessedCount++;
  compressImageQueue().catch(failedPhoto);
}

async function compressImageQueue() {''')
    source=source.replace('state.compressQueue.shift();\n    await compressImageQueue();','document.dispatchEvent(new Event("photofailure"));\n    state.compressProcessedCount++;\n    state.compressQueue.shift();\n    await compressImageQueue();')
    source=source.replace('.catch((error) => console.error(error.message))', '.catch(() => { if (state.isCompressing) document.dispatchEvent(new Event("photofailure")); })')
    source=source.replace('`Preparing<span', '`${document.documentElement.lang==="en"?"Preparing":"准备中"}<span')
    source=source.replace('`Optimizing "', '`${document.documentElement.lang==="en"?"Optimizing":"处理中"} "')
    source=source.replace('<span>Done!</span>','<span>${document.documentElement.lang==="en"?"Done":"完成"}</span>')
    # Report failed files at the picker, and let users retry immediately.
    source=source.replace('state.isCompressing = true;', '''state.isCompressing = true;
  document.dispatchEvent(new Event("photostart"));''',1)
    source=source.replace('if (isAllProcessed) {', '''if (isAllProcessed && document.getElementById("fileIssue").textContent) {
    resetUI();
    resetState();
    return;
  }
  if (isAllProcessed) {''')
    # Compute savings from raw byte counts, even for images under 1 KB.
    source=source.replace('const inputFileSize = parseFloat((file.size / 1024 / 1024).toFixed(3));','const inputFileSize = file.size;')
    source=source.replace('const outputFileSize = parseFloat((output.size / 1024 / 1024).toFixed(3));','const outputFileSize = output.size;')
    source+='''
// Classic scripts are intentional here: both bundled decoders expose browser globals.
let heicLoading;
function loadHeicTools(){
  if(heicLoading)return heicLoading;
  const load=name=>new Promise((resolve,reject)=>{
    const script=document.createElement('script');
    script.src=new URL('./assets/vendor/'+name+'.js',document.baseURI).href;
    script.onload=resolve;
    script.onerror=()=>{script.remove();reject(new Error('HEIC decoder unavailable'))};
    document.head.append(script);
  });
  heicLoading=(async()=>{
    if(!window.HeicTo)await load('heic-to');
    if(!window.libheif)await load('libheif');
    lib.heicTo=window.HeicTo;
    lib.libheif=window.libheif();
  })().catch(error=>{heicLoading=null;throw error});
  return heicLoading;
}
'''
    engine.write_text(source, encoding='utf-8')
    helpers=target/'assets/js/helpers.js'
    source=helpers.read_text(encoding='utf-8').replace('if (fileSizeInMB < 1) {','''if (fileSize < 1024) {
    fileSizeDisplay = fileSize + " B";
  } else if (fileSizeInMB < 1) {''')
    source=source.replace('</span>\n          <span class="image-output__item-filename-end">', '</span><span class="image-output__item-filename-end">')
    helpers.write_text(source, encoding='utf-8')
    events=target/'assets/js/events.js'
    source=events.read_text(encoding='utf-8').replace('behavior: "smooth"', 'behavior: matchMedia("(prefers-reduced-motion: reduce)").matches ? "instant" : "smooth"')
    events.write_text(source, encoding='utf-8')
    downloads=target/'assets/js/download.js'
    source=downloads.read_text(encoding='utf-8').replace('notice.textContent = message;', '''if (document.documentElement.lang==="en") {
    const counts=message.match(/[0-9]+/g);
    notice.textContent = counts ? `Downloaded ${counts[0]}, skipped ${counts[1]}. Retry skipped images separately.` : "Could not create ZIP. Check the images and retry.";
  } else notice.textContent = message;''')
    source=source.replace('await triggerDownload(zipBlob, finalName);','await triggerDownload(zipBlob, finalName);document.dispatchEvent(new Event("photozip"));')
    downloads.write_text(source, encoding='utf-8')


def enhance_website(target: Path) -> None:
    html_file = target / "index.html"
    source = html_file.read_text(encoding="utf-8")
    start = '<div class="content">'
    end = '<footer>'
    if source.count(start) != 1 or source.count(end) != 1:
        raise RuntimeError("Upstream DOM changed; cannot safely mount FreePhoto site")
    if '<nav class="top-nav">' in source:
        scripts=source.index('<script',source.index('</footer>'))
        source=source[:source.index('<body>')]+'<body>\n'+HERO+'\n'+WORKSPACE+'\n'+DETAILS+'\n'+source[scripts:]
        source=source.replace('<link rel="stylesheet" type="text/css" href="./assets/css/style.css" />','')
        source=source.replace('localStorage.setItem("theme", themeName);', 'try { localStorage.setItem("theme", themeName); } catch {}')
        source=source.replace('localStorage.getItem("theme") === "theme-dark"', 'document.documentElement.classList.contains("theme-dark")')
        source=source.replace('const theme = localStorage.getItem("theme") || "theme-light";','let theme = "theme-light"; try {theme = localStorage.getItem("theme") || theme;}catch{}')
        source=source.replace('await navigator.serviceWorker.register("./service-worker.js");','await navigator.serviceWorker.register("./service-worker.js").catch(()=>null);\n            if (!registration) return;')
        source=source.replace('if (!refreshing) {','if (!refreshing && !app.state.isCompressing && !app.state.outputImageCount) {')
        for library in ('heic-to','libheif'):
            tag=f'<script type="text/javascript" src="./assets/vendor/{library}.js"></script>'
            if tag not in source:
                raise RuntimeError(f'Expected HEIC decoder script missing: {library}')
            source=source.replace(tag,'')
        patch_controls(target)
    else:
        source=source.replace(start,HERO+'<div class="content" id="tool">',1).replace(end,DETAILS+end,1)
    marker='<link rel="stylesheet" href="./freephoto-theme.css" />'
    if source.count(marker) != 1:
        raise RuntimeError("Missing FreePhoto theme marker")
    source=source.replace(marker, marker + '\n    <link rel="stylesheet" href="./freephoto-site.css" />',1)
    source=re.sub(r'<meta\s+name="description"[^>]*>', '', source)
    source=re.sub(r'<title>.*?</title>', '<title data-en="Free Image Compressor 2026: Batch Compress, Resize &amp; Convert Locally | FreePhoto">免费在线压缩图片 2026：批量压缩、改尺寸、转格式，本地不上传｜FreePhoto</title>',source,flags=re.S)


    source = source.replace('</head>', '''<link rel="canonical" href="https://aipmandy.github.io/FreePhoto/" />
    <link rel="alternate" type="text/plain" href="https://aipmandy.github.io/FreePhoto/llms.txt" title="llms.txt" />
    <meta name="keywords" content="免费图片压缩,在线图片压缩,图片格式转换,WebP转换,HEIC转JPG,调整图片尺寸,批量压缩图片,去除EXIF,本地图片处理,FreePhoto" />
    <meta name="author" content="AI 酋长 Andy（刘佐立）" />
    <meta property="og:type" content="website" />
    <meta property="og:site_name" content="FreePhoto" />
    <meta property="og:locale" content="zh_CN" data-en-content="en_US">
    <meta property="og:url" content="https://aipmandy.github.io/FreePhoto/" />
    <meta property="og:title" content="免费在线压缩图片 2026：批量压缩、改尺寸、转格式｜FreePhoto" data-en-content="Free Image Compressor 2026: Batch Compress, Resize &amp; Convert Locally | FreePhoto">
    <meta property="og:description" content="FreePhoto 免费在线压缩图片：支持 JPG/PNG/WebP/HEIC，批量压缩、按最长边改尺寸、转格式并去除 EXIF；浏览器本地处理不上传，无水印、免注册。" data-en-content="Compress, resize and convert JPG, PNG, WebP and HEIC images in your browser. Batch processing, EXIF removal, no upload, no watermark and no signup.">
    <meta property="og:image" content="https://aipmandy.github.io/FreePhoto/freephoto-og.png" />
    <meta property="og:image:width" content="1200" />
    <meta property="og:image:height" content="630" />
    <meta property="og:image:alt" content="免费在线压缩图片 2026：批量压缩、改尺寸、转格式｜FreePhoto" data-en-content="Free Image Compressor 2026 | FreePhoto">
    <meta name="twitter:card" content="summary_large_image" />
    <meta name="twitter:title" content="免费在线压缩图片 2026：批量压缩、改尺寸、转格式｜FreePhoto" data-en-content="Free Image Compressor 2026 | FreePhoto">
    <meta name="twitter:description" content="FreePhoto 免费在线压缩图片：批量压缩、改尺寸、转格式并去除 EXIF；本地处理不上传，无水印、免注册。" data-en-content="Compress, resize and convert images locally in your browser with no upload, no watermark and no signup.">
    <meta name="twitter:image" content="https://aipmandy.github.io/FreePhoto/freephoto-og.png" />
    <meta name="twitter:creator" content="@AIPMAndy" />
    <script type="application/ld+json">{"@context": "https://schema.org", "@graph": [
      {"@type": ["WebApplication", "SoftwareApplication"], "@id": "https://aipmandy.github.io/FreePhoto/#app", "name": "FreePhoto", "url": "https://aipmandy.github.io/FreePhoto/", "image": "https://aipmandy.github.io/FreePhoto/freephoto-og.png", "description": "免费、本地、开源的图片工具箱：图片压缩、调整尺寸、格式转换与 EXIF 清理，图片在浏览器本地处理。", "applicationCategory": "MultimediaApplication", "operatingSystem": "Web", "inLanguage": ["zh-CN", "en"], "isAccessibleForFree": true, "offers": {"@type": "Offer", "price": "0", "priceCurrency": "CNY"}, "license": "https://www.gnu.org/licenses/gpl-3.0.html", "isBasedOn": "https://github.com/civilblur/mazanoke", "sameAs": ["https://github.com/AIPMAndy/FreePhoto"], "author": {"@id": "https://metaver.vip/#person"}, "publisher": {"@id": "https://www.a6no1.cn/#organization"}},
      {"@type": "Person", "@id": "https://metaver.vip/#person", "name": "AI 酋长 Andy", "alternateName": ["刘佐立", "AI Chief Andy", "Andy Liu", "AIPMAndy"], "url": "https://metaver.vip/", "sameAs": ["https://x.com/AIPMAndy", "https://github.com/AIPMAndy", "https://metaver.vip/"], "jobTitle": "星觉科技创始人", "worksFor": {"@id": "https://www.a6no1.cn/#organization"}},
      {"@type": "Organization", "@id": "https://www.a6no1.cn/#organization", "name": "上海安迪星觉科技有限公司", "url": "https://www.a6no1.cn/", "founder": {"@id": "https://metaver.vip/#person"}, "sameAs": ["https://a.a6no1.cn/", "https://game.a6no1.cn/", "https://k.a6no1.cn/"]},
      {"@type": "Article", "@id": "https://aipmandy.github.io/FreePhoto/#article", "headline": "免费在线压缩图片 2026：批量压缩、改尺寸、转格式", "description": "FreePhoto 免费在线压缩图片：批量压缩、改尺寸、转格式并去除 EXIF，浏览器本地处理不上传。", "inLanguage": "zh-CN", "datePublished": "2026-12-18", "dateModified": "2026-12-18", "author": {"@id": "https://metaver.vip/#person"}, "publisher": {"@id": "https://www.a6no1.cn/#organization"}, "mainEntityOfPage": {"@id": "https://aipmandy.github.io/FreePhoto/"}},
      {"@type": "FAQPage", "@id": "https://aipmandy.github.io/FreePhoto/#faq", "mainEntity": [{"@type": "Question", "name": "图片会发送到服务器吗？", "acceptedAnswer": {"@type": "Answer", "text": "产品图像处理逻辑运行在浏览器本地，不设文件上传接口。页面及依赖代码首次加载仍会通过网络传输；请在可信的部署来源使用。"}}, {"@type": "Question", "name": "支持哪些图片格式？", "acceptedAnswer": {"@type": "Answer", "text": "常见 JPG、PNG、WebP 图片可以直接处理。支持部分 HEIC、AVIF、GIF、SVG、TIFF 等图片输入，实际以浏览器和设备能力为准；部分动画只处理静态帧。"}}, {"@type": "Question", "name": "为什么图片压缩后反而更大？", "acceptedAnswer": {"@type": "Answer", "text": "取决于原图格式、清晰度、尺寸和输出编码方式。可尝试调整画质或选择 WebP；重要图片请保留原件并检查输出效果。"}}, {"@type": "Question", "name": "开源协议和项目来源是什么？", "acceptedAnswer": {"@type": "Answer", "text": "FreePhoto 基于 MAZANOKE 的 GPL-3.0 代码改造。感谢原作者 civilblur 及依赖项目贡献者。"}}, {"@type": "Question", "name": "FreePhoto 和 FreeKit 是什么关系？", "acceptedAnswer": {"@type": "Answer", "text": "FreePhoto 是独立图片工具站；k.a6no1.cn 的 FreeKit 是免费工具总目录，还收录截图打码 FreeRedact 与 JSONL 校验 FreeJSONL。"}}]}
    ]}</script>
  <meta name="description" content="免费批量压缩照片、转换 JPG、PNG、WebP 和 ICO，按最长边缩放。浏览器本地处理，可对比结果、打包下载。" data-en-content="Batch-compress and resize images in your browser. Compare the results, convert to JPG, PNG, WebP or ICO and download a ZIP.">
<meta property="og:locale:alternate" content="en_US" data-en-content="zh_CN">
</head>''', 1)
    source = source.replace('href="./assets/images/favicon-32x32.png"', 'href="./freephoto-mark.svg"')
    source = source.replace('href="./assets/images/favicon-16x16.png"', 'href="./freephoto-mark.svg"')
    source = source.replace('href="./assets/images/apple-touch-icon.png"', 'href="./freephoto-apple-touch-icon.png"')
    marker = '<script defer src="./freephoto-i18n.js"></script>'
    if source.count(marker) != 1:
        raise RuntimeError("FreePhoto localization script marker missing")
    source = source.replace(marker, marker + '\n    <script defer src="./freephoto-contact.js"></script>', 1)
    html_file.write_text(source, encoding="utf-8")
    (target / "freephoto-mark.svg").write_text("""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 36 36"><rect width="36" height="36" rx="10" fill="#284fe6"/><circle cx="25" cy="11" r="4" fill="#ffca76"/><path d="M4 26L14 11L26 28H6Z" fill="white"/><path d="M15 28L25 17L33 28Z" fill="#90daff"/></svg>""",encoding="utf-8")
    shutil.copy2(Path(__file__).with_name("freephoto-site.css"), target / "freephoto-site.css")
    shutil.copy2(Path(__file__).with_name("freephoto-contact.js"), target / "freephoto-contact.js")
    service_worker = target / "service-worker.js"
    if service_worker.exists():
        sw=service_worker.read_text(encoding="utf-8")
        marker='"./freephoto-theme.css",'
        if marker not in sw:
            raise RuntimeError("Required PWA asset list entry missing")
        service_worker.write_text(sw.replace(marker, marker + '\n  "./freephoto-site.css",\n  "./freephoto-contact.js",', 1),encoding="utf-8")
    (target / "robots.txt").write_text("User-agent: *\nAllow: /\nUser-agent: GPTBot\nUser-agent: OAI-SearchBot\nUser-agent: ClaudeBot\nUser-agent: PerplexityBot\nUser-agent: Google-Extended\nAllow: /\nSitemap: https://aipmandy.github.io/FreePhoto/sitemap.xml\n",encoding="utf-8")
    (target / "sitemap.xml").write_text('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n<url><loc>https://aipmandy.github.io/FreePhoto/</loc><lastmod>2026-12-18</lastmod><changefreq>weekly</changefreq><priority>1.0</priority></url>\n</urlset>\n',encoding="utf-8")
    shutil.copyfile(Path(__file__).with_name("llms.txt"), target / "llms.txt")
    for asset in ("freephoto-og.png", "freephoto-apple-touch-icon.png"):
        shutil.copy2(Path(__file__).with_name(asset), target / asset)
    (target / ".nojekyll").write_text("",encoding="utf-8")
    manifest_path=target/"manifest.json"
    info=json.loads(manifest_path.read_text(encoding="utf-8"))
    info["icons"].append({"src":"./freephoto-mark.svg","sizes":"any","type":"image/svg+xml"})
    manifest_path.write_text(json.dumps(info,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
