/** Tracks one held pointer without allowing another finger to release it. */
export class PointerHoldState {
  private activePointerId: number | null = null;

  get isDown(): boolean {
    return this.activePointerId !== null;
  }

  press(pointerId: number): boolean {
    if (this.activePointerId !== null) return false;
    this.activePointerId = pointerId;
    return true;
  }

  release(pointerId: number): boolean {
    if (this.activePointerId !== pointerId) return false;
    this.activePointerId = null;
    return true;
  }

  clear(): void {
    this.activePointerId = null;
  }
}
