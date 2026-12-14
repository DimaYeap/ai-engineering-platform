// Reviewed excerpt from the deployed Agent Control Center 3D office view.
// Scene generated with Claude at the project owner's direction; integrated and deployed by Atlas.
// Originally developed November 2026 (ACC 0.3.0 through 0.7.2), then integrated
// into the deployed ACC platform. The scene is procedural: all geometry is built
// from Three.js primitives. There are no external 3D models, textures or fonts.
// Three.js is vendored locally under its MIT licence in ./vendor/three/.
// Code is unchanged from the deployed version. An excerpt for review, not a
// deployable service.
export type OfficeStatus = 'offline' | 'idle' | 'working' | 'waiting' | 'error' | 'unknown';
export type OfficeAgent = { id: string; name: string; node: string; created_ts: number; state: OfficeStatus };
export type OfficeNode = { id: string; name: string; reachability?: { state?: 'reachable' | 'unreachable' } };
export function createOffice(container: HTMLElement, options: {
  makeLabel: (agent: OfficeAgent) => HTMLElement;
  makeBoard: (node: OfficeNode, status: 'online' | 'offline' | 'unknown') => HTMLElement;
  onSelect: (id: string | null) => void;
  onSelectNode: (id: string) => void;
}): {
  update: (agents: OfficeAgent[], nodes: OfficeNode[], inference: {request_id: string; agent_id: string; node: string}[]) => void;
  start: () => void;
  destroy: () => void;
  resetView: () => void;
  select: (id: string | null) => void;
  focusNode: (id: string) => void;
};
