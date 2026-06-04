import './style.css';

let score = 0;
const button = document.querySelector<HTMLButtonElement>('#tap')!;
const scoreText = document.querySelector<HTMLElement>('#score')!;

button.addEventListener('click', () => {
  // 核心闭环：一次触摸必须产生明确反馈。
  score += 1;
  scoreText.textContent = String(score);
  document.body.style.setProperty('--pulse', `${Math.min(score * 8, 80)}px`);
});

