// Diagram support:
//
// 1. Expandable diagrams: click a Mermaid diagram, or the "Expand diagram" button under it, to see it full screen.
// 2. Key colours in sequence diagrams: participants sit in `box rgb(...)` bands coloured from the diagram key in
//    README.md. Material paints every band one colour, so KEY_CSS gives each band its own colour back.
// 3. Icons in sequence diagrams: a participant named `icon:sqs SQS` gets that icon from site-theme/icons above its name.
//    Flowchart icons are put in by mkdocs_hooks.py, but sequence diagrams can't hold images until they're drawn.
//
// Material draws each diagram inside a closed shadow root, which page scripts can't reach. This script asks for open
// shadow roots instead, so it can add KEY_CSS and icons, and so the expanded view can lift the diagram's width limit and scale it
// to fill the screen. It must load before Mermaid renders, which it does: Material fetches Mermaid only after the page
// has loaded.
(function () {
  // The diagram key: [band colour as written in the diagram, fill, border].
  const KEY = [
    ['rgb(250,250,250)', '#fafafa', '#616161'], // user
    ['rgb(224,242,241)', '#e0f2f1', '#00796b'], // frontend
    ['rgb(227,242,253)', '#e3f2fd', '#1565c0'], // backend
    ['rgb(243,229,245)', '#f3e5f5', '#6a1b9a'], // data
    ['rgb(236,239,241)', '#eceff1', '#546e7a'], // platform
    ['rgb(255,248,225)', '#fff8e1', '#f9a825'], // outside CDP
  ];
  const KEY_CSS = KEY.map(([written, fill, border]) =>
    `rect.rect[fill="${written}"] { fill: ${fill} !important; stroke: ${border} !important; stroke-dasharray: 4; }`
  ).join('\n') + '\nline.actor-line { stroke: #9e9e9e !important; }';

  const ICONS = new URL('icons/', document.currentScript.src);
  const ICON_SIZE = 32;

  // Swap `icon:name ` at the start of each participant's name for the icon, with the name below it.
  function drawParticipantIcons(root) {
    root.querySelectorAll('text.actor').forEach((text) => {
      const [, name, label] = text.textContent.match(/^\s*icon:([a-z0-9-]+)\s+(.*)$/) || [];
      const box = text.parentNode.querySelector('rect.actor');
      if (!name || !box) return;
      const [x, y, width, height] = ['x', 'y', 'width', 'height'].map((key) => Number(box.getAttribute(key)));
      const image = document.createElementNS('http://www.w3.org/2000/svg', 'image');
      const place = { href: new URL(`${name}.svg`, ICONS).href, x: x + (width - ICON_SIZE) / 2, y: y + 6,
        width: ICON_SIZE, height: ICON_SIZE };
      Object.entries(place).forEach(([key, value]) => image.setAttribute(key, value));
      text.before(image);
      const line = text.querySelector('tspan') || text;
      line.textContent = label;
      text.setAttribute('y', y + height - 13);
      line.setAttribute('dy', 0);
    });
  }

  // Add KEY_CSS and icons to every diagram, and again if Material replaces the diagram's contents.
  function addKeyStyles(root) {
    const add = () => {
      drawParticipantIcons(root);
      if (root.querySelector('style[data-diagram-key]')) return;
      const style = document.createElement('style');
      style.dataset.diagramKey = '';
      style.textContent = KEY_CSS;
      root.append(style);
    };
    add();
    new MutationObserver(add).observe(root, { childList: true });
  }

  const attachShadow = Element.prototype.attachShadow;
  Element.prototype.attachShadow = function (init) {
    const root = attachShadow.call(this, Object.assign({}, init, { mode: 'open' }));
    addKeyStyles(root); // Its rules only match diagram parts, so it's harmless in any other shadow root.
    return root;
  };

  // Shadow-root styles that let the diagram grow past its natural size while expanded.
  const EXPANDED_CSS = 'svg { max-width: none !important; width: 100% !important; height: 100% !important; }';

  const DURATION = 300;
  const EASING = 'cubic-bezier(0.2, 0, 0, 1)';
  const reducedMotion = window.matchMedia('(prefers-reduced-motion: reduce)');

  let current = null;
  let closing = false;

  // The transform that puts the expanded diagram exactly where it sat on the page, so it can grow from there.
  // The expanded diagram is centred in the stage and scaled to fit, keeping its shape.
  function startTransform(from, svg, stage) {
    const box = stage.getBoundingClientRect();
    const view = svg && svg.viewBox && svg.viewBox.baseVal;
    if (!from || !view || !view.width || !view.height) return null;
    const styles = getComputedStyle(stage);
    const innerWidth = box.width - parseFloat(styles.paddingLeft) - parseFloat(styles.paddingRight);
    const innerHeight = box.height - parseFloat(styles.paddingTop) - parseFloat(styles.paddingBottom);
    const fittedWidth = view.width * Math.min(innerWidth / view.width, innerHeight / view.height);
    const scale = from.width / fittedWidth;
    const dx = from.left + from.width / 2 - (box.left + box.width / 2);
    const dy = from.top + from.height / 2 - (box.top + box.height / 2);
    return `translate(${dx}px, ${dy}px) scale(${scale})`;
  }

  // The diagram moves and grows while the backdrop, the white panel behind the diagram, and the close button fade
  // in. Fading them separately, not the whole overlay, keeps the diagram solid and the page from showing through it.
  function animate(overlay, stage, transform, reverse) {
    const motion = transform && !reducedMotion.matches;
    const options = { duration: motion ? DURATION : 150, easing: EASING, direction: reverse ? 'reverse' : 'normal' };
    if (!motion) return overlay.animate([{ opacity: 0 }, { opacity: 1 }], options).finished;
    const fadeOptions = Object.assign({}, options, { easing: 'linear' });
    return Promise.all([
      overlay.animate([{ backgroundColor: 'rgba(11, 12, 12, 0)' }, { backgroundColor: 'rgba(11, 12, 12, 0.6)' }],
        fadeOptions).finished,
      overlay.querySelector('.diagram-overlay__close').animate([{ opacity: 0 }, { opacity: 1 }], fadeOptions).finished,
      stage.animate([
        { transform, backgroundColor: 'rgba(255, 255, 255, 0)' },
        { transform: 'none', backgroundColor: 'rgba(255, 255, 255, 1)' },
      ], options).finished,
    ]);
  }

  function close() {
    if (!current || closing) return;
    closing = true;
    const { host, placeholder, overlay, stage, style, trigger, transform } = current;
    animate(overlay, stage, transform, true).then(() => {
      if (style) style.remove();
      placeholder.replaceWith(host);
      overlay.remove();
      document.body.classList.remove('diagram-is-expanded');
      current = null;
      closing = false;
      trigger.focus();
    });
  }

  function expand(host, trigger) {
    if (current) return;

    const svg = host.shadowRoot && host.shadowRoot.querySelector('svg');
    const from = svg ? svg.getBoundingClientRect() : null;

    // Keep the page from jumping while the diagram is away.
    const placeholder = document.createElement('div');
    placeholder.style.height = host.offsetHeight + 'px';
    host.replaceWith(placeholder);

    const overlay = document.createElement('div');
    overlay.className = 'diagram-overlay';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'Expanded diagram');

    const closeButton = document.createElement('button');
    closeButton.type = 'button';
    closeButton.className = 'diagram-overlay__close';
    closeButton.textContent = '✕ Close';
    closeButton.title = 'Close (Esc)';
    closeButton.addEventListener('click', close);

    const stage = document.createElement('div');
    stage.className = 'diagram-overlay__stage';
    stage.append(host);
    overlay.append(closeButton, stage);
    overlay.addEventListener('click', (event) => {
      if (event.target === overlay || event.target === stage) close();
    });
    document.body.append(overlay);
    document.body.classList.add('diagram-is-expanded');

    let style = null;
    if (host.shadowRoot) {
      style = document.createElement('style');
      style.textContent = EXPANDED_CSS;
      host.shadowRoot.append(style);
    }

    const transform = startTransform(from, svg, stage);
    current = { host, placeholder, overlay, stage, style, trigger, transform };
    animate(overlay, stage, transform, false);
    closeButton.focus();
  }

  function makeExpandable(host) {
    if (host.dataset.expandable) return;
    host.dataset.expandable = 'true';
    host.title = 'Click to expand';

    const button = document.createElement('button');
    button.type = 'button';
    button.className = 'diagram-expand';
    button.textContent = '⤢ Expand diagram';
    button.addEventListener('click', () => expand(host, button));
    host.addEventListener('click', () => {
      if (!current) expand(host, button);
    });
    host.after(button);
  }

  document.addEventListener('keydown', (event) => {
    if (event.key === 'Escape') close();
  });

  // Material swaps each code block for a rendered diagram some time after load, so watch for them arriving.
  function scan() {
    document.querySelectorAll('div.mermaid').forEach(makeExpandable);
  }
  new MutationObserver(scan).observe(document.documentElement, { childList: true, subtree: true });
  document.addEventListener('DOMContentLoaded', scan);
})();
