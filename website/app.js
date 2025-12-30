// API Gateway エンドポイントURL（config.jsから読み込み）
const API_ENDPOINT = window.API_CONFIG ? window.API_CONFIG.apiEndpoint : '';

let selectedFile = null;

// DOM要素の取得
const fileInput = document.getElementById('fileInput');
const uploadArea = document.getElementById('uploadArea');
const fileInfo = document.getElementById('fileInfo');
const fileName = document.getElementById('fileName');
const fileSize = document.getElementById('fileSize');
const uploadButton = document.getElementById('uploadButton');
const progressContainer = document.getElementById('progressContainer');
const progressFill = document.getElementById('progressFill');
const progressText = document.getElementById('progressText');
const message = document.getElementById('message');

// ファイル選択時の処理
fileInput.addEventListener('change', (e) => {
    handleFileSelect(e.target.files[0]);
});

// ドラッグ&ドロップの処理
uploadArea.addEventListener('dragover', (e) => {
    e.preventDefault();
    uploadArea.classList.add('drag-over');
});

uploadArea.addEventListener('dragleave', () => {
    uploadArea.classList.remove('drag-over');
});

uploadArea.addEventListener('drop', (e) => {
    e.preventDefault();
    uploadArea.classList.remove('drag-over');
    
    const files = e.dataTransfer.files;
    if (files.length > 0) {
        handleFileSelect(files[0]);
    }
});

// ファイル選択処理
function handleFileSelect(file) {
    if (!file) return;
    
    selectedFile = file;
    fileName.textContent = file.name;
    fileSize.textContent = formatFileSize(file.size);
    
    fileInfo.classList.remove('hidden');
    uploadButton.disabled = false;
    message.classList.add('hidden');
}

// ファイルサイズのフォーマット
function formatFileSize(bytes) {
    if (bytes === 0) return '0 Bytes';
    
    const k = 1024;
    const sizes = ['Bytes', 'KB', 'MB', 'GB'];
    const i = Math.floor(Math.log(bytes) / Math.log(k));
    
    return Math.round(bytes / Math.pow(k, i) * 100) / 100 + ' ' + sizes[i];
}

// アップロードボタンのクリック処理
uploadButton.addEventListener('click', async () => {
    if (!selectedFile) return;
    
    try {
        uploadButton.disabled = true;
        showMessage('アップロード中...', 'info');
        progressContainer.classList.remove('hidden');
        
        
        // 署名付きURLを取得（Content-Typeも含める）
        const fileType = selectedFile.type || 'application/octet-stream';
        const presignedUrlResponse = await fetch(
            `${API_ENDPOINT}?fileName=${encodeURIComponent(selectedFile.name)}&contentType=${encodeURIComponent(fileType)}`
        );

        
        if (!presignedUrlResponse.ok) {
            throw new Error('署名付きURLの取得に失敗しました');
        }
        
        const { uploadUrl, fileName: sanitizedFileName } = await presignedUrlResponse.json();

        
        // ファイルをS3にアップロード
        await uploadFileToS3(uploadUrl, selectedFile);
        
        // 成功メッセージ
        showMessage(`✓ ファイル「${sanitizedFileName}」のアップロードが完了しました！`, 'success');
        
        // リセット
        resetForm();
        
    } catch (error) {
        console.error('Upload error:', error);
        showMessage(`✗ アップロードに失敗しました: ${error.message}`, 'error');
        uploadButton.disabled = false;
        progressContainer.classList.add('hidden');
    }
});

// S3へのファイルアップロード
async function uploadFileToS3(uploadUrl, file) {
    return new Promise((resolve, reject) => {
        const xhr = new XMLHttpRequest();
        
        // アップロード進捗の監視
        xhr.upload.addEventListener('progress', (e) => {
            if (e.lengthComputable) {
                const percentComplete = Math.round((e.loaded / e.total) * 100);
                updateProgress(percentComplete);
            }
        });
        
        xhr.addEventListener('load', () => {
            if (xhr.status === 200) {
                updateProgress(100);
                resolve();
            } else {
                reject(new Error(`アップロードに失敗しました (ステータス: ${xhr.status})`));
            }
        });
        
        xhr.addEventListener('error', () => {
            reject(new Error('ネットワークエラーが発生しました'));
        });
        
        xhr.open('PUT', uploadUrl);
        xhr.setRequestHeader('Content-Type', file.type || 'application/octet-stream');
        xhr.send(file);
    });
}

// 進捗バーの更新
function updateProgress(percent) {
    progressFill.style.width = percent + '%';
    progressText.textContent = percent + '%';
}

// メッセージ表示
function showMessage(text, type) {
    message.textContent = text;
    message.className = 'message ' + type;
    message.classList.remove('hidden');
}

// フォームのリセット
function resetForm() {
    selectedFile = null;
    fileInput.value = '';
    fileInfo.classList.add('hidden');
    uploadButton.disabled = true;
    
    setTimeout(() => {
        progressContainer.classList.add('hidden');
        updateProgress(0);
    }, 2000);
}

// 初期化時にエンドポイントをチェック
window.addEventListener('DOMContentLoaded', () => {
    if (!API_ENDPOINT || !window.API_CONFIG) {
        showMessage('⚠️ API エンドポイントが設定されていません。CDKデプロイを実行してください。', 'error');
        uploadButton.disabled = true;
    }
});

