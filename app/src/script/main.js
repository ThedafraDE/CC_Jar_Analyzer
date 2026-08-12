"use strict";

const Elements = {
    input: document.querySelector('#file_input'),
    output: document.querySelector('#output'),
    form: document.querySelector('#upload_form')
}

Elements.form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append('file', Elements.input.files[0]);

    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const text = await res.text();
    
    Elements.output.innerText = text;
});