/* Denysee Armenta · Medicina Estética
   Todo el contenido está en el HTML. Esto agrega: menú, cabecera, pestañas, visor de antes
   y después, mapa bajo demanda, fotos ampliadas y, si hay movimiento permitido, el trazo
   del monograma, revelados y scroll suave. */
(() => {
  const raiz = document.documentElement;
  const reducido = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const fino = matchMedia("(hover: hover) and (pointer: fine)").matches;
  raiz.classList.add("js");
  let lenis = null;

  /* --- Menú del teléfono ------------------------------------------------- */
  const menu = document.getElementById("menu");
  const abrir = document.querySelector("[data-abre-menu]");
  const cerrar = document.querySelector("[data-cierra-menu]");
  const alternarMenu = (abierto) => {
    if (!menu) return;
    menu.hidden = !abierto;
    abrir?.setAttribute("aria-expanded", String(abierto));
    document.body.style.overflow = abierto ? "hidden" : "";
    if (lenis) abierto ? lenis.stop() : lenis.start();
    if (abierto) menu.querySelector("a")?.focus();
    else abrir?.focus();
  };
  abrir?.addEventListener("click", () => alternarMenu(true));
  cerrar?.addEventListener("click", () => alternarMenu(false));
  menu?.addEventListener("click", (e) => { if (e.target.closest("a")) alternarMenu(false); });
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && menu && !menu.hidden) alternarMenu(false); });

  /* --- Cabecera sólida y barra fija ------------------------------------ */
  const cabecera = document.querySelector(".cabecera");
  const centinela = document.querySelector("[data-centinela]");
  const barra = document.querySelector(".barra-cta");
  // En páginas claras la cabecera es sólida siempre; en el inicio, al dejar el héroe.
  const oscuro = document.body.dataset.tema === "oscuro";
  if (!oscuro) cabecera?.classList.add("solida");
  if (centinela && "IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      const fuera = !e.isIntersecting && e.boundingClientRect.top < 80;
      if (oscuro) cabecera?.classList.toggle("solida", fuera);
      barra?.classList.toggle("visible", fuera);
    }, { rootMargin: "-80px 0px 0px 0px" }).observe(centinela);
  } else {
    cabecera?.classList.add("solida");
    barra?.classList.add("visible");
  }

  /* --- Pestañas de tratamientos ------------------------------------------ */
  document.querySelectorAll("[data-pestanas]").forEach((grupo) => {
    const botones = [...grupo.querySelectorAll('[role="tab"]')];
    const paneles = botones.map((b) => document.getElementById(b.getAttribute("aria-controls")));
    const elegir = (i, enfocar) => {
      botones.forEach((b, j) => {
        const activo = i === j;
        b.setAttribute("aria-selected", String(activo));
        b.tabIndex = activo ? 0 : -1;
        paneles[j].hidden = !activo;
      });
      if (enfocar) botones[i].focus();
      if (window.ScrollTrigger) ScrollTrigger.refresh();
    };
    botones.forEach((b, i) => {
      b.addEventListener("click", () => elegir(i));
      b.addEventListener("keydown", (e) => {
        if (e.key === "ArrowRight") elegir((i + 1) % botones.length, true);
        if (e.key === "ArrowLeft") elegir((i - 1 + botones.length) % botones.length, true);
      });
    });
    grupo.hidden = false;
    elegir(0);
  });

  /* --- Visor de antes y después ------------------------------------------ */
  document.querySelectorAll("[data-visor]").forEach((visor) => {
    const antes = visor.querySelector("img.antes");
    const despues = visor.querySelector("img.despues");
    const etiqueta = visor.querySelector(".visor-etiqueta");
    const vistas = visor.querySelectorAll("[data-vista-boton]");
    const ver = (vista) => {
      visor.dataset.vista = vista;
      vistas.forEach((b) => b.setAttribute("aria-pressed", String(b.dataset.vistaBoton === vista)));
      if (etiqueta) etiqueta.textContent = vista === "despues" ? "Después" : "Antes";
    };
    vistas.forEach((b) => b.addEventListener("click", () => ver(b.dataset.vistaBoton)));
    visor.querySelectorAll("[data-caso]").forEach((b, _, todos) => {
      b.addEventListener("click", () => {
        todos.forEach((x) => x.setAttribute("aria-pressed", String(x === b)));
        antes.src = b.dataset.antes; antes.srcset = b.dataset.antesSet;
        despues.src = b.dataset.despues; despues.srcset = b.dataset.despuesSet;
        ver("antes");
        if (!reducido) setTimeout(() => ver("despues"), 700);
      });
    });
    // Al entrar en pantalla, muestra una vez el cambio: antes y luego después.
    if (!reducido && "IntersectionObserver" in window) {
      const io = new IntersectionObserver(([e]) => {
        if (!e.isIntersecting) return;
        io.disconnect();
        setTimeout(() => ver("despues"), 900);
      }, { threshold: 0.6 });
      io.observe(visor.querySelector(".visor-marco"));
    }
  });

  /* --- Mapa bajo demanda --------------------------------------------------- */
  document.querySelectorAll("[data-mapa]").forEach((caja) => {
    caja.querySelector("button")?.addEventListener("click", () => {
      const f = document.createElement("iframe");
      f.src = caja.dataset.mapa;
      f.title = "Mapa del consultorio";
      f.loading = "lazy";
      f.referrerPolicy = "no-referrer-when-downgrade";
      caja.replaceChildren(f);
    });
  });

  /* --- Fotos ampliadas, con anterior y siguiente ------------------------------ */
  const caja = document.querySelector("dialog.caja-foto");
  if (caja && typeof caja.showModal === "function") {
    const img = caja.querySelector("img");
    const cuenta = caja.querySelector(".cuenta");
    const fotos = [...document.querySelectorAll("[data-amplia]")];
    let actual = 0;
    const mostrar = (i) => {
      actual = (i + fotos.length) % fotos.length;
      const b = fotos[actual];
      img.src = b.dataset.amplia;
      img.alt = b.querySelector("img")?.alt || "";
      if (cuenta) cuenta.textContent = `${actual + 1} de ${fotos.length}`;
    };
    fotos.forEach((b, i) => b.addEventListener("click", () => { mostrar(i); caja.showModal(); lenis?.stop(); }));
    caja.querySelectorAll("[data-paso]").forEach((b) => b.addEventListener("click", () => mostrar(actual + Number(b.dataset.paso))));
    caja.addEventListener("keydown", (e) => {
      if (e.key === "ArrowRight") mostrar(actual + 1);
      if (e.key === "ArrowLeft") mostrar(actual - 1);
    });
    let inicioX = null;
    img.addEventListener("pointerdown", (e) => { inicioX = e.clientX; });
    img.addEventListener("pointerup", (e) => {
      if (inicioX === null) return;
      const dx = e.clientX - inicioX; inicioX = null;
      if (Math.abs(dx) > 40) mostrar(actual + (dx < 0 ? 1 : -1));
    });
    caja.addEventListener("close", () => lenis?.start());
    caja.addEventListener("click", (e) => { if (e.target === caja) caja.close(); });
  }

  /* --- Ver todos los trabajos ---------------------------------------------- */
  document.querySelectorAll("[data-ver-todos]").forEach((b) => {
    const rejilla = document.getElementById(b.getAttribute("aria-controls"));
    const total = rejilla.children.length;
    b.addEventListener("click", () => {
      const recortada = rejilla.classList.toggle("recortada");
      b.setAttribute("aria-expanded", String(!recortada));
      b.textContent = recortada ? `Ver los ${total} trabajos` : "Ver menos";
      if (window.ScrollTrigger) ScrollTrigger.refresh();
    });
  });

  /* --- Movimiento ---------------------------------------------------------- */
  const sinMovimiento = () => raiz.classList.remove("anima");
  if (reducido || !window.gsap) { sinMovimiento(); return; }
  const { gsap } = window;
  if (window.ScrollTrigger) gsap.registerPlugin(ScrollTrigger);
  if (window.SplitText) gsap.registerPlugin(SplitText);

  // Scroll suave; las anclas pasan por Lenis.
  if (window.Lenis) {
    lenis = new Lenis({ lerp: 0.1, smoothWheel: true });
    lenis.on("scroll", () => window.ScrollTrigger && ScrollTrigger.update());
    gsap.ticker.add((t) => lenis.raf(t * 1000));
    gsap.ticker.lagSmoothing(0);
    document.querySelectorAll('a[href^="#"], a[href*="/#"]').forEach((a) => {
      a.addEventListener("click", (e) => {
        const url = new URL(a.href, location.href);
        if (url.pathname !== location.pathname || !url.hash) return;
        const destino = document.querySelector(url.hash);
        if (!destino) return;
        e.preventDefault();
        lenis.scrollTo(destino, { offset: -80, duration: 1.2 });
        history.replaceState(null, "", url.hash);
      });
    });
  }

  const sale = "expo.out";

  // Momento firma: el monograma se traza como una firma y luego se llena de lámina de oro.
  const lienzo = document.querySelector(".mono-lienzo");
  if (lienzo) {
    const trazo = lienzo.querySelector(".mono-trazo");
    const brillo = lienzo.querySelector(".mono-brillo-barra");
    gsap.set(lienzo, { opacity: 1 });
    const tl = gsap.timeline({ delay: 0.25 });
    if (trazo) {
      gsap.set(trazo, { strokeDasharray: 1, strokeDashoffset: 1, fillOpacity: 0 });
      tl.to(trazo, { strokeDashoffset: 0, duration: 2.4, ease: "power2.inOut" })
        .to(trazo, { fillOpacity: 1, duration: 1.1, ease: "power1.out" }, "-=0.55")
        .to(trazo, { strokeOpacity: 0, duration: 0.8, ease: "power1.out" }, "<0.3");
    }
    if (brillo) {
      tl.fromTo(brillo, { attr: { x: -900 } }, { attr: { x: 2600 }, duration: 1.6, ease: "power2.inOut" }, "-=0.6");
    }
    if (fino) {
      const rx = gsap.quickTo(lienzo, "rotationX", { duration: 0.9, ease: "power3.out" });
      const ry = gsap.quickTo(lienzo, "rotationY", { duration: 0.9, ease: "power3.out" });
      const heroe = document.querySelector(".heroe");
      heroe?.addEventListener("pointermove", (e) => {
        const r = heroe.getBoundingClientRect();
        ry(((e.clientX - r.left) / r.width - 0.5) * 14);
        rx(-((e.clientY - r.top) / r.height - 0.5) * 10);
      });
      heroe?.addEventListener("pointerleave", () => { rx(0); ry(0); });
    }
  }

  // Titular del héroe por líneas, con máscara.
  const titular = document.querySelector(".heroe h1");
  if (titular && window.SplitText) {
    document.fonts.ready.then(() => {
      SplitText.create(titular, {
        type: "lines", mask: "lines", autoSplit: true,
        onSplit: (s) => gsap.from(s.lines, { yPercent: 105, duration: 1.2, ease: sale, stagger: 0.09, delay: 0.15 }),
      });
    });
    gsap.from(".heroe .entrada, .heroe .acciones", { y: 18, opacity: 0, duration: 1, ease: sale, stagger: 0.12, delay: 0.7 });
  }

  // Revelados con propósito: cada bloque llega una vez, desde un estado ya legible.
  if (window.ScrollTrigger) {
    gsap.utils.toArray("[data-revela]").forEach((el) => {
      gsap.fromTo(el, { opacity: 0, y: 26 }, {
        opacity: 1, y: 0, duration: 1.1, ease: sale,
        scrollTrigger: { trigger: el, start: "top 86%", once: true },
      });
    });

    // Las marcas aparecen una por una, como se lee una lista.
    const marcas = gsap.utils.toArray(".marcas li");
    if (marcas.length) {
      gsap.from(marcas, {
        opacity: 0, y: 14, duration: 0.8, ease: sale, stagger: 0.06,
        scrollTrigger: { trigger: ".marcas", start: "top 85%", once: true },
      });
    }

    // La línea de la cita avanza con la lectura.
    const avance = document.querySelector(".pasos");
    if (avance) {
      gsap.fromTo(avance, { "--avance": 0 }, {
        "--avance": 1, ease: "none",
        scrollTrigger: { trigger: ".pasos", start: "top 70%", end: "bottom 55%", scrub: 0.6 },
      });
    }

    // Profundidad: las fotos del visor y el retrato se desplazan apenas más lento que la página.
    gsap.utils.toArray("[data-profundidad]").forEach((el) => {
      gsap.fromTo(el, { yPercent: -4 }, {
        yPercent: 4, ease: "none",
        scrollTrigger: { trigger: el, start: "top bottom", end: "bottom top", scrub: true },
      });
    });
  }

  raiz.classList.remove("anima");
})();
