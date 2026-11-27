// site/index.html 의 생성 코드로 Orca 플러그인 폴더를 다시 만든다
const fs=require("fs"),path=require("path");const root=path.join(__dirname,"..");
const html=fs.readFileSync(root+"/site/index.html","utf8");
const js=html.split("<script>")[1].split("/* ---------- 내려받기")[0];
eval(js.replace(/^const /gm,"var ")+";globalThis.f={orcaTheme,orcaPlugin};");
const th=JSON.parse(fs.readFileSync(root+"/site/themes.json"));const out=root+"/orca-plugin/mood-terminal-themes";
fs.rmSync(out+"/terminal",{recursive:true,force:true});fs.mkdirSync(out+"/terminal",{recursive:true});
fs.writeFileSync(out+"/orca-plugin.json",f.orcaPlugin(th,"mood-terminal-themes","기분 터미널 테마"));
th.forEach(t=>fs.writeFileSync(out+"/terminal/"+t.slug+".json",f.orcaTheme(t)));console.log("orca plugin",th.length);
