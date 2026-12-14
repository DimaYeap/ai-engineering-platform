// Reviewed excerpt from the deployed Agent Control Center 3D office React wrapper.
// Scene generated with Claude at the project owner's direction; integrated and deployed by Atlas.
// Originally developed November 2026 (ACC 0.3.0 through 0.7.2), then integrated
// into the deployed ACC platform. The scene is procedural: all geometry is built
// from Three.js primitives. There are no external 3D models, textures or fonts.
// Three.js is vendored locally under its MIT licence in ./vendor/three/.
// Code is unchanged from the deployed version. An excerpt for review, not a
// deployable service.
import { useEffect, useMemo, useRef, useState } from 'react';
import type { State } from '../types';
import { createOffice, type OfficeAgent, type OfficeNode, type OfficeStatus } from './office.js';
import './office.css';

const labels: Record<OfficeStatus, string> = {
  idle: 'Bereit', working: 'Arbeitet', waiting: 'Wartet', error: 'Fehler', offline: 'Offline', unknown: 'Unbekannt',
};
const states: ReadonlyMap<string, OfficeStatus> = new Map([
  ['WORKING', 'working'], ['IDLE', 'idle'], ['WAITING', 'waiting'], ['ERROR', 'error'], ['OFFLINE', 'offline'],
]);
const nodeLabels = { online: 'Erreichbar', offline: 'Nicht erreichbar', unknown: 'Unbekannt' };
const nameplate = (name: string, value: string, status: string) => {
  const root = document.createElement('span');
  const title = document.createElement('b');
  const subtitle = document.createElement('span');
  title.textContent = name;
  subtitle.textContent = value;
  subtitle.dataset.status = status;
  root.append(title, subtitle);
  return root;
};
const pct = (value: number | null | undefined) => value == null ? '—' : `${value.toLocaleString('de-DE', { maximumFractionDigits: 1 })} %`;
const tokens = (value: number | undefined) => value == null ? '—' : value.toLocaleString('de-DE');
type Selection = { type: 'agent' | 'node'; id: string } | null;

