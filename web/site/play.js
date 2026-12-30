// Downloads the engine and game, keeps them in the browser, and starts the game.
// The file list, sizes and versions come from manifest.json (web/build_web.py).
'use strict';
(() => {
  const CACHE = 'larrys-mind', CONFIG = '/home/web_user/.config/gzdoom/gzdoom.ini', SAVES = '/savestate.gz';
  const $ = (id) => document.getElementById(id);
  const query = new URLSearchParams(location.search);
  const LOW = ['+vid_scalefactor', '0.5', '+gl_lights', '0', '+cl_maxdecals', '32', '+r_maxparticles', '300', '+snd_channels', '24'];
  let manifest, ready = false;

  const say = (text, bad) => { $('status').textContent = text; $('status').className = bad ? 'err' : ''; };
  const mb = (n) => Math.round(n / 1048576) + ' MB';
  let toastTimer;
  function toast(text) {
    $('toast').textContent = text; $('toast').style.display = 'block';
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { $('toast').style.display = 'none'; }, 2500);
  }

  // Saves and settings live in IndexedDB.
  function db(mode, work) {
    return new Promise((done, fail) => {
      const open = indexedDB.open('larrys-mind', 1);
      open.onupgradeneeded = () => open.result.createObjectStore('kv');
      open.onerror = () => fail(open.error);
      open.onsuccess = () => {
        const tx = open.result.transaction('kv', mode), request = work(tx.objectStore('kv'));
        tx.oncomplete = () => { open.result.close(); done(request.result); };
        tx.onerror = tx.onabort = () => fail(tx.error);
      };
    });
  }
  const load = (key) => db('readonly', (s) => s.get(key)).catch(() => undefined);
  const store = (key, value) => db('readwrite', (s) => s.put(value, key));

  // Cache Storage only exists on https (and localhost). Without it the
  // browser's normal cache is used.
  const openCache = async () => { try { return await caches.open(CACHE); } catch { return null; } };
  const parts = () => manifest.files.flatMap((f) => f.parts);
  const address = (part) => part.url + '?v=' + part.hash;

  async function fetchPart(cache, part, target, offset, tick) {
    for (let attempt = 1; ; attempt++) {
      let got = 0;
      try {
        let response = cache && await cache.match(address(part));
        const saved = !!response;
        if (!response) response = await fetch(address(part));
        if (!response.ok) throw new Error('HTTP ' + response.status);
        const reader = response.body.getReader();
        for (;;) {
          const { done, value } = await reader.read();
          if (done) break;
          if (got + value.length > part.size) throw new Error('wrong size');
          target.set(value, offset + got); got += value.length; tick(value.length);
        }
        if (got !== part.size) throw new Error('wrong size');
        if (cache && !saved) {
          const copy = new Response(target.slice(offset, offset + got));
          await cache.put(address(part), copy).catch((e) => console.warn('Not kept for next time:', e));
        }
        return;
      } catch (error) {
        tick(-got);
        if (cache) await cache.delete(address(part));
        if (attempt === 3) throw new Error(`Could not download ${part.url} (${error.message}). Check your connection and try again.`);
      }
    }
  }

  async function download() {
    const cache = await openCache(), all = parts();
    const total = all.reduce((n, p) => n + p.size, 0);
    let done = 0;
    $('bar').style.visibility = 'visible';
    const tick = (n) => {
      done += n;
      $('fill').style.width = (done / total * 100) + '%';
      say(`Loading ${mb(done)} of ${mb(total)}`);
    };
    const files = {}, queue = [];
    for (const file of manifest.files) {
      files[file.name] = new Uint8Array(file.size);
      let offset = 0;
      for (const part of file.parts) { queue.push([part, files[file.name], offset]); offset += part.size; }
    }
    const worker = async () => { for (let job; (job = queue.shift());) await fetchPart(cache, ...job, tick); };
    await Promise.all([worker(), worker(), worker()]);
    if (cache) {   // forget files from older versions
      const keep = new Set(all.map((p) => new URL(address(p), location.href).href));
      for (const request of await cache.keys()) if (!keep.has(request.url)) cache.delete(request);
    }
    navigator.storage?.persist?.().catch(() => {});
    return files;
  }

  function boot(files) {
    return new Promise((resolve, reject) => {
      window.Module = {
        noInitialRun: true, canvas: $('canvas'),
        print: (t) => console.log(t), printErr: (t) => console.log(t),
        getPreloadedPackage: () => files['gzdoom.data'].buffer,
        instantiateWasm: (imports, receive) => {
          WebAssembly.instantiate(files['gzdoom.wasm'], imports).then((r) => receive(r.instance), reject);
          return {};
        },
        onRuntimeInitialized: resolve,
        onAbort: (why) => reject(new Error('The engine stopped: ' + why)),
      };
      window.PVDraw.install($('canvas'));
      const script = document.createElement('script');
      script.src = address(manifest.script);
      script.onerror = () => reject(new Error('Could not load the engine.'));
      document.body.append(script);
    });
  }

  function write(path, bytes) {
    const stream = FS.open(path, 'w');
    FS.write(stream, bytes, 0, bytes.length, 0, true);   // hand the buffer over without copying
    FS.close(stream);
  }

  async function play() {
    $('play').disabled = true;
    $('play').textContent = 'LOADING';
    localStorage.setItem('lm-quality', $('quality').value);
    let booted = false;
    try {
      const files = await download();
      say('Starting');
      booted = true;
      await boot(files);
      write('/freedoom2.wad', files['freedoom2.wad']);
      write('/LarrysMind.pk3', files['LarrysMind.pk3']);
      for (const name in files) delete files[name];
      FS.mkdirTree(CONFIG.slice(0, CONFIG.lastIndexOf('/')));
      const config = await load('config');
      FS.writeFile(CONFIG, config || await (await fetch(address(manifest.config))).text());
      const saves = await load('saves');   // before the menus first list them
      if (saves) { FS.writeFile(SAVES, saves); Module._neil_unserialize(); }
      const low = $('quality').value === 'low';
      FS.writeFile('/config.txt', (low ? '1' : '0') + '\r\n');   // engine's low-memory switch
      let args = ['-iwad', '/freedoom2.wad', '-file', '/LarrysMind.pk3', '-noautoload', '+vid_fullscreen', '0',
        '+r_ticstability', '0', '+gl_seamless', '1', ...(low ? LOW : ['+vid_scalefactor', '1', '+gl_lights', '1'])];
      if (!config) args.push('+set', 'skill', '2');
      if (query.has('args')) args = args.concat(query.get('args').split(' ').filter(Boolean));   // testing
      document.body.classList.add('playing');
      window.dispatchEvent(new Event('resize'));
      Module.callMain(args);
      $('canvas').focus();
      for (const wait of [0, 100, 1000]) setTimeout(() => window.dispatchEvent(new Event('resize')), wait);
    } catch (error) {
      console.error(error);
      document.body.classList.remove('playing');
      say(error.message || String(error), true);
      $('play').textContent = 'TRY AGAIN';
      $('play').disabled = false;
      if (booted) $('play').onclick = () => location.reload();
    }
  }

  // Called by the engine.
  window.myApp = {
    loggedIn: false,
    onGameReady() { ready = true; },
    LoadStateEvent() {},
    onGameSaved() { if (ready) Module._neil_serialize(); },
    SaveStateEvent(ok) {
      if (!ok) return toast('That save could not be kept');
      store('saves', FS.readFile(SAVES)).then(() => toast('Saved in this browser'), () => toast('That save could not be kept'));
    },
    onConfigWritten() { store('config', FS.readFile(CONFIG)).catch(() => {}); },
    toggleFullscreen() {
      if (document.fullscreenElement) document.exitFullscreen(); else $('game').requestFullscreen?.();
      $('canvas').focus();
    },
  };

  async function start() {
    $('full').onclick = window.myApp.toggleFullscreen;
    $('canvas').oncontextmenu = () => false;
    document.addEventListener('pointerlockchange', () => { $('tools').hidden = !!document.pointerLockElement; });
    document.addEventListener('fullscreenchange', () => window.dispatchEvent(new Event('resize')));
    const slow = (navigator.deviceMemory || 8) <= 4 || (navigator.hardwareConcurrency || 4) <= 2;
    $('quality').value = localStorage.getItem('lm-quality') || (slow ? 'low' : 'high');
    if (!window.WebAssembly || !document.createElement('canvas').getContext('webgl2')) {
      $('play').textContent = 'CANNOT RUN HERE';
      return say('This browser cannot show 3D graphics. Try an up-to-date Chrome, Edge or Firefox.', true);
    }
    try {
      const response = await fetch('manifest.json', { cache: 'no-cache' });
      if (!response.ok) throw new Error('HTTP ' + response.status);
      manifest = await response.json();
    } catch (error) {
      return say('The game files are missing from this site (' + error.message + ').', true);
    }
    const cache = await openCache();
    const saved = cache && (await Promise.all(parts().map((p) => cache.match(address(p))))).every(Boolean);
    if (!saved) say(`The first visit downloads ${mb(parts().reduce((n, p) => n + p.size, 0))}. After that it starts from this computer.`);
    $('play').textContent = 'PLAY';
    $('play').disabled = false;
    $('play').onclick = play;
  }
  start();
})();
