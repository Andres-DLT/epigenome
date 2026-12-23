'use strict';
const pass=document.getElementById('clave'), toggle=document.getElementById('ver');
toggle.onclick=()=>{
  pass.type=pass.type==='password'?'text':'password';
  toggle.textContent=pass.type==='password'?'Mostrar':'Ocultar';
};
document.querySelector('form').onsubmit=async e=>{
  e.preventDefault();
  const button=e.target.querySelector('button[type=submit]'),error=document.getElementById('error');
  error.textContent='';
  button.disabled=true;
  try{
    const res=await fetch('/entrar',{method:'POST',headers:{'Content-Type':'application/json','X-Laboratorio':'inicio'},
      body:JSON.stringify({usuario:document.getElementById('usuario').value.trim(),clave:pass.value})});
    if(res.ok){location.replace('/'+location.hash);return}
    error.textContent=res.status===429?'Demasiados intentos. Espera un minuto.':'No se pudo iniciar sesión. Comprueba el usuario y la contraseña.';
  }catch{error.textContent='No se pudo conectar con el panel.'}
  finally{pass.value='';button.disabled=false;}
};

