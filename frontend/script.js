document.addEventListener('DOMContentLoaded', () => {
    const newsInput = document.getElementById('newsInput');
    const imageInput = document.getElementById('imageInput');
    const imagePreview = document.getElementById('imagePreview');
    const previewImg = imagePreview.querySelector('img');
    const removeImgBtn = document.getElementById('removeImg');
    const verifyBtn = document.getElementById('verifyBtn');
    
    const loadingState = document.getElementById('loadingState');
    const resultArea = document.getElementById('resultArea');
    
    const verdictBadge = document.getElementById('verdictBadge');
    const confidenceFill = document.getElementById('confidenceFill');
    const confidenceText = document.getElementById('confidenceText');
    const extractedClaim = document.getElementById('extractedClaim');
    const explanationText = document.getElementById('explanationText');
    const sourcesList = document.getElementById('sourcesList');

    // Image Input Handling
    imageInput.addEventListener('change', (e) => {
        const file = e.target.files[0];
        if (file) {
            const reader = new FileReader();
            reader.onload = (event) => {
                previewImg.src = event.target.result;
                imagePreview.classList.remove('hidden');
            };
            reader.readAsDataURL(file);
        }
    });

    removeImgBtn.addEventListener('click', () => {
        imageInput.value = '';
        imagePreview.classList.add('hidden');
        previewImg.src = '';
    });

    verifyBtn.addEventListener('click', async () => {
        const text = newsInput.value.trim();
        const imageFile = imageInput.files[0];

        if (!text && !imageFile) {
            alert('Please enter some news text or upload an image.');
            return;
        }

        // Reset UI
        resultArea.classList.add('hidden');
        loadingState.classList.remove('hidden');
        verifyBtn.disabled = true;

        try {
            const formData = new FormData();
            if (text) formData.append('text', text);
            if (imageFile) formData.append('image', imageFile);

            const response = await fetch('/verify-news', {
                method: 'POST',
                body: formData // Fetch handles multipart/form-data boundary automatically
            });

            if (!response.ok) {
                const errData = await response.json();
                throw new Error(errData.detail || 'Verification failed');
            }

            const data = await response.json();
            displayResults(data);
        } catch (error) {
            console.error(error);
            alert('Error: ' + error.message);
        } finally {
            loadingState.classList.add('hidden');
            verifyBtn.disabled = false;
        }
    });

    function displayResults(data) {
        // Verdict Badge
        verdictBadge.textContent = data.verdict;
        verdictBadge.className = 'badge ' + data.verdict.toLowerCase();

        // Confidence
        confidenceFill.style.width = data.confidence + '%';
        confidenceText.textContent = data.confidence + '%';
        
        // Confidence Color logic
        if (data.confidence > 80) confidenceFill.style.background = '#22c55e';
        else if (data.confidence > 50) confidenceFill.style.background = '#f59e0b';
        else confidenceFill.style.background = '#ef4444';

        // Claims
        extractedClaim.textContent = data.claims[0] || 'Unknown';

        // Explanation
        explanationText.textContent = data.explanation;

        // Multimodal Section
        const multimodalSection = document.getElementById('multimodalSection');
        const ocrText = document.getElementById('ocrText');
        const lensList = document.getElementById('lensList');

        if (data.image_evidence && (data.image_evidence.ocr || data.image_evidence.lens)) {
            multimodalSection.classList.remove('hidden');
            
            // Metadata Extraction
            ocrText.textContent = data.image_evidence.ocr?.ocr_text || 'No metadata could be extracted from this image.';
            
            // Visual Analysis
            lensList.innerHTML = '';
            const titles = data.image_evidence.lens?.titles || [];
            if (titles.length > 0) {
                titles.forEach(title => {
                    const li = document.createElement('li');
                    li.textContent = title;
                    lensList.appendChild(li);
                });
            } else {
                lensList.innerHTML = '<li>No visual matches found in database.</li>';
            }
        } else {
            multimodalSection.classList.add('hidden');
        }

        // Key Insights
        const insightsList = document.getElementById('insightsList');
        insightsList.innerHTML = '';
        if (data.key_insights && data.key_insights.length > 0) {
            data.key_insights.forEach(insight => {
                const li = document.createElement('li');
                li.style.background = 'rgba(129, 140, 248, 0.1)';
                li.style.color = 'var(--accent-secondary)';
                li.style.border = '1px solid rgba(129, 140, 248, 0.2)';
                li.textContent = insight;
                insightsList.appendChild(li);
            });
        }

        // Evidence (Synthesized)
        const synthesizedEvidence = document.getElementById('synthesizedEvidence');
        synthesizedEvidence.textContent = data.synthesized_evidence || 'No synthesized evidence available.';

        // Sources
        sourcesList.innerHTML = '';
        if (data.sources && data.sources.length > 0) {
            data.sources.forEach(src => {
                const li = document.createElement('li');
                li.textContent = src;
                sourcesList.appendChild(li);
            });
        } else {
            const li = document.createElement('li');
            li.textContent = 'Verification Evidence Aggregated';
            sourcesList.appendChild(li);
        }

        // Show result
        resultArea.classList.remove('hidden');
        resultArea.scrollIntoView({ behavior: 'smooth' });
    }
});

