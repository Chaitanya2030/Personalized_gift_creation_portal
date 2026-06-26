document.addEventListener('DOMContentLoaded', () => {
    const form = document.getElementById('gift-form');
    const generateBtn = document.getElementById('generate-btn');
    const fileInput = document.getElementById('reference_images');
    const fileList = document.getElementById('file-list');
    const errorMessage = document.getElementById('error-message');
    
    const suggestBtn = document.getElementById('suggest-btn');
    const step1Container = document.getElementById('step1-container');
    const step2Container = document.getElementById('step2-container');
    const backToStep1Btn = document.getElementById('back-to-step1-btn');
    const suggestionsContainer = document.getElementById('suggestions-container');
    const customTextInput = document.getElementById('custom-text-input');
    const customTextRadio = document.getElementById('custom-text-radio');
    
    const previewCanvas = document.getElementById('preview-canvas');
    const loadingState = document.getElementById('loading-state');
    const resultState = document.getElementById('result-state');
    const generatedImage = document.getElementById('generated-image');
    
    const regenerateBtn = document.getElementById('regenerate-btn');
    const selectProductBtn = document.getElementById('select-product-btn');

    // Handle file selection display
    fileInput.addEventListener('change', (e) => {
        const files = e.target.files;
        if (files.length > 0) {
            if (files.length === 1) {
                fileList.textContent = files[0].name;
            } else {
                fileList.textContent = `${files.length} files selected`;
            }
        } else {
            fileList.textContent = '';
        }
    });

    // Select custom radio when typing in custom input
    if (customTextInput && customTextRadio) {
        customTextInput.addEventListener('focus', () => {
            customTextRadio.checked = true;
        });
        customTextInput.addEventListener('input', () => {
            customTextRadio.checked = true;
        });
    }

    if (suggestBtn) {
        suggestBtn.addEventListener('click', async () => {
            // Hide previous errors
            errorMessage.classList.add('hidden');
            errorMessage.textContent = '';

            const relationship = document.getElementById('relationship').value;
            const occasion = document.getElementById('occasion').value;
            const description = document.getElementById('description').value.trim();

            if (!relationship || !occasion || !description) {
                showError("Please fill in all required fields: Recipient, Occasion, and Vision.");
                return;
            }

            // UI Loading state
            suggestBtn.disabled = true;
            suggestBtn.innerHTML = '<span class="material-symbols-outlined animate-spin" data-icon="sync">sync</span> Thinking...';

            const formData = new FormData();
            formData.append('relationship', relationship);
            formData.append('occasion', occasion);
            formData.append('description', description);

            try {
                const response = await fetch('/suggest-copy', {
                    method: 'POST',
                    body: formData
                });
                
                const data = await response.json();
                if (!response.ok || data.status === 'error') {
                    throw new Error(data.message || 'Failed to generate text suggestions.');
                }

                // Render suggestions
                suggestionsContainer.innerHTML = '';
                data.suggestions.forEach((text, index) => {
                    const label = document.createElement('label');
                    label.className = 'flex items-center gap-3 cursor-pointer p-3 rounded-lg border border-outline-variant hover:border-secondary transition-colors';
                    label.innerHTML = `
                        <input type="radio" name="copy_selection" value="${text}" class="text-secondary focus:ring-secondary cursor-pointer" ${index === 0 ? 'checked' : ''} />
                        <span class="font-body-md text-body-md text-on-surface font-medium">"${text}"</span>
                    `;
                    suggestionsContainer.appendChild(label);
                });

                // Show step 2, hide step 1 completely
                step1Container.classList.add('hidden');
                step2Container.classList.remove('hidden');

            } catch (error) {
                showError(error.message);
            } finally {
                suggestBtn.disabled = false;
                suggestBtn.innerHTML = '<span class="material-symbols-outlined" data-icon="arrow_forward">arrow_forward</span> Next: Choose Text';
            }
        });
    }

    if (backToStep1Btn) {
        backToStep1Btn.addEventListener('click', () => {
            step2Container.classList.add('hidden');
            step1Container.classList.remove('hidden');
        });
    }

    form.addEventListener('submit', async (e) => {
        e.preventDefault();
        
        // Hide previous errors
        errorMessage.classList.add('hidden');
        errorMessage.textContent = '';

        // Get values
        const relationship = document.getElementById('relationship').value;
        const occasion = document.getElementById('occasion').value;
        const description = document.getElementById('description').value.trim();

        // Get copy text
        let copyText = "NONE";
        const selectedRadio = document.querySelector('input[name="copy_selection"]:checked');
        if (selectedRadio) {
            if (selectedRadio.value === 'custom') {
                copyText = customTextInput ? customTextInput.value.trim() || "NONE" : "NONE";
            } else {
                copyText = selectedRadio.value;
            }
        }

        // Basic frontend validation
        if (!relationship || !occasion || !description) {
            showError("Please fill in all required fields: Recipient, Occasion, and Vision.");
            return;
        }

        // Prepare UI for loading
        generateBtn.disabled = true;
        generateBtn.innerHTML = '<span class="material-symbols-outlined animate-spin" data-icon="sync">sync</span> Generating...';
        
        previewCanvas.classList.add('hidden');
        resultState.classList.add('hidden');
        loadingState.classList.remove('hidden');

        // Prepare FormData
        const formData = new FormData();
        formData.append('relationship', relationship);
        formData.append('occasion', occasion);
        formData.append('description', description);
        formData.append('copy_text', copyText);

        const files = fileInput.files;
        for (let i = 0; i < files.length; i++) {
            formData.append('reference_images', files[i]);
        }

        try {
            const response = await fetch('/generate-artwork', {
                method: 'POST',
                body: formData
            });

            const data = await response.json();

            if (!response.ok || data.status === 'error') {
                throw new Error(data.message || 'Failed to generate artwork. Please try again.');
            }

            // Success: Update the image
            generatedImage.src = data.image_url;
            
            // Show result
            loadingState.classList.add('hidden');
            resultState.classList.remove('hidden');

        } catch (error) {
            showError(error.message);
            loadingState.classList.add('hidden');
            previewCanvas.classList.remove('hidden');
        } finally {
            // Re-enable button
            generateBtn.disabled = false;
            generateBtn.innerHTML = '<span class="material-symbols-outlined" data-icon="auto_awesome">auto_awesome</span> Generate Masterpiece';
        }
    });

    function showError(message) {
        errorMessage.textContent = message;
        errorMessage.classList.remove('hidden');
    }

    if (regenerateBtn) {
        regenerateBtn.addEventListener('click', () => {
            // Programmatically trigger the form submission to regenerate
            form.dispatchEvent(new Event('submit', { cancelable: true, bubbles: true }));
        });
    }

    if (selectProductBtn) {
        selectProductBtn.addEventListener('click', () => {
            alert('Proceeding to checkout/product customization with this generated artwork!');
        });
    }
});
