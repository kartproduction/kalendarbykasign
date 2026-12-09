(function(){
  var K=window.KK||{},repo=K.appRepo||"kartproduction/kalendar",own=repo.split("/")[0],name=repo.split("/")[1]||"",
      base="https://github.com/"+repo,web=K.webApp||"https://"+own+".github.io/"+name+"/",
      CK="kk-apk-cache",TTL=60*60*1000; // remember the answer for one hour (GitHub allows only 60 API calls per hour per visitor)
  function all(sel,fn){Array.prototype.forEach.call(document.querySelectorAll(sel),fn)}
  all("[data-web]",function(a){a.href=web});
  all("#src",function(a){a.href=base});
  // Fallback if GitHub can't be reached: the releases list (not a fixed file).
  all(".apk",function(a){a.href=K.apkUrl||base+"/releases"});
  if(K.apkUrl)return;
  function apply(b){
    all(".apk",function(a){a.href=b.url});
    all(".ver",function(e){e.textContent=b.tag+" ("+b.file+")"});
  }
  try{
    var c=JSON.parse(localStorage.getItem(CK)||"null");
    if(c&&c.repo===repo&&c.url&&Date.now()-c.t<TTL){apply(c);return}
  }catch(e){}
  // Ask GitHub for recent releases and pick the one published most recently that has an .apk.
  fetch("https://api.github.com/repos/"+repo+"/releases?per_page=30")
    .then(function(x){return x.ok?x.json():null}).then(function(list){
      if(!list)return;
      var best=null;
      list.filter(function(r){return !r.draft&&!r.prerelease}).forEach(function(r){
        var f=(r.assets||[]).filter(function(s){return /\.apk$/i.test(s.name)})[0];
        if(f&&(!best||new Date(r.published_at)>new Date(best.r.published_at)))best={r:r,f:f};
      });
      if(!best)return;
      var b={repo:repo,t:Date.now(),url:best.f.browser_download_url,tag:best.r.tag_name,file:best.f.name};
      apply(b);
      try{localStorage.setItem(CK,JSON.stringify(b))}catch(e){}
    }).catch(function(){});
})();
