/* ================================
   AUTO-SCROLL TO BOTTOM (Smooth)
================================ */
function scrollToBottom() {
    const chatArea = document.getElementById("chat-area");
    if (!chatArea) return;

    chatArea.scrollTo({
        top: chatArea.scrollHeight,
        behavior: "smooth"
    });
}

/* ================================
   PAGE LOADED
================================ */
document.addEventListener("DOMContentLoaded", () => {

    // Scroll to bottom on load
    scrollToBottom();

    // Auto-focus input
    const input = document.getElementById("user_input");
    if (input) input.focus();

    // Get form element
    const form = document.querySelector(".input-box");

    // ENTER = send | SHIFT+ENTER = newline
    if (input && form) {
        input.addEventListener("keydown", (event) => {
            if (event.key === "Enter" && !event.shiftKey) {
                event.preventDefault();  // stop newline
                form.submit();           // submit message
            }
        });
    }
});

/* ================================
   RESIZE EVENT (Mobile keyboard)
================================ */
window.addEventListener("resize", () => {
    // Timeout prevents jumpiness
    setTimeout(scrollToBottom, 150);
});
