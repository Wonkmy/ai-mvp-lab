import Phaser from 'phaser';
import './style.css';

class MainScene extends Phaser.Scene {
  player!: Phaser.Physics.Arcade.Sprite;
  enemies!: Phaser.Physics.Arcade.Group;
  cursors!: Phaser.Types.Input.Keyboard.CursorKeys;
  scoreText!: Phaser.GameObjects.Text;
  stateText!: Phaser.GameObjects.Text;
  score = 0;
  ended = false;

  create() {
    this.cameras.main.setBackgroundColor('#141821');

    this.add.text(20, 18, '__PROJECT_NAME__', { fontSize: '24px', color: '#ffffff' });
    this.add.text(20, 50, '目标：躲避红块，坚持拿到 100 分', { fontSize: '14px', color: '#aeb7c8' });

    this.player = this.physics.add.sprite(120, 260, '').setDisplaySize(34, 34);
    this.player.setCollideWorldBounds(true);
    this.player.setTint(0x4ade80);

    this.enemies = this.physics.add.group();
    this.cursors = this.input.keyboard!.createCursorKeys();
    this.scoreText = this.add.text(20, 80, 'Score: 0', { fontSize: '18px', color: '#ffffff' });
    this.stateText = this.add.text(260, 235, '', { fontSize: '26px', color: '#ffffff' }).setOrigin(0.5);

    this.time.addEvent({ delay: 700, loop: true, callback: () => this.spawnEnemy() });

    // 核心闭环：碰撞失败，分数达标成功。
    this.physics.add.overlap(this.player, this.enemies, () => this.finish('失败，按 R 重来'));

    this.input.keyboard!.on('keydown-R', () => this.scene.restart());
  }

  update(_: number, delta: number) {
    if (this.ended) return;

    const speed = 240;
    this.player.setVelocity(0);
    if (this.cursors.left.isDown) this.player.setVelocityX(-speed);
    if (this.cursors.right.isDown) this.player.setVelocityX(speed);
    if (this.cursors.up.isDown) this.player.setVelocityY(-speed);
    if (this.cursors.down.isDown) this.player.setVelocityY(speed);

    this.score += delta * 0.02;
    this.scoreText.setText(`Score: ${Math.floor(this.score)}`);
    if (this.score >= 100) this.finish('成功，按 R 重来');
  }

  spawnEnemy() {
    if (this.ended) return;
    const y = Phaser.Math.Between(80, 500);
    const enemy = this.physics.add.sprite(860, y, '').setDisplaySize(38, 38).setTint(0xef4444);
    enemy.setVelocityX(Phaser.Math.Between(-260, -160));
    this.enemies.add(enemy);
  }

  finish(text: string) {
    this.ended = true;
    this.physics.pause();
    this.stateText.setText(text);
  }
}

new Phaser.Game({
  type: Phaser.AUTO,
  parent: 'app',
  width: 900,
  height: 540,
  physics: { default: 'arcade' },
  scene: MainScene
});

