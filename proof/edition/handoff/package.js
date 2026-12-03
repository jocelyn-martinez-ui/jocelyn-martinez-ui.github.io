/* ZIP headers and CRCs are prepared by Python's zipfile module. On demand,
   combine those headers with the checked files already served by the site. */
const formButton = document.querySelector("#build-package");
const deliveryStatus = document.querySelector("#package-status");
const download = document.querySelector("#ready-download");
const toBytes = encoded => Uint8Array.from(atob(encoded), char => char.charCodeAt(0));
let lastUrl;
async function buildPackage() {
  if (formButton.disabled) return;
  formButton.disabled = true;
  download.hidden = true;
  deliveryStatus.textContent = "Reading the delivery inventory…";
  try {
    const inventory = await fetch("package.json", {cache: "no-cache"});
    if (!inventory.ok) throw new Error("inventory");
    const manifest = await inventory.json();
    const pieces = new Array(manifest.files.length * 2);
    let complete = 0;
    let next = 0;
    async function worker() {
      while (next < manifest.files.length) {
        const i = next++;
        const file = manifest.files[i];
        const response = await fetch(file.url);
        if (!response.ok) throw new Error(file.url);
        const data = new Uint8Array(await response.arrayBuffer());
        if (data.length !== file.size) throw new Error(file.url);
        const digest = await crypto.subtle.digest("SHA-256", data);
        const hash = Array.from(new Uint8Array(digest), v => v.toString(16).padStart(2,"0")).join("");
        if (hash !== file.sha256) throw new Error(file.url);
        pieces[2*i] = toBytes(file.header);
        pieces[2*i+1] = data;
        complete++;
        deliveryStatus.textContent = "Verified " + complete + " of " + manifest.files.length + " files.";
      }
    }
    const results = await Promise.allSettled(Array.from({length:4}, worker));
    if (results.some(result => result.status === "rejected")) throw new Error("file");
    pieces.push(toBytes(manifest.directory));
    const zip = new Blob(pieces, {type: "application/zip"});
    if (zip.size !== manifest.bytes) throw new Error("package length");
    if (lastUrl) URL.revokeObjectURL(lastUrl);
    lastUrl = URL.createObjectURL(zip);
    download.href = lastUrl;
    download.hidden = false;
    download.focus();
    deliveryStatus.textContent = "Ready to save. " + manifest.files.length + " files verified.";
  } catch (error) {
    deliveryStatus.textContent = "The package could not be verified. Retry or use the individual source downloads below.";
  } finally {
    formButton.disabled = false;
  }
}
formButton.addEventListener("click", buildPackage);
