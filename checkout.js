/* Checkout: delivery details, order sent to Anna's email, PromptPay / bank QR, "payment sent" confirmation.
   Settings live in config.js (email, emailjs, orderEndpoint, payQr, payName, readyDays). */
(function () {
  const L = (en, th, ru) => ({ th, ru }[ui.lang] || en);
  const money0 = (n) => CONFIG.currency + Number(n).toLocaleString("en-US");
  let S = null;   // checkout state
  const esc2 = (s) => String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  function root() {
    let r = document.getElementById("checkout");
    if (!r) { r = document.createElement("div"); r.id = "checkout"; r.className = "co"; document.body.appendChild(r); r.addEventListener("click", onClick); r.addEventListener("input", onInput); r.addEventListener("submit", onSubmit); }
    return r;
  }
  function total() { return S.items.reduce((s, it) => s + (Number(it.price) || 0), 0); }
  const unpriced = () => S.items.some((it) => !(Number(it.price) > 0));

  window.openCheckout = function (items) {
    if (!items || !items.length) return;
    S = { step: 1, items: items.slice(), f: { name: "", email: "", contact: "", where: "phuket", address: "", pin: "", landmark: "", note: "" }, no: "RC-" + new Date().toISOString().slice(2, 10).replace(/-/g, "") + "-" + Math.random().toString(36).slice(2, 6).toUpperCase(), err: "" };
    draw(); document.body.classList.add("locked");
  };
  function close() { const r = document.getElementById("checkout"); if (r) r.remove(); document.body.classList.remove("locked"); S = null; }

  function itemsHtml() {
    return `<ul class="co-items">${S.items.map((it) => `<li><span>${esc2(it.title)}</span><b>${Number(it.price) > 0 ? money0(it.price) : L("price to confirm", "ยืนยันราคา", "цену уточним")}</b></li>`).join("")}</ul>
      <div class="co-total"><span>${L("Total", "รวม", "Итого")}</span><b>${unpriced() && !total() ? L("Anna will confirm", "แอนนาจะยืนยัน", "Анна подтвердит") : money0(total()) + (unpriced() ? " + " + L("items to confirm", "รายการที่ต้องยืนยัน", "позиции к уточнению") : "")}</b></div>`;
  }
  function draw() {
    const r = root(), f = S.f;
    let body = "";
    if (S.step === 1) {
      body = `<h2>${L("Your order", "คำสั่งซื้อของคุณ", "Твой заказ")}</h2>${itemsHtml()}
      <form class="co-form" id="co-form" novalidate>
        <label>${L("Your name (optional)", "ชื่อของคุณ (ไม่บังคับ)", "Имя (необязательно)")}<input name="name" value="${esc2(f.name)}" autocomplete="name"></label>
        <label>${L("Email *", "อีเมล *", "Email *")} <small>${L("(we send your order confirmation and payment QR here)", "(เราส่งการยืนยันและ QR ชำระเงินให้ที่นี่)", "(сюда придут подтверждение и QR для оплаты)")}</small><input name="email" type="email" value="${esc2(f.email)}" autocomplete="email"></label>
        <label>${L("Phone or Instagram *", "เบอร์โทรหรืออินสตาแกรม *", "Телефон или Instagram *")} <small>${L("(text only, no calls)", "(ข้อความเท่านั้น ไม่รับสาย)", "(только сообщения)")}</small><input name="contact" value="${esc2(f.contact)}" required></label>
        <fieldset><legend>${L("Delivery", "การจัดส่ง", "Доставка")}</legend>
          <label class="co-radio"><input type="radio" name="where" value="phuket" ${f.where === "phuket" ? "checked" : ""}> ${L("Phuket, by Grab (you pay the Grab fare)", "ภูเก็ต ส่งด้วย Grab (ผู้ซื้อจ่ายค่า Grab)", "Пхукет, через Grab (проезд оплачивает покупатель)")}</label>
          <label class="co-radio"><input type="radio" name="where" value="other" ${f.where === "other" ? "checked" : ""}> ${L("Outside Phuket (Anna will contact you to agree how to send it)", "นอกภูเก็ต (แอนนาจะติดต่อเพื่อตกลงการส่ง)", "За пределами Пхукета (Анна свяжется, чтобы договориться)")}</label>
        </fieldset>
        ${f.where === "phuket" ? `<fieldset class="co-sec"><legend>${L("Where should the Grab bring it?", "ให้ Grab ส่งไปที่ไหน", "Куда привезти Grab")}</legend>
          <label>${L("Address * (house or villa, street, area)", "ที่อยู่ * (บ้านหรือวิลล่า ถนน พื้นที่)", "Адрес * (дом или вилла, улица, район)")}<textarea name="address" rows="2">${esc2(f.address)}</textarea></label>
          <label>${L("Map pin (optional, paste a Google Maps link)", "ปักหมุดแผนที่ (วางลิงก์ Google Maps)", "Геометка (вставь ссылку Google Maps)")}<input name="pin" value="${esc2(f.pin)}" placeholder="https://maps.app.goo.gl/..."></label>
          <label>${L("Landmark (optional, for example next to 7-Eleven, blue gate)", "จุดสังเกต (เช่น ข้าง 7-Eleven ประตูสีฟ้า)", "Ориентир (например, рядом с 7-Eleven, синие ворота)")}<input name="landmark" value="${esc2(f.landmark)}"></label>
          <p class="small-note">${L("The map pin and the landmark help the driver find you.", "หมุดแผนที่และจุดสังเกตช่วยให้คนขับหาคุณเจอ", "Геометка и ориентир помогут водителю найти тебя.")}</p></fieldset>`
        : `<div class="co-other"><p>${L("For delivery outside Phuket, Anna will agree with you how to send it and what it costs.", "การจัดส่งนอกภูเก็ต แอนนาจะตกลงวิธีส่งและค่าส่งกับคุณ", "Для доставки за пределами Пхукета Анна договорится с тобой о способе и стоимости.")}</p>
          <a class="btn btn-line" href="${igLink()}" target="_blank" rel="noopener" data-co="ig2">${L("Contact Anna about delivery", "ติดต่อแอนนาเรื่องการจัดส่ง", "Написать Анне о доставке")}</a></div>`}
        <label>${L("Anything else we should know?", "มีอะไรอยากบอกเพิ่มไหม", "Что ещё нам нужно знать?")}<textarea name="note" rows="2">${esc2(f.note)}</textarea></label>
        ${S.err ? `<p class="co-err">${esc2(S.err)}</p>` : ""}
        <button type="submit" class="btn btn-ink wide">${L("Place order and pay", "สั่งซื้อและชำระเงิน", "Оформить и оплатить")}</button>
        <p class="small-note co-contact">${L("Questions? Contact Anna:", "มีคำถามไหม ติดต่อแอนนา:", "Вопросы? Напиши Анне:")} Instagram <a href="https://www.instagram.com/${CONFIG.instagram}/" target="_blank" rel="noopener">@${CONFIG.instagram}</a> · <a href="mailto:${CONFIG.email}">${CONFIG.email}</a>${CONFIG.phone ? " · " + CONFIG.phone : ""} (${L("text only, no calls", "ข้อความเท่านั้น ไม่รับสาย", "только сообщения, без звонков")})</p>
        <p class="small-note">${L("Next you see the QR code to pay. Anna confirms once the money arrives.", "ขั้นต่อไปคุณจะเห็น QR สำหรับชำระเงิน แอนนาจะยืนยันเมื่อเงินเข้า", "Дальше ты увидишь QR для оплаты. Анна подтвердит, когда деньги придут.")}</p>
      </form>`;
    } else if (S.step === 2) {
      body = `<h2>${L("Pay for your order", "ชำระเงิน", "Оплата заказа")}</h2>
      <p class="co-no">${L("Order number", "เลขที่คำสั่งซื้อ", "Номер заказа")}: <b>${S.no}</b></p>${itemsHtml()}
      <div class="co-qr"><img src="${esc2(CONFIG.payQr || "")}" alt="PromptPay QR" onerror="this.parentNode.classList.add('noimg');this.remove()"><p class="co-qr-missing">${L("Anna sends you the payment QR by email or in the chat.", "แอนนาจะส่ง QR ชำระเงินให้ทางอีเมลหรือแชท", "Анна пришлёт QR для оплаты по email или в чате.")}</p>
        ${CONFIG.payName ? `<p><b>${esc2(CONFIG.payName)}</b>${CONFIG.payBank ? " · " + esc2(CONFIG.payBank) : ""}</p>` : ""}</div>
      <ol class="co-steps"><li>${L("Open your banking app and scan the QR code", "เปิดแอปธนาคารแล้วสแกน QR", "Открой банковское приложение и отсканируй QR")}${total() ? ", " + L("pay", "ชำระ", "оплати") + " <b>" + money0(total()) + "</b>" : ""}.</li>
        <li>${L("Take a screenshot of the transfer", "แคปหน้าจอการโอน", "Сделай скриншот перевода")}.</li>
        <li>${L("Send the screenshot to Anna: reply to our email or message us on Instagram, with your order number", "ส่งสลิปให้แอนนา ตอบอีเมลหรือทัก Instagram พร้อมเลขที่คำสั่งซื้อ", "Отправь скриншот Анне: ответь на письмо или напиши в Instagram с номером заказа")}.</li></ol>
      <a class="btn btn-line wide" href="${igLink()}" target="_blank" rel="noopener" data-co="ig">${L("Send the screenshot on Instagram", "ส่งสลิปทาง Instagram", "Отправить скриншот в Instagram")}</a>
      <button type="button" class="btn btn-ink wide" data-co="paid">${L("I have paid", "ฉันชำระเงินแล้ว", "Я оплатил(а)")}</button>`;
    } else {
      body = `<div class="co-done"><div class="co-check">✓</div><h2>${L("Payment sent, thank you!", "ส่งการชำระเงินแล้ว ขอบคุณ!", "Оплата отправлена, спасибо!")}</h2>
      <p>${L("Order number", "เลขที่คำสั่งซื้อ", "Номер заказа")}: <b>${S.no}</b></p>
      <p>${L("Anna will check the payment and confirm by message. Your order will be ready in about", "แอนนาจะตรวจสอบการชำระเงินและยืนยันทางข้อความ คำสั่งซื้อจะพร้อมใน", "Анна проверит оплату и подтвердит сообщением. Заказ будет готов примерно через")} <b>${esc2(CONFIG.readyDays || "5 to 7")} ${L("days", "วัน", "дней")}</b>.</p>
      <p class="small-note">${L("Please send your transfer screenshot if you have not yet. No calls please, text only.", "กรุณาส่งสลิปการโอนหากยังไม่ได้ส่ง ไม่รับสาย ข้อความเท่านั้น", "Пожалуйста, пришли скриншот перевода, если ещё не отправил(а). Без звонков, только сообщения.")}</p>
      <button type="button" class="btn btn-ink wide" data-co="close">${L("Back to the shop", "กลับไปที่ร้าน", "Вернуться в магазин")}</button></div>`;
    }
    r.innerHTML = `<div class="co-back" data-co="close"></div><div class="co-panel" role="dialog" aria-modal="true"><button type="button" class="co-x" data-co="close" aria-label="Close">✕</button>${body}</div>`;
    (S.bad || []).forEach((n) => { const el = r.querySelector("[name=" + n + "]"); if (el && el.closest("label")) el.closest("label").classList.add("bad"); });
    const p = r.querySelector(".co-panel"); if (p && !(S.bad && S.bad.length)) p.scrollTop = 0;
  }
  function onInput(e) { const t = e.target; if (S && S.bad && S.bad.includes(t.name)) { S.bad = S.bad.filter((x) => x !== t.name); const lb = t.closest("label"); if (lb) lb.classList.remove("bad"); } if (S && t.name && S.f.hasOwnProperty(t.name) && t.type !== "radio") S.f[t.name] = t.value; if (S && t.name === "where") { S.f.where = t.value; draw(); } }
  function orderMessage() {
    const f = S.f, lines = [`New order ${S.no}`, "", `Name: ${f.name}`, `Email: ${f.email || "-"}`, `Phone / Instagram: ${f.contact}`, `Delivery: ${f.where === "phuket" ? "Phuket, by Grab (customer pays the fare)" : "Outside Phuket, contact the customer"}`, `Address: ${f.address || "-"}`, `Map pin: ${f.pin || "-"}`, `Landmark: ${f.landmark || "-"}`, `Note: ${f.note || "-"}`, "", "Items:"];
    S.items.forEach((it, i) => lines.push(`#${i + 1} ${it.title}${Number(it.price) > 0 ? " - " + money0(it.price) : ""}`, it.text || "", ""));
    lines.push(`Total: ${total() ? money0(total()) : "to confirm"}${unpriced() && total() ? " + items to confirm" : ""}`);
    return lines.join("\n");
  }
  async function send() {
    const msg = orderMessage(), f = S.f;
    try {
      const E = CONFIG.emailjs;
      if (E && E.key && E.service && E.template) {
        const r = await fetch("https://api.emailjs.com/api/v1.0/email/send", { method: "POST", headers: { "Content-Type": "application/json" }, body: JSON.stringify({ service_id: E.service, template_id: E.template, user_id: E.key, template_params: { order_no: S.no, name: f.name.trim() || "there", email: f.email, contact: f.contact, delivery: f.where, address: [f.address, f.pin, f.landmark].filter(Boolean).join(" | "), note: f.note, total: total() ? money0(total()) : "to confirm", message: msg, to_email: CONFIG.email } }) });
        if (r.ok) return "sent";
      }
      if (CONFIG.orderEndpoint) {
        const r = await fetch(CONFIG.orderEndpoint, { method: "POST", headers: { "Content-Type": "application/json", Accept: "application/json" }, body: JSON.stringify({ order_no: S.no, name: f.name, email: f.email, _replyto: f.email || undefined, contact: f.contact, delivery: f.where, address: f.address, note: f.note, total: total(), message: msg }) });
        if (r.ok) return "sent";
      }
    } catch (e) { /* fall through to the email app */ }
    copyText(msg).catch(() => {});
    window.location.href = `mailto:${CONFIG.email}?subject=${encodeURIComponent("Order " + S.no)}&body=${encodeURIComponent(msg)}`;
    return "mailto";
  }
  async function onSubmit(e) {
    e.preventDefault(); if (!S || S.step !== 1) return;
    const f = S.f;
    const bad = [];
    if (!/^\S+@\S+\.\S+$/.test(f.email.trim())) bad.push("email");
    if (!f.contact.trim()) bad.push("contact");
    if (f.where === "phuket" && !f.address.trim()) bad.push("address");
    if (bad.length) { S.bad = bad; S.err = L("Please fill in the rest: " + bad.map((k) => ({ email: "a valid email", contact: "your phone or Instagram", address: "the delivery address" }[k])).join(", ") + ".", "กรุณากรอกข้อมูลที่เหลือ", "Пожалуйста, заполни остальное."); draw(); const first = document.querySelector("#checkout [name=" + bad[0] + "]"); if (first) { first.scrollIntoView({ block: "center" }); first.focus(); } return; }
    S.bad = [];
    S.err = ""; const btn = e.target.querySelector("button[type=submit]"); if (btn) { btn.disabled = true; btn.textContent = "…"; }
    S.how = await send(); S.step = 2; draw();
  }
  function onClick(e) {
    const b = e.target.closest("[data-co]"); if (!b) return;
    const a = b.dataset.co;
    if (a === "close") { if (S && S.step === 3) { try { setCart([]); } catch (x) {} } close(); return; }
    if (a === "ig2") { copyText("Hi Anna! I would like to arrange delivery outside Phuket for my order 💛").catch(() => {}); return; }
    if (a === "ig") { copyText("Hi Anna! Order " + S.no + ": here is my transfer screenshot 💛").catch(() => {}); return; }
    if (a === "paid") { S.step = 3; draw(); }
  }
  document.addEventListener("keydown", (e) => { if (e.key === "Escape" && S) close(); });
})();
