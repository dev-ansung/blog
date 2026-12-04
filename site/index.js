document.addEventListener("DOMContentLoaded",()=>{
 const input=document.querySelector("#article-search"); if(!input)return;
 const filter=document.querySelector("#topic-filter"), cards=[...document.querySelectorAll(".article-card")], hero=document.querySelector(".featured"), count=document.querySelector("#result-count"), empty=document.querySelector("#empty-results");
 const status=document.querySelector("#status-filter"), title=document.querySelector("#index-title");
 function update(){
  const query=input.value.trim().toLowerCase().split(/\s+/).filter(Boolean), topic=filter.value;
  let n=0;
  for(const card of cards){
   const visible=(status.value==="all"||card.dataset.status===status.value)&&(!topic||JSON.parse(card.dataset.tags).includes(topic))&&query.every(q=>card.dataset.search.includes(q));
   card.hidden=!visible; if(visible)n++;
  }
  if(hero)hero.hidden=Boolean(input.value.trim()||topic||status.value!=="published");
  title.textContent=status.value==="draft"?"Draft articles":status.value==="all"?"All articles":"Latest articles";
  count.textContent=n+" article"+(n===1?"":"s");empty.hidden=n!==0;
 }
 input.addEventListener("input",update);filter.addEventListener("change",update);status.addEventListener("change",update);update();
});