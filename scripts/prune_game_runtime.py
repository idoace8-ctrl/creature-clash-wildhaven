from pathlib import Path
import re


def require_replace(text, old, new, label):
    if old not in text:
        if not new or new in text: return text
        raise RuntimeError(f"Expected block not found: {label}")
    if text.count(old)!=1: raise RuntimeError(f"Expected one block for {label}, got {text.count(old)}")
    return text.replace(old, "", 1) if new == "" else text.replace(old, new, 1)

def remove_line(text,line,label):
    if line not in text: return text
    if text.count(line)!=1: raise RuntimeError(f"Expected one line for {label}, got {text.count(line)}")
    return text.replace(line, "", 1)

def prune_game_runtime(root: Path):
    root = Path(root)
    changes=[]
    game_path=root/'src/app/GameApp.ts'
    game=game_path.read_text(encoding='utf-8')
    for line,label in [
      ("import { importedLocalPointToWorld } from '../creatures/CompanionFollowMath';\n", 'Aquoris world-point import'),
      ("import { AquorisAsset } from '../creatures/AquorisAsset';\n", 'Aquoris loader import'),
      ("import { AquorisAbilityKit, PRACTICE_SENTINEL_DAMAGE, PRACTICE_TARGET_MAX_HP, PlayerVitals, TrainingTargetVitals } from '../gameplay/SupportCombat';\n", 'legacy combat import'),
      ("import { AquorisVisualEffects } from '../gameplay/AquorisVisualEffects';\n", 'Aquoris effects import'),
      ("import { TrainingSentinelVisual } from '../gameplay/TrainingSentinelVisual';\n", 'training sentinel import'),
    ]: game=remove_line(game,line,label)
    player_import="import { PlayerVitals } from '../gameplay/PlayerVitals';\n"
    while game.count(player_import) > 1: game=game.replace(player_import,'',1)
    if player_import not in game:
      game=game.replace("import { GAME_CONFIG } from '../core/GameConfig';\n", "import { GAME_CONFIG } from '../core/GameConfig';\n"+player_import,1)
    for line,label in [
      ('  private readonly targetVitals: TrainingTargetVitals;\n','target vitals field'),
      ('  private readonly aquorisKit = new AquorisAbilityKit();\n','Aquoris ability field'),
      ('  private readonly sentinel: TrainingSentinelVisual;\n','training sentinel field'),
      ('  private readonly effects: AquorisVisualEffects;\n','Aquoris effects field'),
      ('  private aquoris: AquorisAsset | null = null;\n','Aquoris asset field'),
      ('  private readonly aquorisActions: HTMLElement;\n','Aquoris actions field'),
      ('  private readonly aquorisHealButton: HTMLButtonElement;\n','Aquoris heal button field'),
      ('  private readonly aquorisPulseButton: HTMLButtonElement;\n','Aquoris pulse button field'),
      ('  private readonly aquorisBondButton: HTMLButtonElement;\n','Aquoris bond button field'),
      ('  private readonly healCallback: () => void;\n','heal callback field'),
      ('  private readonly pulseCallback: () => void;\n','pulse callback field'),
      ('  private readonly aquorisBondCallback: () => void;\n','Aquoris bond callback field'),
      ('  private downedRemaining = 0;\n','downed countdown field'),
      ('  private sentinelWasTelegraphing = false;\n','sentinel telegraph field'),
    ]: game=remove_line(game,line,label)
    game=remove_line(game,'    this.targetVitals = new TrainingTargetVitals(PRACTICE_TARGET_MAX_HP, saved?.target.hp ?? PRACTICE_TARGET_MAX_HP);\n','target vitals initialization')
    game=require_replace(game,'    this.sentinel = new TrainingSentinelVisual(this.scene);\n    this.effects = new AquorisVisualEffects(this.scene);\n    this.syncCombatHud();\n', '    this.hud.setPlayerHp(this.vitals.currentHp, this.vitals.maxHp);\n','remove training enemy setup')
    aquoris_setup='''    this.aquorisActions = requiredElement('aquoris-actions');
    this.aquorisHealButton = requiredButton('aquoris-heal-button');
    this.aquorisPulseButton = requiredButton('aquoris-pulse-button');
    this.aquorisBondButton = requiredButton('aquoris-bond-button');
    this.healCallback = () => this.castHeal();
    this.pulseCallback = () => this.castWaterPulse();
    this.aquorisBondCallback = () => this.playAquorisBond();
    this.aquorisHealButton.addEventListener('click', this.healCallback);
    this.aquorisPulseButton.addEventListener('click', this.pulseCallback);
    this.aquorisBondButton.addEventListener('click', this.aquorisBondCallback);

'''
    game=require_replace(game,aquoris_setup,'','remove Aquoris controls')
    game=require_replace(game,"      : saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'Joystick ile hareket et · Aquoris destek yeteneklerini dene');", "      : saved ? 'Kayıt yüklendi · Wildhaven keşfine devam et' : 'Joystick ile hareket et · Zephyra sana eşlik ediyor');", 'replace Aquoris startup status')
    for line,label in [
      ('    this.aquorisHealButton.removeEventListener(\'click\', this.healCallback);\n','remove heal listener'),
      ('    this.aquorisPulseButton.removeEventListener(\'click\', this.pulseCallback);\n','remove pulse listener'),
      ('    this.aquorisBondButton.removeEventListener(\'click\', this.aquorisBondCallback);\n','remove bond listener'),
      ('    this.aquoris?.dispose();\n    this.aquoris = null;\n','dispose Aquoris'),
      ('    this.effects.dispose();\n','dispose Aquoris effects'),
      ('    this.sentinel.dispose();\n','dispose training sentinel'),
    ]:
      if '\n' in line and line.startswith('    this.aquoris?.dispose'):
        game=require_replace(game,line,'','Aquoris cleanup')
      else: game=remove_line(game,line,label)
    loader='''  private loadCompanions(): void {
    void ZephyraCompanion.load(this.scene).then((companion) => {
      if (this.disposed) { companion.dispose(); return; }
      this.zephyra = companion;
      this.zephyraActions.classList.remove('hidden');
      this.hud.setStatus('Zephyra rüzgâr kanadında sana eşlik ediyor');
    }).catch((error: unknown) => {
      if (this.disposed) return;
      console.error('[CREATURE CLASH] Zephyra GLB yükleme hatası:', error);
      this.hud.setStatus('Zephyra modeli yüklenemedi · asset yolu kontrol edilmeli');
    });
  }

'''
    pattern=r'  private loadCompanions\(\): void \{.*?\n  \}\n\n(?=  private renderFrame\(\): void \{)'
    if re.search(pattern,game,re.S): game=re.sub(pattern,loader,game,count=1,flags=re.S)
    elif loader not in game: raise RuntimeError('Could not replace companion loader')
    render='''  private renderFrame(): void {
    if (this.disposed || this.paused) return;
    const deltaSeconds = Math.min((this.engine.getDeltaTime() || 16.67) / 1000, GAME_CONFIG.targetFrameDelta);
    const controls = this.input.read();
    this.playerController.update(deltaSeconds, controls, this.camera, this.world.obstacles);
    const playerPosition = this.player.root.position;
    this.camera.target.x = playerPosition.x;
    this.camera.target.y = 1.15;
    this.camera.target.z = playerPosition.z;
    this.zephyra?.update(deltaSeconds, playerPosition.x, playerPosition.z, this.player.root.rotation.y);
    this.hud.setPlayerHp(this.vitals.currentHp, this.vitals.maxHp);
    this.saveElapsed += deltaSeconds;
    if (this.saveElapsed >= 6) { this.saveElapsed = 0; this.saveGame(); }
    this.scene.render();
    this.updateAdaptiveGraphics(deltaSeconds);
    this.hud.updateFps(this.engine.getFps(), deltaSeconds);
  }

'''
    pattern=r'  private renderFrame\(\): void \{.*?\n  \}\n\n(?=  private onGraphicsModeSelected\()'
    if re.search(pattern,game,re.S): game=re.sub(pattern,render,game,count=1,flags=re.S)
    elif render not in game: raise RuntimeError('Could not replace render loop')
    pattern=r'  private castHeal\(\): void \{.*?\n  \}\n\n(?=  private saveGame\(\): void \{)'
    if re.search(pattern,game,re.S): game=re.sub(pattern,'',game,count=1,flags=re.S)
    elif 'private castHeal()' in game: raise RuntimeError('Could not remove Aquoris combat routines')
    game=require_replace(game,'      player: { x: player.x, z: player.z, hp: this.vitals.currentHp },\n      target: { hp: this.targetVitals.currentHp },\n      party: { zephyra: true, aquoris: true },','      player: { x: player.x, z: player.z, hp: this.vitals.currentHp },\n      party: { zephyra: true },','save only current Zephyra party')
    if any(token in game for token in ['Aquoris','aquoris','TrainingSentinel','targetVitals','sentinelWasTelegraphing','syncCombatHud']):
      raise RuntimeError('Legacy creature or training-enemy references remain in GameApp.ts')
    game_path.write_text(game,encoding='utf-8')
    changes.append('GameApp loads and follows Zephyra only; removes Aquoris and training sentinel combat')
    follow_math_path=root/'src/creatures/CompanionFollowMath.ts'
    follow_math=follow_math_path.read_text(encoding='utf-8')
    right_pattern=r'/\*\* Calculates a distinct right-rear escort point for a floating support companion\. \*/\nexport function calculateRightEscortTarget\(.*?\n}\n?'
    follow_math=re.sub(right_pattern,'',follow_math,count=1,flags=re.S)
    follow_math_path.write_text(follow_math,encoding='utf-8')
    follow_test_path=root/'tests/companion-follow.test.mjs'
    follow_test=follow_test_path.read_text(encoding='utf-8')
    aquoris_start="test('Aquoris right-rear escort point remains opposite Zephyra side', async () => {"
    if aquoris_start in follow_test: follow_test=follow_test[:follow_test.index(aquoris_start)].rstrip()+'\n'
    follow_test_path.write_text(follow_test,encoding='utf-8')
    changes.append('Removed Aquoris-only right-side follow math and test')
    return changes
