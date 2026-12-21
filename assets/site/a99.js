/* Arena 99 site: on Android, "get the app" opens the web version (the iPhone app is on the App Store). */
(function(){
  var s=document.currentScript, root=s?new URL('../../',s.src).href:'/arena99-site/';
  if(!/Android/i.test(navigator.userAgent))return;
  var ar=(document.documentElement.lang||'ar').indexOf('ar')===0;
  document.querySelectorAll('a.a99-get').forEach(function(a){
    a.href=root+'app/?src=site-android';
    if(a.dataset.android)a.textContent=a.dataset.android;
  });
})();
