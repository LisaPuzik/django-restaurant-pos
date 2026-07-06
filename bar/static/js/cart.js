function openModal() {
    const modalElement = document.getElementById('paymentModal');
    if (modalElement) {
        modalElement.classList.add('active');
        document.body.style.overflow = 'hidden';
    }
}

function closeModal() {
    const modalElement = document.getElementById('paymentModal');
    if (modalElement) {
        modalElement.classList.remove('active');
        document.body.style.overflow = '';
    }
}

document.addEventListener('DOMContentLoaded', function() {
    const modalElement = document.getElementById('paymentModal');
    
    if (!modalElement) return;

    if (modalElement.dataset.show === 'true') {
        openModal();
    }
});

setInterval(function() {
        fetch("/cart/")
            .then(response => response.text())
            .then(html => {
                const parser = new DOMParser();
                const newDoc = parser.parseFromString(html, 'text/html');
                const newZone = newDoc.querySelector('#live-cart-zone');
                const currentZone = document.querySelector('#live-cart-zone');
                if (newZone && currentZone) {
                    currentZone.innerHTML = newZone.innerHTML;
                }
            })
            .catch(error => console.error('Ошибка обновления:', error));
    }, 5000); 
