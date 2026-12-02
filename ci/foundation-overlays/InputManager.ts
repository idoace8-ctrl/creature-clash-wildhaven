import type { Vector2Like } from '../core/MovementMath';
import { PointerHoldState } from './PointerHoldState';
import { VirtualJoystick } from './VirtualJoystick';

export interface PlayerInput {
  x: number;
  y: number;
  sprint: boolean;
}

export class InputManager {
  private readonly keys = new Set<string>();
  private readonly joystick: VirtualJoystick;
  private readonly sprintPointer = new PointerHoldState();
  private readonly sprintButton: HTMLButtonElement;
  private readonly onKeyDownBound: (event: KeyboardEvent) => void;
  private readonly onKeyUpBound: (event: KeyboardEvent) => void;
  private readonly onBlurBound: () => void;
  private readonly onSprintDownBound: (event: PointerEvent) => void;
  private readonly onSprintUpBound: (event: PointerEvent) => void;

  constructor(joystickBase: HTMLElement, joystickKnob: HTMLElement, sprintButton: HTMLButtonElement) {
    this.joystick = new VirtualJoystick(joystickBase, joystickKnob);
    this.sprintButton = sprintButton;

    this.onKeyDownBound = this.onKeyDown.bind(this);
    this.onKeyUpBound = this.onKeyUp.bind(this);
    this.onBlurBound = this.clear.bind(this);
    this.onSprintDownBound = this.onSprintDown.bind(this);
    this.onSprintUpBound = this.onSprintUp.bind(this);

    window.addEventListener('keydown', this.onKeyDownBound);
    window.addEventListener('keyup', this.onKeyUpBound);
    window.addEventListener('blur', this.onBlurBound);
    this.sprintButton.addEventListener('pointerdown', this.onSprintDownBound);
    window.addEventListener('pointerup', this.onSprintUpBound);
    window.addEventListener('pointercancel', this.onSprintUpBound);
  }

  read(): PlayerInput {
    const keyboard: Vector2Like = {
      x: Number(this.keys.has('d') || this.keys.has('arrowright')) - Number(this.keys.has('a') || this.keys.has('arrowleft')),
      z: Number(this.keys.has('s') || this.keys.has('arrowdown')) - Number(this.keys.has('w') || this.keys.has('arrowup')),
    };
    const stick = this.joystick.getAxis();
    const keyboardActive = keyboard.x !== 0 || keyboard.z !== 0;
    const movement = keyboardActive ? keyboard : stick;

    return {
      x: movement.x,
      y: movement.z,
      sprint: this.keys.has('shift') || this.sprintPointer.isDown,
    };
  }

  dispose(): void {
    window.removeEventListener('keydown', this.onKeyDownBound);
    window.removeEventListener('keyup', this.onKeyUpBound);
    window.removeEventListener('blur', this.onBlurBound);
    this.sprintButton.removeEventListener('pointerdown', this.onSprintDownBound);
    window.removeEventListener('pointerup', this.onSprintUpBound);
    window.removeEventListener('pointercancel', this.onSprintUpBound);
    this.joystick.dispose();
  }

  private onKeyDown(event: KeyboardEvent): void {
    const key = event.key.toLowerCase();
    if (['w', 'a', 's', 'd', 'arrowup', 'arrowdown', 'arrowleft', 'arrowright', 'shift'].includes(key)) {
      event.preventDefault();
      this.keys.add(key);
    }
  }

  private onKeyUp(event: KeyboardEvent): void {
    this.keys.delete(event.key.toLowerCase());
  }

  private onSprintDown(event: PointerEvent): void {
    event.preventDefault();
    if (!this.sprintPointer.press(event.pointerId)) return;
    this.sprintButton.setAttribute('aria-pressed', 'true');
  }

  private onSprintUp(event: PointerEvent): void {
    if (!this.sprintPointer.release(event.pointerId)) return;
    this.sprintButton.setAttribute('aria-pressed', 'false');
  }

  private clear(): void {
    this.keys.clear();
    this.sprintPointer.clear();
    this.sprintButton.setAttribute('aria-pressed', 'false');
  }
}
