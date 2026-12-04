document.addEventListener("DOMContentLoaded",()=>{
 const input=document.querySelector("#article-search"); if(!input)return;
 const filter=document.querySelector("#topic-filter"), cards=[...document.querySelectorAll(".article-card")], hero=document.querySelector(".featured"), count=document.querySelector("#result-count"), empty=document.querySelector("#empty-results");
 function update(){
  const query=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean), topic=filter.value;
  let n=0;
  for(const card of cards){
   const visible=(!topic||JSON.parse(card.dataset.tags).includes(topic))&&query.every(q=>card.dataset.search.includes(q));
   card.hidden=!visible; if(visible)n++;
  }
  if(hero)hero.hidden=Boolean(input.value.trim()||topic);
  count.textContent=n+" article"+(n===1?"":"s");empty.hidden=n!==0;
 }
 input.addEventListener("input",update);filter.addEventListener("change",update);update();
});