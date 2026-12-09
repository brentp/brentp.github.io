import re

from mkdocs.utils import get_relative_url

_IFRAME_SRC_RE = re.compile(
    r'(<iframe\b[^>]*?\ssrc=)(["\']?)(/(?!/)[^"\'\s>]+)(\2)',
    re.IGNORECASE,
)


def on_post_page(output, page, config):
    """Rewrite root-relative iframe src attributes to page-relative URLs.

    mike deploys the site under a version prefix (e.g. /latest/), so
    leading-slash paths like /assets/... 404 in production. MkDocs only
    rewrites a[href] and img[src] automatically, not iframe[src].
    """

    def _rewrite(match):
        prefix, quote, path, end_quote = match.groups()
        rel = get_relative_url(path.lstrip("/"), page.url)
        return f"{prefix}{quote}{rel}{end_quote}"

    return _IFRAME_SRC_RE.sub(_rewrite, output)
