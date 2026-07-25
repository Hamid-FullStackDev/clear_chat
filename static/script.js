const receivedT = document.querySelector(".receivedToggle");
const sentT = document.querySelector(".sentToggle");
const receivedM = document.querySelector(".received");
const sentM = document.querySelector(".sent");

sentT.addEventListener("click", () => {
    sentT.classList.add("active");
    receivedM.classList.remove("active");
    sentM.classList.add("active");
    receivedT.classList.remove("active")
})

receivedT.addEventListener("click", () => {
    sentT.classList.remove("active");
    receivedM.classList.add("active");
    sentM.classList.remove("active")
    receivedT.classList.add("active")
})