// An explicit Markdown media type opts in. Wildcards alone retain HTML.
export function prefersMarkdown(accept = "") {
  const ranges = accept.toLowerCase().split(",").map((entry) => {
    const [type, ...parameters] = entry.trim().split(";");
    const quality = parameters.find((parameter) => parameter.trim().startsWith("q="));
    const raw = quality?.trim().slice(2);
    const q = raw === undefined ? 1 : /^(?:0(?:\.\d{0,3})?|1(?:\.0{0,3})?)$/.test(raw) ? Number(raw) : 0;
    return { type: type.trim(), q };
  });
  function qualityFor(type) {
    for (const candidate of [type, "text/*", "*/*"]) {
      const matches = ranges.filter((range) => range.type === candidate);
      if (matches.length) return Math.max(...matches.map((range) => range.q));
    }
    return 0;
  }
  return ranges.some((range) => range.type === "text/markdown") &&
    qualityFor("text/markdown") > 0 &&
    qualityFor("text/markdown") >= qualityFor("text/html");
}

const HTML_ROUTES = {
  "/": { html: "/", md: "/index.md" },
  "/index.html": { html: "/index.html", md: "/index.md" },
  "/harta": { html: "/harta/", md: "/harta/index.md" },
  "/harta/": { html: "/harta/", md: "/harta/index.md" },
  "/harta/index.html": { html: "/harta/", md: "/harta/index.md" },
  "/harta/support": { html: "/harta/support/", md: "/harta/support/index.md" },
  "/harta/support/": { html: "/harta/support/", md: "/harta/support/index.md" },
  "/harta/support/index.html": { html: "/harta/support/", md: "/harta/support/index.md" },
  "/harta/privacy": { html: "/harta/privacy/", md: "/harta/privacy/index.md" },
  "/harta/privacy/": { html: "/harta/privacy/", md: "/harta/privacy/index.md" },
  "/harta/privacy/index.html": { html: "/harta/privacy/", md: "/harta/privacy/index.md" },
};

const MARKDOWN_ROUTES = {
  "/index.md": "/index.md",
  "/harta.md": "/harta/index.md",
  "/harta/index.md": "/harta/index.md",
  "/harta/support.md": "/harta/support/index.md",
  "/harta/support/index.md": "/harta/support/index.md",
  "/harta/privacy.md": "/harta/privacy/index.md",
  "/harta/privacy/index.md": "/harta/privacy/index.md",
};

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    const pageRoute = Object.hasOwn(HTML_ROUTES, url.pathname) ? HTML_ROUTES[url.pathname] : null;
    const directMarkdown = Object.hasOwn(MARKDOWN_ROUTES, url.pathname) ? MARKDOWN_ROUTES[url.pathname] : null;
    const staticAsset = url.pathname === "/style.css" || url.pathname === "/theme.js" || url.pathname === "/activity.js" ||
      url.pathname.startsWith("/images/");
    if (!pageRoute && !directMarkdown && !staticAsset) {
      return new Response("Not found", { status: 404 });
    }
    if (request.method !== "GET" && request.method !== "HEAD") {
      return new Response("Method not allowed", { status: 405, headers: { Allow: "GET, HEAD" } });
    }

    const markdown = Boolean(directMarkdown) || (Boolean(pageRoute) && prefersMarkdown(request.headers.get("Accept") || ""));
    const assetUrl = new URL(request.url);
    if (directMarkdown) assetUrl.pathname = directMarkdown;
    else if (pageRoute) assetUrl.pathname = markdown ? pageRoute.md : pageRoute.html;
    const assetResponse = await env.ASSETS.fetch(new Request(assetUrl, request));
    const response = new Response(request.method === "HEAD" ? null : assetResponse.body, assetResponse);
    if (markdown && assetResponse.ok) {
      response.headers.set("Content-Type", "text/markdown; charset=utf-8");
      response.headers.set("X-Content-Type-Options", "nosniff");
    }
    if (pageRoute) {
      const vary = response.headers.get("Vary");
      if (!vary?.split(",").some((value) => ["accept", "*"].includes(value.trim().toLowerCase()))) {
        response.headers.set("Vary", vary ? `${vary}, Accept` : "Accept");
      }
    }
    response.headers.set("Cache-Control", "no-store");
    return response;
  },
};
