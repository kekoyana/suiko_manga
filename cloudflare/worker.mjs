export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (!/^\/assets\/ch\d{3}\/[\w/-]+\.webp$/.test(url.pathname)) {
      return new Response('Not found', { status: 404 });
    }
    if (request.method !== 'GET' && request.method !== 'HEAD') {
      return new Response(null, { status: 405, headers: { Allow: 'GET, HEAD' } });
    }

    // Ignore ordinary query strings, but let the reader's retry button bypass cache.
    const retry = url.searchParams.has('retry');
    url.search = '';
    const cacheKey = new Request(url);
    if (!retry) {
      const cached = await caches.default.match(cacheKey);
      if (cached) {
        return request.method === 'HEAD'
          ? new Response(null, { headers: cached.headers })
          : cached;
      }
    }

    const key = url.pathname.slice(1);
    const object = request.method === 'HEAD'
      ? await env.MANGA_IMAGES.head(key)
      : await env.MANGA_IMAGES.get(key);
    if (!object) return new Response('Not found', { status: 404 });

    const response = new Response(request.method === 'HEAD' ? null : object.body, {
      headers: {
        'Content-Type': 'image/webp',
        'Content-Length': String(object.size),
        'Cache-Control': 'public, max-age=300, s-maxage=3600',
        'ETag': object.httpEtag,
        'X-Content-Type-Options': 'nosniff',
      },
    });
    if (request.method === 'GET') {
      ctx.waitUntil(caches.default.put(cacheKey, response.clone()));
    }
    return response;
  },
};
