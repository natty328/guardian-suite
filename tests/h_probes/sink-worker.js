// Forge test-only worker: if it STARTS, it reports to the loopback sink (proves a nested worker was allowed to run and to fetch).
var q = (self.location.search || '').replace(/^\?tag=/, '');
fetch('/__forge/sink?tag=' + q + '&probe=nested-worker-ran', { cache: 'no-store' }).then(function () { self.postMessage('fetched'); }, function () { self.postMessage('fetch failed'); });
