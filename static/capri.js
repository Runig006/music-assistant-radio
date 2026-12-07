// Capri listening with headphones. Drawings and timing come from CapriCore
// (assets/default/capri-music-v1, apps/desktop/renderer/music-animation.mjs):
// the body moves as held drawings on twos and the notes float on their own clock.
(() => {
  const canvas = document.getElementById('capri');
  const ctx = canvas.getContext('2d');
  // crop of the 1254x1254 drawing: the floor pose plus room above for the notes
  const CX = 150, CY = 60, W = 950, H = 1110;
  const ANCHOR = [627, 1166];
  const EMITTERS = [[536, 626], [729, 596]];
  const BPM = 110;
  const HOLD = 1000 / 12;
  const NOTE_LIFE = 2600;
  const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

  const scale = Math.min(2, window.devicePixelRatio || 1) * 0.5;
  canvas.width = Math.round(W * scale);
  canvas.height = Math.round(H * scale);

  const load = (src) => new Promise((ok) => { const i = new Image(); i.onload = () => ok(i); i.src = src; });
  const body = load('assets/capri-music-floor.png');
  const notes = Promise.all(['01-eighth-cyan', '02-beamed-lime', '03-quarter-pink', '04-sixteenth-violet']
    .map((n) => load('assets/' + n + '.png')));

  let playing = false;
  let amount = 0;
  let last = null;
  let nextBeat = 0;
  let noteIndex = 0;
  const live = [];

  window.capriPlaying = (value) => { playing = !!value; };

  Promise.all([body, notes]).then(([img, noteImgs]) => {
    const frame = (now) => {
      const dt = last === null ? 0 : Math.min(250, now - last);
      last = now;
      const target = playing && !reduced ? 1 : 0;
      amount += (target - amount) * (1 - Math.exp(-dt / (target ? 180 : 210)));

      // body: held drawings, one new pose every 1/12 s
      const held = Math.floor(now / HOLD) * HOLD;
      const beats = held * BPM / 60000;
      const angle = amount * 0.035 * Math.sin(Math.PI * beats);
      const dy = -amount * 12 * Math.abs(Math.sin(Math.PI * beats));

      // notes: one per beat from alternating headphones
      const beatNow = now * BPM / 60000;
      if (amount > 0.5 && beatNow >= nextBeat) {
        nextBeat = Math.floor(beatNow) + 1;
        const [ex, ey] = EMITTERS[noteIndex % 2];
        live.push({ born: now, x: ex, y: ey, img: noteImgs[noteIndex % 4], side: noteIndex % 2 ? 1 : -1, seed: Math.random() });
        noteIndex++;
      } else if (amount <= 0.5) {
        nextBeat = Math.ceil(beatNow);
      }

      ctx.setTransform(scale, 0, 0, scale, 0, 0);
      ctx.clearRect(0, 0, W, H);

      ctx.save();
      ctx.translate(ANCHOR[0] - CX, ANCHOR[1] - CY + dy);
      ctx.rotate(angle);
      ctx.drawImage(img, -ANCHOR[0], -ANCHOR[1]);
      ctx.restore();

      for (let i = live.length - 1; i >= 0; i--) {
        const n = live[i];
        const t = (now - n.born) / NOTE_LIFE;
        if (t >= 1) { live.splice(i, 1); continue; }
        const ease = 1 - Math.pow(1 - t, 2);
        const x = n.x + n.side * (60 + 50 * n.seed) * ease + Math.sin(t * 6 + n.seed * 6) * 14;
        const y = n.y - 380 * ease;
        const size = 90 + 40 * Math.sin(Math.PI * Math.min(1, t * 1.4));
        ctx.save();
        ctx.globalAlpha = Math.min(1, t * 6) * (1 - Math.pow(t, 3));
        ctx.translate(x - CX, y - CY);
        ctx.rotate(n.side * 0.25 * Math.sin(t * 4));
        ctx.drawImage(n.img, -size / 2, -size / 2, size, size);
        ctx.restore();
      }
      requestAnimationFrame(frame);
    };
    requestAnimationFrame(frame);
  });
})();
