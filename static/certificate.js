/* "Download PDF" on the certificate page. The PDF is made in the browser, so it needs no
   internet and no extra Python packages, and names in any language print correctly.
   Each certificate is drawn as a picture and placed on its own A4 landscape page. */
(function () {
  "use strict";
  var saved = !document.body.hasAttribute("data-once");   // students are warned before leaving unsaved
  window.addEventListener("afterprint", function () { saved = true; });
  window.addEventListener("beforeunload", function (e) { if (!saved) { e.preventDefault(); e.returnValue = ""; } });

  function makePdf(pages) {           // pages: [{jpeg: Uint8Array, w, h}]
    var parts = [], size = 0, offsets = [], enc = new TextEncoder();
    function add(x) { if (typeof x === "string") x = enc.encode(x); parts.push(x); size += x.length; }
    function obj(n, text) { offsets[n] = size; add(n + " 0 obj\n" + text); }
    var W = 841.89, H = 595.28, kids = pages.map(function (_, i) { return (3 + i * 3) + " 0 R"; }).join(" ");
    add("%PDF-1.4\n");
    obj(1, "<< /Type /Catalog /Pages 2 0 R >>\nendobj\n");
    obj(2, "<< /Type /Pages /Count " + pages.length + " /Kids [" + kids + "] >>\nendobj\n");
    pages.forEach(function (p, i) {
      var n = 3 + i * 3, draw = "q " + W + " 0 0 " + H + " 0 0 cm /Im Do Q";
      obj(n, "<< /Type /Page /Parent 2 0 R /MediaBox [0 0 " + W + " " + H + "] /Resources << /XObject << /Im " +
             (n + 1) + " 0 R >> >> /Contents " + (n + 2) + " 0 R >>\nendobj\n");
      obj(n + 1, "<< /Type /XObject /Subtype /Image /Width " + p.w + " /Height " + p.h +
                 " /ColorSpace /DeviceRGB /BitsPerComponent 8 /Filter /DCTDecode /Length " + p.jpeg.length + " >>\nstream\n");
      add(p.jpeg); add("\nendstream\nendobj\n");
      obj(n + 2, "<< /Length " + draw.length + " >>\nstream\n" + draw + "\nendstream\nendobj\n");
    });
    var start = size, count = offsets.length;
    add("xref\n0 " + count + "\n0000000000 65535 f \n");
    for (var n = 1; n < count; n++) add(("0000000000" + offsets[n]).slice(-10) + " 00000 n \n");
    add("trailer\n<< /Size " + count + " /Root 1 0 R >>\nstartxref\n" + start + "\n%%EOF\n");
    return new Blob(parts, { type: "application/pdf" });
  }

  async function picture(cert) {
    var c = await html2canvas(cert, { scale: 2.5, backgroundColor: "#ffffff", logging: false, windowWidth: 1300 });
    var raw = atob(c.toDataURL("image/jpeg", 0.92).split(",")[1]), bytes = new Uint8Array(raw.length);
    for (var i = 0; i < raw.length; i++) bytes[i] = raw.charCodeAt(i);
    var page = { jpeg: bytes, w: c.width, h: c.height };
    c.width = c.height = 0;           // free the memory before the next page
    return page;
  }

  var btn = document.getElementById("download"), label = btn.textContent;
  btn.addEventListener("click", async function () {
    btn.disabled = true;
    try {
      var certs = document.querySelectorAll(".cert"), pages = [];
      for (var i = 0; i < certs.length; i++) {
        btn.textContent = certs.length > 1 ? "Making page " + (i + 1) + " of " + certs.length + "…" : "Making PDF…";
        pages.push(await picture(certs[i]));
      }
      var a = document.createElement("a");
      a.href = URL.createObjectURL(makePdf(pages));
      a.download = btn.getAttribute("data-name").replace(/[\\\/:*?"<>|]+/g, " ").trim() + ".pdf";
      document.body.appendChild(a); a.click(); a.remove();
      setTimeout(function () { URL.revokeObjectURL(a.href); }, 60000);
      saved = true;
    } catch (err) {
      alert("The PDF could not be made on this device. Please use the Print button and choose \"Save as PDF\".");
    }
    btn.disabled = false; btn.textContent = label;
  });
})();
