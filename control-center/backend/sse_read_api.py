# Read-only API surface of the Agent Control Center: health, state, registry, SSE.
#
# Reviewed excerpt from the deployed FastAPI entry point, dedented from its
# application factory. Only the read routes are reproduced. The restricted
# control routes and the request-source authorization logic that guards them
# are deliberately omitted: publishing those internals would disclose
# exploitable detail.
#
# Not runnable on its own - `app`, `state`, `settings` and the registry are
# created by the application factory, which is not published here.

@app.get('/api/health')
async def health():
    return {'status': 'ok', 'mode': settings.mode}

@app.get('/api/state')
async def get_state():
    return state.export()

@app.get('/api/registry')
async def get_registry():
    return registry

@app.get('/api/events')
async def events(request: Request):
    async def stream():
        queue = asyncio.Queue(maxsize=1)
        state.listeners.add(queue)
        try:
            yield 'retry: 3000\n\n'
            while not await request.is_disconnected():
                yield 'event: state\ndata: ' + json.dumps(state.export(), allow_nan=False) + '\n\n'
                try:
                    await asyncio.wait_for(queue.get(), timeout=15)
                except asyncio.TimeoutError:
                    yield ': heartbeat\n\n'
        finally:
            state.listeners.discard(queue)
    return StreamingResponse(stream(), media_type='text/event-stream', headers={'Cache-Control': 'no-cache', 'X-Accel-Buffering': 'no'})