export default function OfficeView({ data, connected }: { data: State; connected: boolean }) {
  const scene = useRef<HTMLDivElement>(null);
  const office = useRef<ReturnType<typeof createOffice> | null>(null);
  const [unavailable, setUnavailable] = useState(false);
  const [selected, setSelected] = useState<Selection>(null);
  const agents = useMemo<OfficeAgent[]>(() => data.agents.map((a, i) => ({
    id: a.id, name: a.name, node: a.host, created_ts: i,
    state: a.status === 'OFFLINE' ? 'offline' : a.stale ? 'unknown' : states.get(a.status) ?? 'unknown',
  })), [data.agents]);
  const nodes = useMemo<OfficeNode[]>(() => data.nodes.map(n => ({
    id: n.id, name: n.name, reachability: { state: n.status === 'ONLINE' ? 'reachable' : n.status === 'OFFLINE' ? 'unreachable' : undefined },
  })), [data.nodes]);
  useEffect(() => {
    const el = scene.current;
    if (!el) return;
    let renderer: ReturnType<typeof createOffice> | undefined;
    const cleanup = () => {
      el.removeEventListener('webglcontextlost', lost, true);
      renderer?.destroy();
      renderer = undefined;
      office.current = null;
      el.replaceChildren();
    };
    function lost() { cleanup(); setUnavailable(true); }
    try {
      if (!document.createElement('canvas').getContext('webgl2')) { setUnavailable(true); return; }
      renderer = createOffice(el, {
        makeLabel: a => nameplate(a.name, labels[a.state], a.state),
        makeBoard: (n, status) => nameplate(n.name, nodeLabels[status], status),
        onSelect: id => setSelected(id ? { type: 'agent', id } : null),
        onSelectNode: id => setSelected({ type: 'node', id }),
      });
      office.current = renderer;
      el.addEventListener('webglcontextlost', lost, true);
      renderer.start();
    } catch { cleanup(); setUnavailable(true); }
    return cleanup;
  }, []);
  useEffect(() => { office.current?.update(agents, nodes, []); }, [agents, nodes]);
  useEffect(() => {
    const renderer = office.current;
    if (selected?.type === 'node') renderer?.focusNode(selected.id);
    else renderer?.select(selected?.id ?? null);
  }, [selected]);

  const agent = selected?.type === 'agent' ? data.agents.find(a => a.id === selected.id) : undefined;
  const node = selected?.type === 'node' ? data.nodes.find(n => n.id === selected.id) : undefined;
  const status = agents.find(a => a.id === agent?.id)?.state ?? 'unknown';
  const usage = agent && data.token_usage[agent.id];
  const reset = () => { setSelected(null); office.current?.select(null); office.current?.resetView(); };
  return <section className="acc-office">
    <header className="page-title">
      <div><div className="eyebrow">AGENT CONTROL CENTER</div><h1>3D-Büro</h1>
        <p>Arbeitsplätze für Agenten, Serverschränke für Rechner. Die Ansicht zeigt nur gemeldete Zustände.</p></div>
      <button className="acc-office-control" onClick={reset}>Ansicht zurücksetzen</button>
    </header>
    {data.mode === 'demo' ? <p className="mode-banner">Demo – simulierte Zustände</p> : !connected && <p className="live-banner" role="status">Verbindung unterbrochen oder wird aufgebaut – letzter bekannter Stand.</p>}
    <div className="acc-office-layout">
      <div className="acc-office-scene" ref={scene} hidden={unavailable} />
      {unavailable && <section className="acc-office-fallback" aria-label="Arbeitsplätze und Rechner">
        <p role="status">3D nicht verfügbar. Die Live-Liste bleibt nutzbar.</p>
        <div className="acc-office-options">
          {agents.map(a => <button key={a.id} aria-label={`${a.name}: Arbeitsplatz`} className="acc-office-control" onClick={() => setSelected({ type: 'agent', id: a.id })}>{a.name} · {labels[a.state]}</button>)}
          {nodes.map(n => <button key={n.id} className="acc-office-control" onClick={() => setSelected({ type: 'node', id: n.id })}>{n.name}</button>)}
        </div>
      </section>}
      {(agent || node) && <aside className="acc-office-detail" aria-label="Einzelheiten">
        <button className="acc-office-control" onClick={() => setSelected(null)}>Details schließen</button>
        {agent && <><h2>{agent.name}</h2><dl>
          <dt>Status</dt><dd>{labels[status]}</dd><dt>Rolle</dt><dd>{agent.role || '—'}</dd>
          <dt>Laufzeit</dt><dd>{agent.framework || '—'}</dd><dt>Rechner</dt><dd>{nodes.find(n => n.id === agent.host)?.name ?? (agent.host || '—')}</dd>
          <dt>Modell</dt><dd>{agent.model || '—'}</dd>
          <dt>Erfasste Eingabe-/Ausgabetokens</dt><dd>{tokens(usage?.input_tokens)} / {tokens(usage?.output_tokens)}</dd>
        </dl></>}
        {node && <><h2>{node.name}</h2><dl>
          <dt>Erreichbarkeit</dt><dd>{node.status === 'ONLINE' ? nodeLabels.online : node.status === 'OFFLINE' ? nodeLabels.offline : nodeLabels.unknown}</dd>
          <dt>CPU</dt><dd>{node.status === 'ONLINE' ? pct(node.resources.cpu_percent) : '—'}</dd>
          <dt>RAM</dt><dd>{node.status === 'ONLINE' ? pct(node.resources.ram_percent) : '—'}</dd>
          <dt>GPU</dt><dd>{node.status === 'ONLINE' ? pct(node.resources.gpu_percent) : '—'}</dd>
        </dl></>}
      </aside>}
    </div>
    <footer className="acc-office-footer">
      <span>Ziehen: drehen · Mausrad: zoomen · Namensschild: Details</span>
      <ul aria-label="Statuslegende">{Object.entries(labels).map(([key, label]) => <li data-status={key} key={key}>{label}</li>)}</ul>
    </footer>
  </section>;
}
