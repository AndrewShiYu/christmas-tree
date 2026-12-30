// Original site soundtrack, never loads music from a third-party server.
export function setupGalaxyMusic(canvas) {
  const audio = document.getElementById('galaxy-bgm');
  const button = document.getElementById('galaxy-music');
  let explicitlyPaused=false, starting=false, disposed=false;
  if(!audio || !button) return;
  audio.volume=.58;
  const sync=()=> {
    const active=!audio.paused&&!audio.ended;
    button.setAttribute('aria-pressed',String(active));
    button.textContent=active?'♫ 暂停音乐':'♫ 播放音乐';
    button.setAttribute('aria-label',active?'暂停原创配乐《冬夜星光》':'播放原创配乐《冬夜星光》');
  };
  async function start() {
    if(starting||disposed||!audio.paused)return;
    starting=true;
    try{await audio.play();}catch{button.title='浏览器需要你的轻触，点击播放音乐重试';}
    finally{starting=false;sync();}
  }
  button.addEventListener('click',()=>{
    if(!audio.paused||starting){explicitlyPaused=true;audio.pause();sync();}
    else{explicitlyPaused=false;start();}
  });
  // A deliberate first press on the canvas also starts the score, respecting browser autoplay restrictions.
  canvas.addEventListener('pointerup',()=>{if(!explicitlyPaused)start();});
  for(const event of ['play','playing','pause','ended','error'])audio.addEventListener(event,sync);
  document.addEventListener('visibilitychange',()=>{if(document.hidden)audio.pause();});
  window.addEventListener('pagehide',()=>{audio.pause();disposed=true;},{once:true});
  sync();
}
