const form=document.getElementById("chatForm"), input=document.getElementById("question");
const messages=document.getElementById("messages"), send=document.getElementById("sendBtn");
let speakAnswers=false, lastChatId=null;
function bubble(text,who,meta="",chatId=null){
 const div=document.createElement("div");div.className="bubble "+who;div.textContent=text;
 if(meta){const small=document.createElement("small");small.className="meta";small.textContent=meta;div.appendChild(small);}
 if(who==="bot" && chatId){const actions=document.createElement("div");actions.className="feedback";
  [[1,"👍 Helpful"],[-1,"👎 Not helpful"]].forEach(([rating,label])=>{const b=document.createElement("button");b.type="button";b.textContent=label;b.onclick=()=>feedback(chatId,rating);actions.appendChild(b);});div.appendChild(actions);}
 messages.appendChild(div);messages.scrollTop=messages.scrollHeight;
}
async function feedback(id,rating){await fetch("/api/feedback",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({chat_id:id,rating})});bubble("Thank you for your feedback!","bot");}
async function ask(q){q=q.trim();if(!q)return;bubble(q,"user");input.value="";send.disabled=true;
 try{const r=await fetch("/api/chat",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify({message:q,language:document.getElementById("language").value})});const d=await r.json();if(!r.ok)throw Error(d.error||"Unable to process question");bubble(d.answer,"bot",`Intent: ${d.intent} · confidence: ${(d.confidence*100).toFixed(1)}%`,d.chat_id);
 if(speakAnswers && "speechSynthesis" in window){speechSynthesis.cancel();speechSynthesis.speak(new SpeechSynthesisUtterance(d.answer));}
 }catch(e){bubble(e.message,"bot");}finally{send.disabled=false;input.focus();}}
form.addEventListener("submit",e=>{e.preventDefault();ask(input.value);});
document.querySelectorAll("[data-q]").forEach(b=>b.addEventListener("click",()=>ask(b.dataset.q)));
document.getElementById("speakToggle").addEventListener("click",()=>{speakAnswers=!speakAnswers;document.getElementById("speakToggle").textContent=speakAnswers?"🔊 Read answers: ON":"🔊 Read answers";});
document.getElementById("voiceBtn").addEventListener("click",()=>{
 const SpeechRecognition=window.SpeechRecognition||window.webkitSpeechRecognition;
 if(!SpeechRecognition){bubble("Speech recognition is not supported in this browser. Try Chrome or Edge.","bot");return;}
 const recognition=new SpeechRecognition();recognition.lang=document.getElementById("language").value==="te"?"te-IN":"en-IN";recognition.interimResults=false;
 recognition.onresult=e=>{input.value=e.results[0][0].transcript;ask(input.value);};recognition.onerror=()=>bubble("Voice recognition failed. Please try again or type your question.","bot");recognition.start();
});
