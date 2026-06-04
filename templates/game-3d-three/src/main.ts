import * as THREE from 'three';
import './style.css';

const scene = new THREE.Scene();
scene.background = new THREE.Color('#10131a');

const camera = new THREE.PerspectiveCamera(60, window.innerWidth / window.innerHeight, 0.1, 100);
camera.position.set(0, 5, 8);
camera.lookAt(0, 0, 0);

const renderer = new THREE.WebGLRenderer({ antialias: true });
renderer.setSize(window.innerWidth, window.innerHeight);
document.body.appendChild(renderer.domElement);

scene.add(new THREE.HemisphereLight('#ffffff', '#334155', 2.2));

const floor = new THREE.Mesh(
  new THREE.BoxGeometry(12, 0.2, 12),
  new THREE.MeshStandardMaterial({ color: '#263244' })
);
floor.position.y = -0.15;
scene.add(floor);

const player = new THREE.Mesh(
  new THREE.BoxGeometry(0.7, 0.7, 0.7),
  new THREE.MeshStandardMaterial({ color: '#4ade80' })
);
player.position.y = 0.35;
scene.add(player);

const obstacles: THREE.Mesh[] = [];
for (let i = 0; i < 7; i++) {
  const block = new THREE.Mesh(
    new THREE.BoxGeometry(0.8, 0.8, 0.8),
    new THREE.MeshStandardMaterial({ color: '#ef4444' })
  );
  block.position.set(Math.random() * 10 - 5, 0.4, Math.random() * 10 - 5);
  obstacles.push(block);
  scene.add(block);
}

const keys = new Set<string>();
window.addEventListener('keydown', (event) => keys.add(event.key.toLowerCase()));
window.addEventListener('keyup', (event) => keys.delete(event.key.toLowerCase()));

function animate() {
  requestAnimationFrame(animate);

  const speed = 0.07;
  if (keys.has('a')) player.position.x -= speed;
  if (keys.has('d')) player.position.x += speed;
  if (keys.has('w')) player.position.z -= speed;
  if (keys.has('s')) player.position.z += speed;

  player.position.x = THREE.MathUtils.clamp(player.position.x, -5.5, 5.5);
  player.position.z = THREE.MathUtils.clamp(player.position.z, -5.5, 5.5);

  // 核心闭环：靠近障碍会变色，快速判断空间躲避是否成立。
  const hit = obstacles.some((block) => block.position.distanceTo(player.position) < 0.9);
  (player.material as THREE.MeshStandardMaterial).color.set(hit ? '#facc15' : '#4ade80');

  for (const block of obstacles) block.rotation.y += 0.015;
  renderer.render(scene, camera);
}

window.addEventListener('resize', () => {
  camera.aspect = window.innerWidth / window.innerHeight;
  camera.updateProjectionMatrix();
  renderer.setSize(window.innerWidth, window.innerHeight);
});

animate();

