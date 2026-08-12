"use strict";

const Elements = {
    fileInput: document.querySelector('#file_input'),
    focusInput: document.querySelector('#focus_input'),
    form: document.querySelector('#upload_form'),
    files: document.querySelector('#files_output'),
    config: document.querySelector('#config_output'),
    manifest: document.querySelector('#manifest_output')
}

Elements.form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append('file', Elements.fileInput.files[0]);
    const focus = Elements.focusInput.value;
    if(focus)
        formData.append('focus', focus.replace(".","/"));

    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();
    
    Elements.files.innerText = data.files;
    Elements.config.innerText = data.config;
    Elements.manifest.innerText = data.manifest;
});