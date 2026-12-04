(() => {
  const news = document.getElementById('news');
  const giving = document.getElementById('giving');
  const save = document.getElementById('save');
  const stop = document.getElementById('stop');
  save.addEventListener('click', () => {
    const topics = [];
    if (news.checked) topics.push('campus stories');
    if (giving.checked) topics.push('giving invitations');
    const message = topics.length ? 'Robin’s demo topics are ' + topics.join(' and ') + '.' : 'Both topics are paused for this demo reader.';
    document.getElementById('saved').textContent = message;
  });
  stop.addEventListener('click', () => {
    news.checked = false;
    giving.checked = false;
    for (const control of [news,giving,save,stop]) control.disabled = true;
    document.getElementById('saved').textContent = '';
    document.getElementById('stopped').textContent = 'Robin is unsubscribed for this preview. All campaign sends are suppressed in this example.';
  });
})();
