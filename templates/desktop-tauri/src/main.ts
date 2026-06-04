import './style.css';

const note = document.querySelector<HTMLTextAreaElement>('#note')!;
const status = document.querySelector<HTMLElement>('#status')!;
const save = document.querySelector<HTMLButtonElement>('#save')!;

save.addEventListener('click', () => {
  // MVP 阶段先用 localStorage 模拟真实保存，避免过早接复杂文件系统。
  localStorage.setItem('mvp-note', note.value);
  status.textContent = `已保存：${new Date().toLocaleTimeString()}`;
});

note.value = localStorage.getItem('mvp-note') || note.value;

