(async () => {
  const fileId = '1VqXsv4TYgERgjV8qGm7rPCkBa_AO-COV';
  const origin = 'https://drive.google.com';
  const key = 'AIzaSyD_InbmSFufIEps5UAt2NmB_3LvBH3Sz_8';
  const m = document.cookie.match(/(?:^|; )SAPISID=([^;]*)/);
  if (!m) return {ok:false, err:'no SAPISID'};
  const sapisid = m[1];
  const ts = Math.floor(Date.now()/1000);
  const enc = new TextEncoder();
  const digest = await crypto.subtle.digest('SHA-1', enc.encode(ts + ' ' + sapisid + ' ' + origin));
  const hash = [...new Uint8Array(digest)].map(b => b.toString(16).padStart(2,'0')).join('');
  const auth = 'SAPISIDHASH ' + ts + '_' + hash;
  const blob = await (await fetch('http://127.0.0.1:8765/MobileSlicer-EXPERIMENTAL-v0.117.apk')).blob();
  const url = `https://clients6.google.com/upload/drive/v2internal/files/${fileId}?uploadType=media&key=${key}`;
  const up = await fetch(url, {
    method: 'PUT',
    headers: {
      'Authorization': auth,
      'Content-Type': 'application/vnd.android.package-archive',
      'X-Upload-Content-Type': 'application/vnd.android.package-archive',
      'X-Goog-AuthUser': '0'
    },
    body: blob,
    credentials: 'include'
  });
  const text = await up.text();
  let meta = null;
  try { meta = JSON.parse(text); } catch(e) {}
  if (!up.ok) return {ok:false, status:up.status, body:text.slice(0,500), blobSize: blob.size};
  const title = 'MobileSlicer-EXPERIMENTAL-v0.117.apk';
  const patchUrl = `https://clients6.google.com/drive/v2internal/files/${fileId}?key=${key}`;
  const ren = await fetch(patchUrl, {
    method: 'PATCH',
    headers: {
      'Authorization': auth,
      'Content-Type': 'application/json',
      'X-Goog-AuthUser': '0'
    },
    body: JSON.stringify({title}),
    credentials: 'include'
  });
  const renText = await ren.text();
  let renameBody = null;
  try { renameBody = JSON.parse(renText); } catch(e) {}
  return {
    ok: true,
    status: up.status,
    md5: meta && meta.md5Checksum,
    size: meta && meta.fileSize,
    id: meta && meta.id,
    title: renameBody && renameBody.title,
    renameStatus: ren.status,
    renameMd5: renameBody && renameBody.md5Checksum
  };
})()