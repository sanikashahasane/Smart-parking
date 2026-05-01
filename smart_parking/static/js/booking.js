document.addEventListener('DOMContentLoaded', () => {
    const slots = document.querySelectorAll('.slot');

    slots.forEach(slot => {
        slot.addEventListener('click', () => {
            const slotId = slot.dataset.slotId;

            fetch(`/book-slot/${slotId}`, {
                method: 'POST',
            })
            .then(response => response.json())
            .then(data => {
                if (data.success) {
                    alert(`Slot ${slotId} booked successfully!`);
                    updateSlots(data.slots);
                } else {
                    alert('Failed to book slot.');
                }
            });
        });
    });

    function updateSlots(slots) {
        slots.forEach(slot => {
            const slotElement = document.querySelector(`[data-slot-id='${slot.id}']`);
            slotElement.className = `slot ${slot.is_occupied ? 'occupied' : 'unoccupied'}`;
        });
    }
});