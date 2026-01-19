// Control buttons functionality
document.addEventListener('DOMContentLoaded', function() {
    const stopBtn = document.getElementById('StopBtn');
    const muteBtn = document.getElementById('MuteBtn');
    
    if (stopBtn) {
        stopBtn.addEventListener('click', function() {
            console.log('Stop button clicked');
            if (window.backend) {
                const result = window.backend.stopAssistant();
                console.log('Stop result:', result);
                // Visual feedback
                stopBtn.style.backgroundColor = '#6c757d';
                stopBtn.innerHTML = '<i class="bi bi-check-circle-fill"></i>';
                setTimeout(() => {
                    stopBtn.style.backgroundColor = '#dc3545';
                    stopBtn.innerHTML = '<i class="bi bi-stop-fill"></i>';
                }, 2000);
            }
        });
    }
    
    if (muteBtn) {
        muteBtn.addEventListener('click', function() {
            console.log('Mute button clicked');
            if (window.backend) {
                const status = window.backend.toggleMute();
                console.log('Mute status:', status);
                
                // Update button appearance
                if (status === 'Muted') {
                    muteBtn.style.backgroundColor = '#dc3545';
                    muteBtn.innerHTML = '<i class="bi bi-volume-mute-fill"></i>';
                } else {
                    muteBtn.style.backgroundColor = '#ffc107';
                    muteBtn.innerHTML = '<i class="bi bi-volume-up-fill"></i>';
                }
            }
        });
    }
    
    // Check mute status on load
    if (window.backend && muteBtn) {
        const isMuted = window.backend.isMuted();
        if (isMuted) {
            muteBtn.style.backgroundColor = '#dc3545';
            muteBtn.innerHTML = '<i class="bi bi-volume-mute-fill"></i>';
        }
    }
});
