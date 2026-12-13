const {createCanvas,loadImage,GlobalFonts}=require('@napi-rs/canvas'),fs=require('fs');
GlobalFonts.registerFromPath('/usr/share/fonts/opentype/noto/NotoSerifCJK-Bold.ttc','Shan');
let seed=3294631;
function r(){seed=seed*16807%2147483647;return seed/2147483647}
let cv,g,w,h;
function init(X,Y,b){cv=createCanvas(w=X,h=Y);g=cv.getContext('2d');g.fillStyle=b;g.fillRect(0,0,w,h)}
function save(id){fs.writeFileSync('maps/'+id+'.png',cv.toBuffer('image/png'))}
function path(p,c,b=0){g.beginPath();p.forEach(([x,y],i)=>i?g.lineTo(x,y):g.moveTo(x,y));if(b){g.lineWidth=b;g.strokeStyle=c;g.stroke()}else{g.fillStyle=c;g.fill()}}
function spot(x,y,r,c){g.beginPath();g.arc(x,y,r,0,Math.PI*2);g.fillStyle=c;g.fill()}
function txt(t,x,y,s,c){g.fillStyle=c;g.textAlign='center';g.textBaseline='middle';g.font='bold '+s+'px "Shan","Noto Serif CJK SC"';g.fillText(t,x,y)}
function patina(q=1){for(let i=0;i<w*h/28*q;i++){
 let x=r()*w,y=r()*h,v=r()**7*12+1,l=v*(.2+r()**5*5);
 g.fillStyle=r()<.74?'rgba(3,8,27,'+(.15+r()*.64)+')':'rgba(234,101,84,'+(.04+r()*.15)+')';g.fillRect(x,y,v*.6,l);
}}
function brush(p,t,c){
 let a=[],b=[];
 for(let j=0;j<p.length-1;j++){
  let [x,y]=p[j],[X,Y]=p[j+1],l=Math.hypot(Y-y,X-x),ux=(Y-y)/l,uy=(x-X)/l;
  for(let k=0;k<l;k+=3){
    let u=k/l,v=(j+u)/(p.length-1),t1=t*(.17+.35*Math.sin(Math.PI*v))*(.9+.24*r()),xx=x+u*(X-x),yy=y+u*(Y-y);
    a.push([xx+ux*t1,yy+uy*t1]);b.push([xx-ux*t1,yy-uy*t1]);
    if(r()<.014){let h0=r()**2*224;path([[xx,yy],[xx+1,yy+h0]],c,r()*6+1);spot(xx+1,yy+h0,3,c)}
    if(r()<.16)spot(xx+(r()-.5)*t*2.5,yy+(r()-.5)*t*2.5,1+4*r(),c)
  }
 }
 path([...a,...b.reverse()],c);
 for(let k=0;k<11;k++)path(p.map(([x,y])=>[x+t*(r()-.5)*1.3,y+t*(r()-.5)*1.2]),c+'9f',r()*3+1)
}
for(let j=0;j<2;j++){
 init(1600,848,j?'#1e2951':'#372545');
 for(let i=0;i<1300;i++){let x=r()*w,y=r()*h,d=r()*160;path([[x,y],[x+d*r(),y-7],[x+d,y+d*.6],[x,y+d]],r()<.5?'#02071921':'#846e970c')}
 for(let i=0;i<65;i++){let x=r()*w,y=r()*h;let pts=[[x,y]];for(let j=0;j<10;j++){x+=r()*34-17;y+=r()*17;pts.push([x,y])}path(pts,'#030620ab',r()*4)}
 // whitewashed scars, a dripping three-peaked insignia scrawled in two passes
 let c=j?'#ff4324':'#f12652';
 g.save();g.translate(806,394);g.transform(.98,-.115,-.13,1,0,0);
 brush(Array.from({length:33},(_,i)=>{let a=(i/32*1.91-.23)*Math.PI;return [340*Math.cos(a),293*Math.sin(a)]}),90,c)
 brush([[-626,100],[-420,-71],[-270,80],[-26,-219],[210,102],[419,-76],[649,99]],77,'#0b0a2c');
 brush([[-556,68],[-411,-102],[-256,32],[-6,-253],[188,29],[424,-122],[613,48]],68,j?'#f7b278':'#ff8055')
 brush([[-383,158],[-80,87],[323,100],[538,80]],58,'#f54230')
 brush([[11,-68],[-10,84],[-133,292]],54,'#fd5934')
 g.restore();
 for(let i=0;i<6;i++){g.save();g.translate(i%2?1400+r()*120:r()*170,240+240*r());g.rotate(r()-.5);g.fillStyle=r()<.6?'#83604d':'#b3322b';g.fillRect(0,0,61,143);for(let k=0;k<6;k++){g.fillStyle='#101227';g.fillRect(9,47+k*14,12+r()*34,4)}spot(30,23,12,'#171322');g.restore()}
 patina(1.25);save('wash'+j)
}
for(let i=0;i<3;i++){
 init(420,1350,['#032042','#a82b1b','#dd5231'][i]);let c=['#f5613d','#172245','#0d0b22'][i];
 g.strokeStyle=c;g.lineWidth=7;g.strokeRect(16,20,388,1310);g.lineWidth=2;g.strokeRect(29,33,362,1284)
 let phrase=['本草','茶','藥'][i];[...phrase].forEach((ch,j)=>txt(ch,209,650-(phrase.length-1)*200+400*j,308,c))
 g.translate(210,184);for(let j=0;j<8;j++){g.rotate(Math.PI/4);path([[0,4],[28,44],[0,113],[-28,44]],c)}g.translate(-210,-184);
 for(let a of [0,1,2])path([[93,1184+a*25],[329,1184+a*25]],c,7)
 patina(.7);save('linen'+i)
}
(async()=>{let im=await loadImage(Buffer.from(fs.readFileSync('maps/tube.svg','utf8').replace('<svg ','<svg width="624" height="1500" ')));init(624,1500,'#050820');g.drawImage(im,0,0);save('tube')})()
