document.getElementById('workout-form').addEventListener('submit', async (e) => {
    e.preventDefault();

    const aim = document.getElementById('aim').value;
    const experience = document.getElementById('experience').value;
    const equipment = document.getElementById('equipment').value;
    const duration = document.getElementById('duration').value;
    const mode = document.getElementById('mode').value;

    const checkboxes = document.querySelectorAll('input[name="days"]:checked');
    const days = [];
    checkboxes.forEach((box) => {
        days.push(box.value);
    });

    if (days.length === 0) {
        alert("Please select at least one workout day.");
        return;
    }

    const payload = {
        aim,
        experience,
        equipment,
        duration,
        days,
        mode
    };

    const planDisplay = document.getElementById('plan-display');
    const loading = document.getElementById('loading');
    const planContent = document.getElementById('plan-content');
    
    planDisplay.classList.add('hidden');
    loading.classList.remove('hidden');

    try {
        const response = await fetch('/generate', {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json'
            },
            body: JSON.stringify(payload)
        });

        const data = await response.json();
        
        loading.classList.add('hidden');
        planDisplay.classList.remove('hidden');
        
        if (data.error) {
            planContent.innerHTML = `<p style="color: red;">Error: ${data.error}</p>`;
        } else {
            if(data.mode === 'local') {
                planContent.innerHTML = `<p>${data.plan}</p>`;
            } else {
                planContent.innerHTML = marked.parse(data.plan);
            }
        }
        
    } catch (error) {
        loading.classList.add('hidden');
        planDisplay.classList.remove('hidden');
        planContent.innerHTML = `<p style="color: red;">Failed to connect to the backend server.</p>`;
        console.error("Error:", error);
    }
});

document.getElementById('download-pdf').addEventListener('click', () => {
    const element = document.getElementById('plan-content');
    const opt = {
        margin:       0.5,
        filename:     'my-gym-workout-plan.pdf',
        image:        { type: 'jpeg', quality: 0.98 },
        html2canvas:  { 
            scale: 2, 
            useCORS: true,
            backgroundColor: '#e0e5ec'
        },
        jsPDF:        { unit: 'in', format: 'a4', orientation: 'portrait' }
    };

    // New Promise-based usage:
    html2pdf().set(opt).from(element).save();
});

const previewModal = document.getElementById('preview-modal');
const previewFrame = document.getElementById('pdf-preview-frame');
const closeModalBtn = document.getElementById('close-modal');

document.getElementById('preview-pdf').addEventListener('click', () => {
    const element = document.getElementById('plan-content');
    const opt = {
        margin:       0.5,
        filename:     'workout-plan.pdf',
        image:        { type: 'jpeg', quality: 0.98 },
        html2canvas:  { 
            scale: 2, 
            useCORS: true,
            backgroundColor: '#e0e5ec'
        },
        jsPDF:        { unit: 'in', format: 'a4', orientation: 'portrait' }
    };

    // Show loading state if needed, but html2pdf is usually fast enough for preview
    html2pdf().set(opt).from(element).output('bloburl').then((url) => {
        previewFrame.src = url;
        previewModal.classList.remove('hidden');
    });
});

closeModalBtn.addEventListener('click', () => {
    previewModal.classList.add('hidden');
    previewFrame.src = '';
});

// Close modal when clicking outside of it
window.addEventListener('click', (e) => {
    if (e.target === previewModal) {
        previewModal.classList.add('hidden');
        previewFrame.src = '';
    }
});
