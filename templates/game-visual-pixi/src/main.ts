import { Application, Graphics, Text } from 'pixi.js';
import './style.css';

const app = new Application();
await app.init({ width: 900, height: 540, background: '#10131a', antialias: true });
document.querySelector('#app')!.appendChild(app.canvas);

const title = new Text({ text: '__PROJECT_NAME__', style: { fill: '#ffffff', fontSize: 24 } });
title.position.set(20, 18);
app.stage.addChild(title);

const hint = new Text({ text: '点击任意位置制造能量波，验证视觉反馈是否有记忆点', style: { fill: '#aeb7c8', fontSize: 14 } });
hint.position.set(20, 52);
app.stage.addChild(hint);

const core = new Graphics().circle(0, 0, 42).fill('#38bdf8');
core.position.set(450, 270);
app.stage.addChild(core);

const rings: Graphics[] = [];

app.canvas.addEventListener('pointerdown', (event) => {
  const rect = app.canvas.getBoundingClientRect();
  const x = event.clientX - rect.left;
  const y = event.clientY - rect.top;

  // 核心闭环：一次点击立刻产生可录屏的视觉反馈。
  const ring = new Graphics().circle(0, 0, 8).stroke({ color: '#facc15', width: 4 });
  ring.position.set(x, y);
  rings.push(ring);
  app.stage.addChild(ring);
});

app.ticker.add((ticker) => {
  core.rotation += ticker.deltaTime * 0.03;
  core.scale.set(1 + Math.sin(performance.now() / 180) * 0.08);

  for (let i = rings.length - 1; i >= 0; i--) {
    const ring = rings[i];
    ring.scale.x += 0.04;
    ring.scale.y += 0.04;
    ring.alpha -= 0.018;
    if (ring.alpha <= 0) {
      app.stage.removeChild(ring);
      rings.splice(i, 1);
    }
  }
});

