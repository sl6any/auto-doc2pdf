const dropzone = document.getElementById('dropzone');
const fileInput = document.getElementById('file-input');
const progressWrap = document.getElementById('progress-wrap');
const progressBar = document.getElementById('progress-bar');
const progressText = document.getElementById('progress-text');
const fileNameEl = document.getElementById('file-name');
const result = document.getElementById('result');
const resultMsg = document.getElementById('result-msg');
const downloadLink = document.getElementById('download-link');
const errorBox = document.getElementById('error');
document.getElementById('year').textContent = new Date().getFullYear();

const ACCEPTED = ['.doc','.docx','.rtf','.odt','.ppt','.pptx','.odp'];

function showError(msg) {
  errorBox.textContent = msg;
  errorBox.classList.remove('hidden');
  result.classList.add('hidden');
  progressWrap.classList.add('hidden');
}

function resetUI() {
  errorBox.classList.add('hidden');
  result.classList.add('hidden');
  progressWrap.classList.add('hidden');
  progressBar.style.width = '0%';
  progressText.textContent = '0%';
}

function isAccepted(name) {
  const lower = name.toLowerCase();
  return ACCEPTED.some(ext => lower.endsWith(ext));
}

function upload(file) {
  resetUI();
  if (!isAccepted(file.name)) {
    showError('Unsupported file type. Please upload: ' + ACCEPTED.join(', '));
    return;
  }

  const xhr = new XMLHttpRequest();
  xhr.open('POST', '/api/convert');

  xhr.upload.addEventListener('progress', (e) => {
    if (e.lengthComputable) {
      const pct = Math.round((e.loaded / e.total) * 100);
      progressWrap.classList.remove('hidden');
      fileNameEl.textContent = file.name;
      progressBar.style.width = pct + '%';
      progressText.textContent = pct + '%';
    }
  });

  xhr.responseType = 'blob';

  xhr.onreadystatechange = () => {
    if (xhr.readyState === 4) {
      if (xhr.status === 200) {
        const blob = xhr.response;
        const url = URL.createObjectURL(blob);
        downloadLink.href = url;
        const base = file.name.replace(/\.[^.]+$/, '');
        downloadLink.download = base + '.pdf';
        resultMsg.textContent = 'Conversion complete!';
        result.classList.remove('hidden');
        errorBox.classList.add('hidden');
      } else {
        // Try to parse JSON error
        try {
          const txt = new TextDecoder().decode(xhr.response);
          const data = JSON.parse(txt);
          showError(data.error || 'Conversion failed.');
        } catch (e) {
          showError('Conversion failed. Server returned status ' + xhr.status + '.');
        }
      }
    }
  };

  const form = new FormData();
  form.append('file', file);
  xhr.send(form);
}

dropzone.addEventListener('dragover', (e) => {
  e.preventDefault();
  dropzone.classList.add('dragover');
});
dropzone.addEventListener('dragleave', () => {
  dropzone.classList.remove('dragover');
});
dropzone.addEventListener('drop', (e) => {
  e.preventDefault();
  dropzone.classList.remove('dragover');
  if (e.dataTransfer.files && e.dataTransfer.files[0]) {
    upload(e.dataTransfer.files[0]);
  }
});
dropzone.addEventListener('click', () => fileInput.click());
fileInput.addEventListener('change', () => {
  if (fileInput.files && fileInput.files[0]) {
    upload(fileInput.files[0]);
  }
});
