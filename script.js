const videoInput = document.getElementById('videoInput');
const faceInput = document.getElementById('faceInput');
const videoPreview = document.getElementById('videoPreview');
const facePreview = document.getElementById('facePreview');
const videoEmpty = document.getElementById('videoEmpty');
const faceEmpty = document.getElementById('faceEmpty');
const videoName = document.getElementById('videoName');
const faceName = document.getElementById('faceName');
const apiKey = document.getElementById('apiKey');
const toggleKey = document.getElementById('toggleKey');
const generateBtn = document.getElementById('generateBtn');
const formMessage = document.getElementById('formMessage');
const statusPill = document.getElementById('statusPill');

let videoObjectUrl = null;
let faceObjectUrl = null;

videoInput.addEventListener('change', () => {
  const file = videoInput.files[0];
  if (!file) return;
  if (videoObjectUrl) URL.revokeObjectURL(videoObjectUrl);
  videoObjectUrl = URL.createObjectURL(file);
  videoPreview.src = videoObjectUrl;
  videoPreview.hidden = false;
  videoEmpty.hidden = true;
  videoName.textContent = file.name;
});

faceInput.addEventListener('change', () => {
  const file = faceInput.files[0];
  if (!file) return;
  if (faceObjectUrl) URL.revokeObjectURL(faceObjectUrl);
  faceObjectUrl = URL.createObjectURL(file);
  facePreview.src = faceObjectUrl;
  facePreview.hidden = false;
  faceEmpty.hidden = true;
  faceName.textContent = file.name;
});

toggleKey.addEventListener('click', () => {
  const show = apiKey.type === 'password';
  apiKey.type = show ? 'text' : 'password';
  toggleKey.textContent = show ? 'Hide' : 'Show';
});

['videoDrop', 'faceDrop'].forEach((id) => {
  const zone = document.getElementById(id);
  ['dragenter', 'dragover'].forEach(eventName => zone.addEventListener(eventName, e => {
    e.preventDefault(); zone.classList.add('dragover');
  }));
  ['dragleave', 'drop'].forEach(eventName => zone.addEventListener(eventName, e => {
    e.preventDefault(); zone.classList.remove('dragover');
  }));
});

generateBtn.addEventListener('click', () => {
  if (!videoInput.files[0] || !faceInput.files[0]) {
    formMessage.textContent = 'Please select both a source video and a face image.';
    statusPill.textContent = 'Missing files';
    return;
  }
  if (!document.getElementById('consent').checked) {
    formMessage.textContent = 'Please confirm that you have permission to use both media files.';
    statusPill.textContent = 'Permission needed';
    return;
  }
  if (!apiKey.value.trim()) {
    formMessage.textContent = 'Add an API key after choosing a provider. No key is sent in this frontend prototype.';
    statusPill.textContent = 'API key needed';
    return;
  }

  // Intentionally no API request here. API keys must be handled by a secure backend,
  // never directly from browser JavaScript.
  formMessage.textContent = 'Your files are ready. Real processing will be enabled after the secure backend and provider adapters are added.';
  statusPill.textContent = 'Frontend ready';
});
