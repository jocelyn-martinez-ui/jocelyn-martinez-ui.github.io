(() => {
  const list = JSON.parse(document.getElementById('art-data').textContent);
  const get = (id) => document.getElementById(id);
  get('select').addEventListener('change', (event) => {
    const asset = list[Number(event.target.value)];
    const proof = get('proof');
    proof.width = asset.w; proof.height = asset.h;
    proof.alt = asset.alt; proof.src = 'exports/' + asset.slug + '.png';
    get('category').textContent = asset.category;
    get('assetname').textContent = asset.title;
    get('assetdim').textContent = asset.w + ' × ' + asset.h + ' px · RGB';
    get('decision').textContent = asset.decision;
    get('source').href = 'art/' + asset.slug + '.svg';
    get('flat').href = proof.src;
  });
})();
