(function () {
  "use strict";

  /* ---------- Mobile menu ---------- */
  var burger = document.querySelector(".burger");
  var nav = document.getElementById("nav");
  if (burger && nav) {
    var setOpen = function (open) {
      burger.setAttribute("aria-expanded", String(open));
      nav.classList.toggle("is-open", open);
    };
    burger.addEventListener("click", function () {
      setOpen(burger.getAttribute("aria-expanded") !== "true");
    });
    nav.addEventListener("click", function (e) {
      if (e.target.closest("a")) setOpen(false);
    });
    document.addEventListener("keydown", function (e) {
      if (e.key === "Escape") setOpen(false);
    });
  }

  /* ---------- Hero: rotating wireframe globe with connection arcs ---------- */
  var canvas = document.querySelector(".hero__globe");
  if (!canvas || !canvas.getContext) return;
  var ctx = canvas.getContext("2d");
  var reduce = window.matchMedia("(prefers-reduced-motion: reduce)").matches;
  var DEG = Math.PI / 180;

  // Hubs: [lat, lon]
  var hubs = [
    [55.75, 37.62], [53.9, 27.56], [51.17, 71.45], [41.31, 69.24], [40.41, 49.87],
    [40.18, 44.51], [39.9, 116.4], [31.23, 121.47], [25.2, 55.27], [28.61, 77.21],
    [21.03, 105.85], [30.04, 31.24], [42.87, 74.59], [59.93, 30.33], [-6.2, 106.85],
    // 15..
    [52.52, 13.40], [48.86, 2.35], [41.01, 28.98], [6.52, 3.38], [-1.29, 36.82],
    [-26.2, 28.05], [1.35, 103.82], [35.68, 139.69], [37.57, 126.98], [-33.87, 151.21],
    [55.03, 82.92], [43.12, 131.89], [62.03, 129.73], [-23.55, -46.63], [-34.6, -58.38],
    [19.43, -99.13], [4.71, -74.07], [-12.05, -77.04], [23.13, -82.38], [35.69, 51.39],
    [33.89, 35.5], [14.6, 120.98], [-36.85, 174.76],
    // 38.. Pacific & North America
    [37.77, -122.42], [34.05, -118.24], [49.28, -123.12], [61.22, -149.9], [21.31, -157.86],
    [53.02, 158.65], [-18.14, 178.44], [-17.53, -149.57], [-33.45, -70.67], [40.71, -74.0],
    [43.65, -79.38], [41.88, -87.63], [29.76, -95.37], [59.56, 150.8], [13.44, 144.79],
    [-27.11, -109.35], [-9.44, 147.18], [28.2, -177.37]
  ];
  var links = [[0, 1], [0, 2], [0, 4], [0, 6], [0, 8], [2, 3], [3, 9], [4, 5], [6, 7],
               [8, 9], [8, 11], [6, 10], [2, 12], [0, 13], [10, 14], [7, 2],
               [1, 15], [15, 16], [0, 17], [17, 11], [11, 18], [11, 19], [19, 20], [18, 20],
               [10, 21], [21, 14], [7, 22], [6, 23], [22, 23], [14, 24], [21, 24], [24, 37],
               [0, 25], [25, 26], [26, 27], [25, 2], [26, 23], [27, 22], [36, 21], [36, 7],
               [28, 29], [28, 31], [30, 33], [31, 32], [32, 29], [30, 31], [33, 31],
               [16, 18], [18, 28], [20, 28], [16, 33], [4, 34], [34, 9], [17, 35], [35, 11], [34, 8],
               [22, 38], [22, 42], [42, 39], [42, 38], [26, 43], [43, 41], [41, 40], [40, 38],
               [38, 39], [39, 30], [24, 44], [37, 44], [44, 45], [45, 42], [45, 53], [53, 46],
               [46, 29], [46, 32], [47, 48], [48, 49], [49, 50], [50, 30], [47, 16], [47, 33],
               [49, 40], [27, 51], [51, 43], [22, 52], [52, 36], [52, 54], [54, 24], [42, 55],
               [55, 22], [55, 43], [41, 27], [28, 47]];

  var W, H, R, CX, CY, dpr;
  function resize() {
    dpr = Math.min(window.devicePixelRatio || 1, 2);
    W = canvas.clientWidth; H = canvas.clientHeight;
    canvas.width = W * dpr; canvas.height = H * dpr;
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    var wide = W > 900;
    R = wide ? Math.min(H * 0.4, W * 0.26) : Math.min(W * 0.5, H * 0.3);
    CX = wide ? W * 0.76 : W * 0.78;
    CY = wide ? H * 0.55 : H * 0.2;
  }

  var tilt = 24 * DEG;
  function project(lat, lon, rot) {
    var la = lat * DEG, lo = lon * DEG + rot;
    var x = Math.cos(la) * Math.sin(lo);
    var y = Math.sin(la);
    var z = Math.cos(la) * Math.cos(lo);
    var y2 = y * Math.cos(tilt) - z * Math.sin(tilt);
    var z2 = y * Math.sin(tilt) + z * Math.cos(tilt);
    return { x: CX + R * x, y: CY - R * y2, z: z2 };
  }

  function line(points, rot, color, width) {
    ctx.strokeStyle = color; ctx.lineWidth = width;
    ctx.beginPath();
    var drawing = false;
    for (var i = 0; i < points.length; i++) {
      var p = project(points[i][0], points[i][1], rot);
      if (p.z > 0) {
        if (!drawing) { ctx.moveTo(p.x, p.y); drawing = true; } else ctx.lineTo(p.x, p.y);
      } else drawing = false;
    }
    ctx.stroke();
  }

  // Pre-built graticule
  var grid = [];
  for (var lat = -60; lat <= 60; lat += 30) {
    var row = []; for (var lo = -180; lo <= 180; lo += 4) row.push([lat, lo]); grid.push(row);
  }
  for (var lon = -180; lon < 180; lon += 30) {
    var col = []; for (var la = -90; la <= 90; la += 4) col.push([la, lon]); grid.push(col);
  }

  // Dense, evenly spread dot field (Fibonacci sphere) so the globe has no empty areas
  var dots = [], NDOTS = 2600, GA = Math.PI * (3 - Math.sqrt(5));
  for (var d = 0; d < NDOTS; d++) {
    var yy = 1 - (d + 0.5) * 2 / NDOTS;
    dots.push([Math.asin(yy) / DEG, ((d * GA) % (2 * Math.PI)) / DEG - 180]);
  }
  function drawDots(rot) {
    var buckets = [[], [], [], []];
    for (var i = 0; i < dots.length; i++) {
      var p = project(dots[i][0], dots[i][1], rot);
      if (p.z > 0.02) buckets[Math.min(3, Math.floor(p.z * 4))].push(p);
    }
    var alpha = [0.22, 0.36, 0.5, 0.62], size = [0.9, 1.1, 1.3, 1.5];
    for (var b = 0; b < 4; b++) {
      ctx.fillStyle = "rgba(170,215,255," + alpha[b] + ")";
      ctx.beginPath();
      for (var k = 0; k < buckets[b].length; k++) {
        var q = buckets[b][k];
        ctx.moveTo(q.x + size[b], q.y); ctx.arc(q.x, q.y, size[b], 0, 2 * Math.PI);
      }
      ctx.fill();
    }
  }

  function slerp(a, b, t) {
    var la1 = a[0] * DEG, lo1 = a[1] * DEG, la2 = b[0] * DEG, lo2 = b[1] * DEG;
    var v1 = [Math.cos(la1) * Math.cos(lo1), Math.cos(la1) * Math.sin(lo1), Math.sin(la1)];
    var v2 = [Math.cos(la2) * Math.cos(lo2), Math.cos(la2) * Math.sin(lo2), Math.sin(la2)];
    var d = Math.acos(Math.max(-1, Math.min(1, v1[0] * v2[0] + v1[1] * v2[1] + v1[2] * v2[2])));
    if (d < 1e-6) return a;
    var s1 = Math.sin((1 - t) * d) / Math.sin(d), s2 = Math.sin(t * d) / Math.sin(d);
    var v = [s1 * v1[0] + s2 * v2[0], s1 * v1[1] + s2 * v2[1], s1 * v1[2] + s2 * v2[2]];
    return [Math.atan2(v[2], Math.hypot(v[0], v[1])) / DEG, Math.atan2(v[1], v[0]) / DEG];
  }
  var arcs = links.map(function (l) {
    var pts = []; for (var i = 0; i <= 40; i++) pts.push(slerp(hubs[l[0]], hubs[l[1]], i / 40));
    return pts;
  });

  function frame(t) {
    var rot = -60 * DEG - (reduce ? 0 : t * 0.00006);
    ctx.clearRect(0, 0, W, H);

    // halo
    var g = ctx.createRadialGradient(CX, CY, R * 0.2, CX, CY, R * 1.25);
    g.addColorStop(0, "rgba(0,163,226,0.10)"); g.addColorStop(1, "rgba(0,163,226,0)");
    ctx.fillStyle = g; ctx.beginPath(); ctx.arc(CX, CY, R * 1.25, 0, 2 * Math.PI); ctx.fill();

    ctx.strokeStyle = "rgba(255,255,255,0.35)"; ctx.lineWidth = 1.5;
    ctx.beginPath(); ctx.arc(CX, CY, R, 0, 2 * Math.PI); ctx.stroke();
    for (var i = 0; i < grid.length; i++) line(grid[i], rot, "rgba(255,255,255,0.13)", 1);
    drawDots(rot);

    for (var j = 0; j < arcs.length; j++) {
      var arc = arcs[j];
      line(arc, rot, "rgba(0,163,226,0.55)", 1.4);
      // moving pulse along the arc
      if (!reduce) {
        var k = Math.floor(((t * 0.00018 + j * 0.37) % 1) * (arc.length - 1));
        var p = project(arc[k][0], arc[k][1], rot);
        if (p.z > 0) { ctx.fillStyle = "#fff"; ctx.beginPath(); ctx.arc(p.x, p.y, 2, 0, 2 * Math.PI); ctx.fill(); }
      }
    }
    for (var h = 0; h < hubs.length; h++) {
      var q = project(hubs[h][0], hubs[h][1], rot);
      if (q.z <= 0) continue;
      ctx.fillStyle = "rgba(0,163,226,0.25)"; ctx.beginPath(); ctx.arc(q.x, q.y, 7, 0, 2 * Math.PI); ctx.fill();
      ctx.fillStyle = "#00A3E2"; ctx.beginPath(); ctx.arc(q.x, q.y, 3.2, 0, 2 * Math.PI); ctx.fill();
    }
  }

  var visible = true, raf = 0;
  function loop(t) { frame(t); if (!reduce && visible) raf = requestAnimationFrame(loop); }
  resize();
  window.addEventListener("resize", function () { resize(); frame(performance.now()); });
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(function (entries) {
      visible = entries[0].isIntersecting;
      cancelAnimationFrame(raf);
      if (visible) raf = requestAnimationFrame(loop);
    }).observe(canvas);
  }
  raf = requestAnimationFrame(loop);
})();
