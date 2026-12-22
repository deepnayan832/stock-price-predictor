/**
 * 3D Financial Horizon & Holographic Volatility Wave Scene
 * Canvas 2D projection of simulated data.
 * Designed for 60fps performance, battery efficiency, and mobile responsiveness.
 */

(function () {
  'use strict';

  function initStock3DScene() {
    var container = document.getElementById('stock-3d-canvas-container');
    if (!container) return;

    var canvas = document.createElement('canvas');
    canvas.className = 'stock-3d-canvas';
    canvas.setAttribute('aria-hidden', 'true');
    container.appendChild(canvas);

    var ctx = canvas.getContext('2d', { alpha: true });
    if (!ctx) {
      var fallback = document.createElement('div');
      fallback.className = 'webgl-fallback';
      fallback.setAttribute('role', 'status');
      fallback.textContent = 'Interactive 3D market horizon preview is unavailable in this browser context. Switch to the 2D Chart tab to inspect the illustrative price curve.';
      container.replaceChildren(fallback);
      return;
    }

    var animId = null;
    var isVisible = true;
    var rotX = 0.35;
    var rotY = 0.2;
    var targetRotX = 0.35;
    var targetRotY = 0.2;
    var time = 0;

    const compact = matchMedia('(pointer: coarse)').matches;
    let slowFrames = 0;
    let lowPower = compact;
    // Deterministic geometry for the illustration, independent of market data.
    function terrain(x, depth) {
      const ridge = .16 * Math.sin(9*x + depth*1.5) + .09 * Math.sin(25*x - 2*depth);
      const ripple = .025 * Math.sin(92*x + 3*depth + time*.55);
      return ridge + ripple + .44*x + .07*Math.sin(depth*6 + time*.4);
    }

    function resize() {
      var dpr = Math.min(window.devicePixelRatio || 1, lowPower ? 1.1 : 1.5);
      var width = container.clientWidth || 480;
      var height = container.clientHeight || 280;

      canvas.width = width * dpr;
      canvas.height = height * dpr;
      canvas.style.width = width + 'px';
      canvas.style.height = height + 'px';

      ctx.setTransform(1, 0, 0, 1, 0, 0);
      ctx.scale(dpr, dpr);
      render();
    }

    window.addEventListener('resize', resize);
    container.addEventListener('viewchange', function () {
      if (container.style.display !== 'none') resize();
      syncLoop();
    });
    resize();

    var motionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
    var prefersReduced = Boolean(motionQuery && motionQuery.matches);
    var isPaused = false;
    var pauseBtn = document.getElementById('stock-pause-btn');
    var resetBtn = document.getElementById('stock-reset-btn');

    function syncLoop() {
      if (container.style.display !== 'none' && isVisible && !document.hidden && !isPaused && !prefersReduced) {
        if (!animId) animId = requestAnimationFrame(loop);
      } else {
        if (animId) {
          cancelAnimationFrame(animId);
          animId = null;
        }
        render();
      }
    }

    // Mouse / Touch perspective tilt
    function onPointerMove(e) {
      if (isPaused || prefersReduced) return;
      var clientX = e.touches ? e.touches[0].clientX : e.clientX;
      var clientY = e.touches ? e.touches[0].clientY : e.clientY;
      var rect = canvas.getBoundingClientRect();
      if (rect.width <= 0 || rect.height <= 0) return;

      var normX = ((clientX - rect.left) / rect.width) * 2 - 1;
      var normY = ((clientY - rect.top) / rect.height) * 2 - 1;

      targetRotY = normX * 0.45;
      targetRotX = 0.35 - normY * 0.25;
    }

    container.addEventListener('keydown', function (e) {
      if (e.key === 'ArrowLeft') { e.preventDefault(); targetRotY -= 0.18; }
      else if (e.key === 'ArrowRight') { e.preventDefault(); targetRotY += 0.18; }
      else if (e.key === 'ArrowUp') { e.preventDefault(); targetRotX -= 0.12; }
      else if (e.key === 'ArrowDown') { e.preventDefault(); targetRotX += 0.12; }
      else if (e.key.toLowerCase() === 'r' || e.key === '0') {
        e.preventDefault();
        targetRotX = 0.35;
        targetRotY = 0;
      } else {
        return;
      }
      rotX = targetRotX;
      rotY = targetRotY;
      render();
    });

    var statusEl = document.getElementById('stock-3d-status');
    function announce(msg) {
      if (statusEl) statusEl.textContent = msg;
    }

    if (pauseBtn) {
      pauseBtn.disabled = prefersReduced;
      pauseBtn.addEventListener('click', function () {
        isPaused = !isPaused;
        pauseBtn.textContent = isPaused ? 'Resume' : 'Pause';
        pauseBtn.setAttribute('aria-pressed', String(isPaused));
        announce(isPaused ? '3D market horizon paused.' : '3D market horizon resumed.');
        syncLoop();
      });
    }

    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        targetRotX = 0.35;
        targetRotY = 0;
        rotX = 0.35;
        rotY = 0;
        time = 0;
        announce('3D market horizon view reset.');
        render();
      });
    }

    canvas.addEventListener('mousemove', onPointerMove, { passive: true });
    canvas.addEventListener('touchmove', onPointerMove, { passive: true });
    document.addEventListener('visibilitychange', syncLoop);
    if (motionQuery && motionQuery.addEventListener) {
      motionQuery.addEventListener('change', function (e) {
        prefersReduced = e.matches;
        if (pauseBtn) pauseBtn.disabled = prefersReduced;
        syncLoop();
      });
    }

    // IntersectionObserver for CPU/GPU power efficiency
    if ('IntersectionObserver' in window) {
      var observer = new IntersectionObserver(function (entries) {
        isVisible = Boolean(entries[0] && entries[0].isIntersecting);
        syncLoop();
      }, { threshold: 0.1 });
      observer.observe(canvas);
    }

    var previousTime;
    function loop(timestamp) {
      animId = null;
      if (!isVisible || document.hidden || isPaused || prefersReduced) {
        render();
        return;
      }

      var now = timestamp ?? performance.now();
      const elapsed = now - (previousTime ?? now);
      if (previousTime && elapsed < (lowPower ? 32 : 15)) {
        animId = requestAnimationFrame(loop);
        return;
      }
      if (!lowPower && elapsed > 50 && ++slowFrames > 12) {
        lowPower = true;
        resize();
      }
      time += Math.min(64, now - (previousTime ?? now)) * 0.00132;
      previousTime = now;
      rotX += (targetRotX - rotX) * 0.08;
      rotY += (targetRotY - rotY) * 0.08;

      render();
      animId = requestAnimationFrame(loop);
    }

    function render() {
      var width = parseFloat(canvas.style.width) || 480;
      var height = parseFloat(canvas.style.height) || 280;
      ctx.clearRect(0,0,width,height);
      const layers = lowPower ? 12 : 23;
      const samples = lowPower ? 70 : 150;
      const tilt = Math.sin(rotY) * .23;
      function project(x, z, price) {
        const depth = 1 / (1 + .18*z);
        return {
          x: width * (.5 + (x-.5) * depth + tilt*(z-.35)),
          y: height * (.88 - .28*z - price*depth + Math.sin(rotX-.35)*.15*(z-.5))
        };
      }

      // Back-to-front contour lines give the simulated chart a moving depth plane.
      for (let row=layers; row>=0; row--) {
        const z = row/layers;
        ctx.beginPath();
        for (let i=0; i<=samples; i++) {
          const x = i/samples*1.8-.4;
          const pt = project(x,z,terrain(x,z)*.72);
          ctx.lineTo(pt.x,pt.y);
        }
        ctx.strokeStyle = 'rgba(60,235,189,' + (.12 + .38*z) + ')';
        ctx.lineWidth = 1;
        ctx.stroke();
        ctx.lineTo(width,height);
        ctx.lineTo(0,height);
        ctx.fillStyle = 'rgba(8,71,64,.13)';
        ctx.fill();
      }
      const count = Math.min(66,Math.floor(width/16));
      const unit = width/count;
      let prev = .18;
      for (let i=0; i<count; i++) {
        const x = (i+.5)/count;
        const z = .32 + Math.sin(x*8)*.14;
        const close = .13 + terrain(x,z)*.96 + .072*Math.sin(i*12.1) + .045*Math.sin(i*4);
        const a = project(x,z,prev);
        const b = project(x,z,close);
        const high = Math.min(a.y,b.y), low = Math.max(a.y,b.y);
        const rising = close >= prev;
        const size = unit*.55;
        ctx.strokeStyle = rising ? '#91ffd7' : '#ff978c';
        ctx.beginPath();
        ctx.moveTo(a.x,high-7-(i%4)*2);
        ctx.lineTo(a.x,low+9);
        ctx.stroke();
        const front = rising ? '#49eaae' : '#ff7f78';
        const side = rising ? '#128466' : '#b04041';
        ctx.fillStyle = side;
        ctx.fillRect(a.x-size/2+2,high-2,size,Math.max(4,low-high));
        ctx.fillStyle = front;
        ctx.fillRect(a.x-size/2,high,size,Math.max(4,low-high));
        prev = close;
      }
    }

    loop();
    if (prefersReduced || isPaused) render();
  }

  // 3D Card Tilt Interaction (fine pointers only, respects live reduced-motion changes)
  function init3DCards() {
    var cards = document.querySelectorAll('.card');
    var motionQuery = window.matchMedia ? window.matchMedia('(prefers-reduced-motion: reduce)') : null;
    var finePointer = window.matchMedia ? window.matchMedia('(hover: hover) and (pointer: fine)') : null;
    if ((motionQuery && motionQuery.matches) || (finePointer && !finePointer.matches)) return;

    function clearCard(card) {
      card.style.removeProperty('transition');
      card.style.removeProperty('transform');
      card.style.removeProperty('--card-x');
      card.style.removeProperty('--card-y');
    }

    if (motionQuery && motionQuery.addEventListener) {
      motionQuery.addEventListener('change', function (e) {
        if (e.matches) cards.forEach(clearCard);
      });
    }

    cards.forEach(function (card) {
      card.addEventListener('mouseenter', function () {
        if (motionQuery && motionQuery.matches) return;
        card.style.transition = 'transform 0.12s cubic-bezier(0.2, 0, 0, 1)';
      });

      card.addEventListener('mousemove', function (e) {
        if (motionQuery && motionQuery.matches) return;
        var rect = card.getBoundingClientRect();
        if (rect.width <= 0 || rect.height <= 0) return;

        var x = (e.clientX - rect.left) / rect.width;
        var y = (e.clientY - rect.top) / rect.height;

        var rotX = (0.5 - y) * 10;
        var rotY = (x - 0.5) * 10;

        card.style.transform = 'perspective(900px) rotateX(' + rotX.toFixed(2) + 'deg) rotateY(' + rotY.toFixed(2) + 'deg) scale3d(1.02, 1.02, 1.02)';
        card.style.setProperty('--card-x', (x * 100).toFixed(1) + '%');
        card.style.setProperty('--card-y', (y * 100).toFixed(1) + '%');
      });

      card.addEventListener('mouseleave', function () {
        if (motionQuery && motionQuery.matches) return;
        card.style.transition = 'transform 0.4s cubic-bezier(0.2, 0.8, 0.2, 1)';
        card.style.transform = 'perspective(900px) rotateX(0deg) rotateY(0deg) scale3d(1, 1, 1)';
      });
    });
  }

  // View toggle between 3D Horizon & 2D Chart
  function initViewToggle() {
    var btn3D = document.getElementById('view-toggle-3d');
    var btn2D = document.getElementById('view-toggle-2d');
    var c3D = document.getElementById('stock-3d-canvas-container');
    var c2D = document.getElementById('stock-2d-chart-container');

    if (!btn3D || !btn2D || !c3D || !c2D) return;

    const hint = document.querySelector('.visualnote');
    const instructions = hint.textContent;
    function setControls(active) {
      document.getElementById('stock-pause-btn').hidden = !active;
      document.getElementById('stock-reset-btn').hidden = !active;
      hint.textContent = active ? instructions : 'Illustrative price and comparison curves. Open Streamlit to evaluate real history.';
    }
    btn3D.addEventListener('click', function () {
      btn3D.classList.add('active');
      btn2D.classList.remove('active');
      btn3D.setAttribute('aria-pressed', 'true');
      btn2D.setAttribute('aria-pressed', 'false');
      setControls(true);
      c3D.style.display = 'block';
      c2D.style.display = 'none';
      c3D.dispatchEvent(new Event('viewchange'));
    });

    btn2D.addEventListener('click', function () {
      btn2D.classList.add('active');
      btn3D.classList.remove('active');
      btn2D.setAttribute('aria-pressed', 'true');
      btn3D.setAttribute('aria-pressed', 'false');
      setControls(false);
      c2D.style.display = 'block';
      c3D.style.display = 'none';
      c3D.dispatchEvent(new Event('viewchange'));
    });
  }

  function initCopyButtons() {
    document.querySelectorAll('button[data-copy]').forEach(function (button) {
      button.addEventListener('click', function () {
        var target = document.getElementById(button.getAttribute('data-copy'));
        if (!target || !navigator.clipboard || !navigator.clipboard.writeText) return;
        navigator.clipboard.writeText(target.textContent || '').then(function () {
          var original = button.textContent;
          button.textContent = 'Copied!';
          window.setTimeout(function () { button.textContent = original; }, 1400);
        }).catch(function () {
          button.textContent = 'Select and copy';
        });
      });
    });
  }

  function initThemeToggle() {
    var btn = document.getElementById('themeToggle');
    function applyTheme(theme) {
      var next = theme === 'light' ? 'light' : 'dark';
      document.documentElement.dataset.theme = next;
      var isLight = next === 'light';
      if (btn) {
        btn.textContent = isLight ? 'Dark' : 'Light';
        btn.setAttribute('aria-pressed', String(isLight));
        btn.setAttribute('aria-label', isLight ? 'Switch to dark theme' : 'Switch to light theme');
      }
      var meta = document.querySelector('meta[name="theme-color"]');
      if (meta) meta.content = isLight ? '#f4f7fb' : '#0b1020';
    }
    var saved = 'dark';
    try {
      if (window.localStorage && localStorage.getItem('stock-showcase-theme') === 'light') saved = 'light';
    } catch (_) {}
    applyTheme(saved);
    if (btn) {
      btn.addEventListener('click', function () {
        var next = document.documentElement.dataset.theme === 'light' ? 'dark' : 'light';
        try { if (window.localStorage) localStorage.setItem('stock-showcase-theme', next); } catch (_) {}
        applyTheme(next);
      });
    }
  }

  const menu = document.getElementById('menu');
  function expand(open) {
    menu.setAttribute('aria-expanded',String(open));
    menu.textContent = open ? 'Close' : 'Menu';
  }
  menu.addEventListener('click', () => expand(menu.getAttribute('aria-expanded') !== 'true'));
  document.querySelectorAll('.navlinks a').forEach(link => link.addEventListener('click', () => expand(false)));
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && menu.getAttribute('aria-expanded') === 'true') {
      expand(false);
      menu.focus();
    }
  });

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', function () {
      initThemeToggle();
      initStock3DScene();
      init3DCards();
      initViewToggle();
      initCopyButtons();
    });
  } else {
    initThemeToggle();
    initStock3DScene();
    init3DCards();
    initViewToggle();
    initCopyButtons();
  }
})();
