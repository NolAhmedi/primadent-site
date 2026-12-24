"use strict";
(() => {
  const cfg = JSON.parse(document.getElementById("config").textContent);
  const t = cfg.text;

  // Clinic time, regardless of where the visitor's device is.
  const now = () => {
    const p = Object.fromEntries(new Intl.DateTimeFormat("en-CA", {
      timeZone: "Europe/Belgrade", year: "numeric", month: "2-digit", day: "2-digit",
      hour: "2-digit", minute: "2-digit", hourCycle: "h23",
    }).formatToParts(new Date()).map((x) => [x.type, x.value]));
    return { date: `${p.year}-${p.month}-${p.day}`, time: `${p.hour}:${p.minute}` };
  };
  const weekday = (date) => new Date(`${date}T12:00:00Z`).getUTCDay();
  const minutes = (s) => Number(s.slice(0, 2)) * 60 + Number(s.slice(3));
  const clock = (m) => `${String(Math.floor(m / 60)).padStart(2, "0")}:${String(m % 60).padStart(2, "0")}`;

  const menu = document.getElementById("menu");
  const nav = document.getElementById("nav");
  menu.hidden = false;
  document.body.classList.add("js");
  menu.addEventListener("click", () => {
    menu.setAttribute("aria-expanded", String(nav.classList.toggle("open")));
  });

  document.addEventListener("keydown", (event) => {
    if (event.key !== "Escape" || !nav.classList.contains("open")) return;
    nav.classList.remove("open");
    menu.setAttribute("aria-expanded", "false");
    menu.focus();
  });

  const header = document.querySelector("header");
  const onScroll = () => header.classList.toggle("scrolled", window.scrollY > 10);
  onScroll();
  window.addEventListener("scroll", onScroll, { passive: true });

  if ("IntersectionObserver" in window && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
    const observer = new IntersectionObserver((entries) => entries.forEach((entry) => {
      if (!entry.isIntersecting) return;
      entry.target.classList.add("in");
      observer.unobserve(entry.target);
    }), { rootMargin: "0px 0px -8% 0px" });
    const blocks = "main section:not(.hero, .pagehead) h2, .tech dl > div, .frame, .index li, .people li, .card:not(form), .band .wrap > div, .service, .mosaic figure, .doctor, .wide, .aside";
    document.querySelectorAll(blocks).forEach((el) => {
      // Never hide what is already on screen, or nest one reveal inside another.
      if (el.getBoundingClientRect().top < window.innerHeight || el.parentElement.closest(".reveal")) return;
      el.style.setProperty("--delay", `${([...el.parentElement.children].indexOf(el) % 4) * 0.1}s`);
      el.classList.add("reveal");
      observer.observe(el);
    });
  }

  const status = document.getElementById("open-status");
  const refresh = () => {
    const n = now();
    const day = weekday(n.date);
    document.querySelectorAll(".hours [data-day]")
      .forEach((row) => row.classList.toggle("today", row.dataset.day === String(day)));
    if (!status) return;
    const h = cfg.hours[day];
    const open = h && n.time >= h[0] && n.time < h[1];
    status.textContent = open ? t.open.replace("{t}", h[1]) : t.shut;
    status.classList.toggle("is-open", Boolean(open));
    status.hidden = false;
  };
  // A tab left open must not keep saying "open" after closing time.
  refresh();
  setInterval(refresh, 30000);
  document.addEventListener("visibilitychange", refresh);

  const gallery = document.getElementById("gallery");
  if (gallery && window.HTMLDialogElement) {
    const links = [...gallery.querySelectorAll("a")];
    const box = document.createElement("dialog");
    box.className = "lightbox";
    const photo = document.createElement("img");
    const caption = document.createElement("p");
    caption.id = "lightbox-caption";
    caption.setAttribute("aria-live", "polite");
    box.setAttribute("aria-labelledby", caption.id);
    let index = 0;
    const show = (i) => {
      index = (i + links.length) % links.length;
      photo.src = links[index].href;
      photo.alt = links[index].querySelector("img").alt;
      caption.textContent = `${photo.alt} (${index + 1}/${links.length})`;
    };
    const button = (name, label, action) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = name;
      b.textContent = label;
      b.addEventListener("click", action);
      return b;
    };
    box.append(photo, caption,
      button("prev", gallery.dataset.prev, () => show(index - 1)),
      button("next", gallery.dataset.next, () => show(index + 1)),
      button("close", gallery.dataset.close, () => box.close()));
    document.body.append(box);
    box.addEventListener("keydown", (e) => {
      if (e.key === "ArrowLeft") show(index - 1);
      if (e.key === "ArrowRight") show(index + 1);
    });
    box.addEventListener("click", (e) => { if (e.target === box) box.close(); });
    links.forEach((link, i) => link.addEventListener("click", (e) => {
      if (e.ctrlKey || e.metaKey || e.shiftKey) return;
      e.preventDefault();
      show(i);
      box.showModal();
    }));
  }

  const form = document.getElementById("booking");
  if (!form) return;
  form.hidden = false;
  const { date, time, tel, service } = form.elements;
  const today = now().date;
  date.min = today;
  date.max = `${Number(today.slice(0, 4)) + 1}${today.slice(4)}`;

  const wanted = new URLSearchParams(location.search).get("service");
  const match = [...service.options].find((o) => o.dataset.id === wanted);
  if (match) match.selected = true;

  const fillTimes = () => {
    const n = now();
    const value = date.value;
    const h = value ? cfg.hours[weekday(value)] : null;
    let error = "";
    if (value && value < n.date) error = t.past;
    else if (value && !h) error = t.sunday;
    date.setCustomValidity(error);
    const slots = [];
    if (h && !error) {
      for (let m = minutes(h[0]); m < minutes(h[1]); m += 30) {
        if (value > n.date || clock(m) > n.time) slots.push(clock(m));
      }
    }
    const label = error || (!value ? t.datefirst : slots.length ? t.choose : t.none);
    time.replaceChildren(new Option(label, ""), ...slots.map((s) => new Option(s, s)));
    if (error) date.reportValidity();
  };
  date.addEventListener("change", fillTimes);
  fillTimes();

  tel.addEventListener("input", () => tel.setCustomValidity(""));

  const result = document.getElementById("result");
  const output = result.querySelector("textarea");
  form.addEventListener("submit", (event) => {
    event.preventDefault();
    const digits = tel.value.replace(/\D/g, "");
    if (digits.length < 8 || digits.length > 15 || /[^\d\s+()/-]/.test(tel.value)) {
      tel.setCustomValidity(t.phone);
      tel.reportValidity();
      return;
    }
    // The page may have been open for a while: a chosen slot can have passed.
    const chosen = time.value;
    fillTimes();
    time.value = chosen;
    if (!form.reportValidity()) return;

    const data = new FormData(form);
    const lines = [t.hello, ""];
    for (const [key, label] of [["name", t.name], ["tel", t.tel], ["service", t.service],
      ["doctor", t.doctor], ["date", t.date], ["time", t.time]]) {
      const v = String(data.get(key)).trim();
      if (v) lines.push(`${label}: ${v}${key === "time" ? ` (${t.zone})` : ""}`);
    }
    const message = lines.join("\n");
    output.value = message;
    result.querySelector("p").textContent = t.sent;
    result.hidden = false;
    const byEmail = event.submitter?.value === "email" || !cfg.whatsapp;
    const link = byEmail
      ? `mailto:${cfg.email}?subject=${encodeURIComponent(t.subject)}&body=${encodeURIComponent(message)}`
      : `https://wa.me/${cfg.whatsapp}?text=${encodeURIComponent(message)}`;
    // Stays on screen in case the popup is blocked or no mail app is set up.
    const again = document.getElementById("send-link");
    again.href = link;
    again.textContent = byEmail ? t.openmail : t.openwa;
    if (byEmail) {
      location.href = link;
    } else {
      const win = window.open(link, "_blank");
      if (win) win.opener = null;
    }
  });

  document.getElementById("copy").addEventListener("click", async () => {
    try {
      await navigator.clipboard.writeText(output.value);
      result.querySelector("p").textContent = t.copied;
    } catch {
      output.select();
      result.querySelector("p").textContent = t.copyfail;
    }
  });
})();
