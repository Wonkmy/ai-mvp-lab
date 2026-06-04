import './style.css';

let count = 0;
const button = document.querySelector<HTMLButtonElement>('#join')!;
const countText = document.querySelector<HTMLSpanElement>('#count')!;

button.addEventListener('click', () => {
  // 核心闭环：点击预约，先验证用户是否愿意行动。
  count += 1;
  countText.textContent = `${count} 人已预约`;
  button.textContent = '已记录';
});

