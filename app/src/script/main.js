"use strict";

const Elements = {
    fileInput: document.querySelector('#file_input'),
    focusInput: document.querySelector('#focus_input'),
    form: document.querySelector('#upload_form'),
    files: document.querySelector('#files_output'),
    classes: document.querySelector('#classes_output'),
    config: document.querySelector('#config_output'),
    manifest: document.querySelector('#manifest_output'),
    load: document.querySelector('#load')
}

Elements.form.addEventListener('submit', async (e) => {
    e.preventDefault();
    const formData = new FormData();
    formData.append('file', Elements.fileInput.files[0]);
    const focus = Elements.focusInput.value;
    if(focus)
        formData.append('focus', focus.replace(".","/"));

    load.style.display = 'block';
    Elements.files.innerText = "";
    Elements.classes.innerText = "";
    Elements.config.innerText = "";
    Elements.manifest.innerText = "";

    const res = await fetch('/analyze', { method: 'POST', body: formData });
    const data = await res.json();
    console.log(data)

    load.style.display = 'none';
    Elements.files.innerText = data.focus_files_str;
    Elements.classes.innerText = data.focus_classes_str;
    Elements.config.innerText = data.config;
    Elements.manifest.innerText = data.manifest;
});