import React, { useState } from 'react';
import { createRoot } from 'react-dom/client';
import './style.css';

function App() {
  const [input, setInput] = useState('一个可以快速验证游戏点子的工具');
  const [items, setItems] = useState<string[]>([]);

  function generate() {
    // 核心闭环：输入一个想法，立即拆成可验证动作。
    setItems([
      `一句话钩子：${input}`,
      '第一个 MVP：只做一个最小操作反馈',
      '验证视频：录 10 秒，让用户一眼看懂',
      '判断指标：是否有人收藏、评论、追问'
    ]);
  }

  return (
    <main>
      <section className="panel">
        <h1>__PROJECT_NAME__</h1>
        <textarea value={input} onChange={(event) => setInput(event.target.value)} />
        <button onClick={generate}>生成验证清单</button>
      </section>

      <section className="result">
        {items.map((item) => (
          <div className="row" key={item}>{item}</div>
        ))}
      </section>
    </main>
  );
}

createRoot(document.querySelector('#root')!).render(<App />);

