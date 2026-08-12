"use strict";

const Elements = {
    fileInput: document.querySelector('#file_input'),
    focusInput: document.querySelector('#focus_input'),
    output: document.querySelector('#output'),
    form: document.querySelector('#upload_form')
}

Elements.form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append('file', Elements.fileInput.files[0]);
    const focus = Elements.focusInput.value;
    if(focus)
        formData.append('focus', focus.replace(".","/"));

    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const text = await res.text();
    
    Elements.output.innerText = text;
});