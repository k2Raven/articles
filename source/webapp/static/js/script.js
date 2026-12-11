function makeRequest(url, onload, method) {
    let xhr = new XMLHttpRequest();
    xhr.onload = onload;
    xhr.open(method || "GET", url);
    xhr.send();
}


function onClick(event) {
    event.preventDefault();
    console.log('Button clicked');
    let a = event.target;
    let url = a.href;
    console.log(url);
    makeRequest(url, (event) => {
        console.log('Request completed');
        console.log(event.target.status);
        console.log(event.target.response);
    });

}


window.addEventListener('load', () => {
    const buttons = document.querySelectorAll('.button_press');
    buttons.forEach(button => {
        button.addEventListener('click', onClick)
    });
});